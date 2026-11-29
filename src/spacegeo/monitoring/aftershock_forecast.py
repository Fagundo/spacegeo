"""Operational aftershock forecast for one sequence from the space-time ETAS model.

Not an experiment: nothing is scored, so the locked test span is only used as
history (conditioning), never to fit or evaluate.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from pydantic import AwareDatetime, Field, model_validator

from spacegeo.common.config import BaseConfig
from spacegeo.common.geo import haversine_km
from spacegeo.common.log import get_logger
from spacegeo.common.run import markdown_table
from spacegeo.common.time import TimeWindow, duration, to_utc
from spacegeo.evaluation.anomaly import RegionConfig
from spacegeo.models.base import ModelData
from spacegeo.models.conditional_etas_simulation import ConditionalEtasSimulator
from spacegeo.models.etas import EtasModel
from spacegeo.models.etas_parameters import EtasSettings

_log = get_logger(__name__)


class MainshockConfig(BaseConfig):
    """The sequence's mainshock (centre of the forecast circle).

    Attributes:
        name: Label used in reports.
        time: Origin time, UTC.
        lat_deg: Epicentre latitude, degrees.
        lon_deg: Epicentre longitude, degrees.
        mag: Magnitude.
    """

    name: str
    time: AwareDatetime
    lat_deg: float = Field(ge=-90, le=90)
    lon_deg: float = Field(ge=-180, lt=180)
    mag: float


class AftershockForecastConfig(BaseConfig):
    """Catalog, ETAS fit and simulation settings for one aftershock forecast.

    Attributes:
        catalog: Catalog archive directory, relative to the project root.
        region: Region the ETAS model is fitted on (complete to ``m0``).
        m0: Magnitude of completeness / ETAS threshold.
        fit_start: Start of the fit window (first ``burn_in_days`` are history only).
        fit_end: End of the fit window.
        t_max_days: Triggering truncation in time, days.
        r_max_km: Triggering truncation in distance, km.
        burn_in_days: Leading part of the fit window used only as history, days.
        mainshock: The sequence's mainshock.
        radius_km: Forecast events within this distance of the epicentre, km.
        horizons_days: Forecast windows from the forecast start, days.
        magnitudes: Thresholds to report probabilities for.
        n_simulations: Number of simulated catalogs.
        seed: Seed of the first simulation (others use seed + i).
    """

    catalog: str
    region: RegionConfig
    m0: float = 3.0
    fit_start: AwareDatetime
    fit_end: AwareDatetime
    t_max_days: float = Field(default=365.0, gt=0)
    r_max_km: float = Field(default=300.0, gt=0)
    burn_in_days: float = Field(default=365.0, ge=0)
    mainshock: MainshockConfig
    radius_km: float = Field(default=50.0, gt=0)
    horizons_days: tuple[float, ...] = (1.0, 7.0, 30.0, 365.0)
    magnitudes: tuple[float, ...] = (3.0, 4.0, 5.0, 6.0)
    n_simulations: int = Field(default=5000, ge=100)
    seed: int = 0

    @model_validator(mode="after")
    def _checks(self) -> AftershockForecastConfig:
        if self.fit_end <= self.fit_start:
            raise ValueError("Need fit_start < fit_end.")
        if min(self.magnitudes) < self.m0:
            raise ValueError("Reported magnitudes must be at least m0.")
        return self

    @property
    def settings(self) -> EtasSettings:
        """ETAS truncation and fitting settings."""
        return EtasSettings(
            m0=self.m0,
            t_max_days=self.t_max_days,
            r_max_km=self.r_max_km,
            burn_in_days=self.burn_in_days,
        )

    @property
    def fit_window(self) -> TimeWindow:
        """Fit span."""
        return TimeWindow(to_utc(self.fit_start), to_utc(self.fit_end))


@dataclass(frozen=True)
class AftershockForecastResult:
    """Output of one forecast.

    Attributes:
        start: Forecast start, UTC.
        probabilities: P(at least one event >= M within radius), rows = horizon
            label, columns = ``M>=x``.
        counts: Median and 5-95% range of M>=m0 counts per horizon.
        observed: Catalog events >= m0 within radius since the mainshock.
        parameters: Fitted ETAS parameters plus b-value and fit size.
    """

    start: pd.Timestamp
    probabilities: pd.DataFrame
    counts: pd.DataFrame
    observed: pd.DataFrame
    parameters: dict[str, float]

    def to_markdown(self, config: AftershockForecastConfig) -> str:
        """A short report for a GitHub job summary."""
        ms = config.mainshock
        pct = (100 * self.probabilities).round(1).astype(str) + "%"
        lines = [
            f"# Aftershock forecast: {ms.name}",
            "",
            f"M{ms.mag} at {to_utc(ms.time):%Y-%m-%d %H:%M} UTC. Forecast from "
            f"{self.start:%Y-%m-%d %H:%M} UTC, events within {config.radius_km:g} km, "
            f"{config.n_simulations} ETAS simulations.",
            "",
            "## P(at least one event)",
            markdown_table(pct, index_name="window"),
            "",
            f"## Number of M>={config.m0:g} events",
            markdown_table(self.counts, index_name="window"),
            "",
            f"## Observed so far (catalog, M>={config.m0:g}, {len(self.observed)} events)",
            markdown_table(self.observed.reset_index().astype(str), index_name=None),
            "",
            "## Fitted ETAS",
            ", ".join(f"{k}={v:.4g}" for k, v in self.parameters.items()),
        ]
        return "\n".join(lines) + "\n"


class AftershockForecast:
    """Fits ETAS on the configured region and simulates the sequence's future.

    Args:
        config: Forecast settings.
        catalog: Earthquake catalog (``lat_deg``, ``lon_deg``, ``mag``; UTC index).
    """

    def __init__(self, config: AftershockForecastConfig, catalog: pd.DataFrame) -> None:
        self._config = config
        region = config.region.geo
        inside = region.contains(catalog["lat_deg"].to_numpy(), catalog["lon_deg"].to_numpy())
        self._catalog = catalog.loc[inside & (catalog["mag"] >= config.m0).to_numpy()]

    def run(self, start: pd.Timestamp) -> AftershockForecastResult:
        """Fit, simulate and summarise from ``start``.

        Args:
            start: Forecast start, UTC (normally the catalog's retrieval time).
        """
        cfg = self._config
        history = self._catalog.loc[self._catalog.index < start]
        model = EtasModel(cfg.region.geo, cfg.settings).fit(ModelData(history, cfg.fit_window))
        params = model.parameters
        _log.info("Fitted ETAS: %s", params.as_dict())
        sim = ConditionalEtasSimulator(cfg.region.geo, params, model.beta, cfg.settings)
        near = self._simulate(sim, history, start)
        return AftershockForecastResult(
            start=start,
            probabilities=self._probabilities(near, start),
            counts=self._counts(near, start),
            observed=self._near(history.loc[history.index >= to_utc(cfg.mainshock.time)]),
            parameters={
                **params.as_dict(),
                "b_value": model.beta / np.log(10),
                "n_fit_events": float(ModelData(history, cfg.fit_window).n_events),
            },
        )

    def _simulate(
        self, sim: ConditionalEtasSimulator, history: pd.DataFrame, start: pd.Timestamp
    ) -> list[pd.DataFrame]:
        cfg = self._config
        days = max(cfg.horizons_days)
        return [
            self._near(sim.forecast(history, start, days, seed=cfg.seed + i))
            for i in range(cfg.n_simulations)
        ]

    def _near(self, events: pd.DataFrame) -> pd.DataFrame:
        ms = self._config.mainshock
        r = haversine_km(ms.lat_deg, ms.lon_deg, events["lat_deg"], events["lon_deg"])
        return events.loc[r <= self._config.radius_km]

    def _by_horizon(
        self, sims: list[pd.DataFrame], start: pd.Timestamp
    ) -> dict[str, list[pd.DataFrame]]:
        return {
            f"{h:g} d": [s.loc[s.index < start + duration(days=h)] for s in sims]
            for h in self._config.horizons_days
        }

    def _probabilities(self, sims: list[pd.DataFrame], start: pd.Timestamp) -> pd.DataFrame:
        rows = {}
        for label, cut in self._by_horizon(sims, start).items():
            biggest = np.array([s["mag"].max() if len(s) else -np.inf for s in cut])
            rows[label] = {
                f"M>={m:g}": float(np.mean(biggest >= m)) for m in self._config.magnitudes
            }
        return pd.DataFrame.from_dict(rows, orient="index")

    def _counts(self, sims: list[pd.DataFrame], start: pd.Timestamp) -> pd.DataFrame:
        rows = {}
        for label, cut in self._by_horizon(sims, start).items():
            n = np.array([len(s) for s in cut])
            rows[label] = {
                "median": float(np.median(n)),
                "p05": float(np.percentile(n, 5)),
                "p95": float(np.percentile(n, 95)),
            }
        return pd.DataFrame.from_dict(rows, orient="index")
