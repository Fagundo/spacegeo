"""Simulate the future of a fitted ETAS process given its observed history."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import pandas as pd

from spacegeo.common.time import TimeWindow, duration, require_utc_index
from spacegeo.models.etas_simulation import EtasSimulator

_Generation = dict[str, npt.NDArray[np.float64]]


class ConditionalEtasSimulator(EtasSimulator):
    """Forecast catalogs that continue an observed catalog from ``start``.

    Every observed event at or above ``m0`` within ``t_max_days`` before
    ``start`` is a parent. Its offspring are drawn from the full Omori and
    spatial kernels and only those landing at or after ``start`` are kept:
    each parent's offspring form a Poisson process, so this is exact
    conditioning on the history. Fresh background events and all later
    generations follow as in :class:`EtasSimulator`. Observed events between
    ``start`` and now are not known to the simulation; pass ``start`` = the
    latest catalog time.
    """

    def forecast(
        self, history: pd.DataFrame, start: pd.Timestamp, days: float, seed: int = 0
    ) -> pd.DataFrame:
        """One simulated future catalog over ``[start, start + days)``.

        Args:
            history: Observed events (``lat_deg``, ``lon_deg``, ``mag``; UTC index).
            start: Forecast start, UTC.
            days: Forecast length, days.
            seed: Random seed.

        Returns:
            Simulated events (``lat_deg``, ``lon_deg``, ``mag``; UTC index), time-sorted.
        """
        rng = np.random.default_rng(seed)
        window = TimeWindow(start, start + duration(days=days))
        first = self._offspring(self._parents(history, start), days, rng)
        after = first["t"] >= 0
        gen = {
            k: np.concatenate([v[after], b])
            for (k, v), b in zip(first.items(), self._background(days, rng).values(), strict=True)
        }
        events = [gen]
        while gen["t"].size:
            gen = self._offspring(gen, days, rng)
            events.append(gen)
        return self._frame(events, window)

    def _parents(self, history: pd.DataFrame, start: pd.Timestamp) -> _Generation:
        index = require_utc_index(history.index)
        lead = duration(days=self._settings.t_max_days)
        keep = (index < start) & (index >= start - lead) & (history["mag"] >= self._settings.m0)
        recent = history.loc[keep]
        return {
            "t": ((recent.index - start) / duration(days=1)).to_numpy(dtype=np.float64),
            "lat": recent["lat_deg"].to_numpy(dtype=np.float64),
            "lon": recent["lon_deg"].to_numpy(dtype=np.float64),
            "m": recent["mag"].to_numpy(dtype=np.float64),
        }

    def _background(self, days: float, rng: np.random.Generator) -> _Generation:
        n = rng.poisson(self._params.mu * days)
        lat, lon = self._region.sample(n, rng)
        return {"t": rng.uniform(0, days, n), "lat": lat, "lon": lon, "m": self._mags(n, rng)}
