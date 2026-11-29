from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from spacegeo.common.geo import GeoBox, GeoRegion
from spacegeo.common.time import TimeWindow, duration, to_utc
from spacegeo.models.etas_parameters import EtasParameters, EtasSettings
from spacegeo.models.etas_simulation import EtasSimulator
from spacegeo.monitoring.aftershock_forecast import AftershockForecast, AftershockForecastConfig

ROOT = Path(__file__).resolve().parents[2]
MAINSHOCK = to_utc("2010-06-01T00:00Z")


def _config() -> AftershockForecastConfig:
    return AftershockForecastConfig.model_validate(
        {
            "catalog": "unused",
            "region": {
                "name": "box",
                "boxes": [
                    {"lat_min_deg": 0, "lat_max_deg": 8, "lon_min_deg": 100, "lon_max_deg": 108}
                ],
            },
            "m0": 3.0,
            "fit_start": "2000-01-01T00:00:00Z",
            "fit_end": "2010-01-01T00:00:00Z",
            "mainshock": {
                "name": "test",
                "time": MAINSHOCK.isoformat(),
                "lat_deg": 4.0,
                "lon_deg": 104.0,
                "mag": 6.0,
            },
            "horizons_days": [1, 30],
            "magnitudes": [3.0, 5.0],
            "n_simulations": 200,
        }
    )


@pytest.fixture(scope="module")
def catalog() -> pd.DataFrame:
    params = EtasParameters(mu=0.25, a=0.25, alpha=1.6, c=0.02, p=1.15, d=40.0, gamma=1.0, q=1.7)
    region = GeoRegion((GeoBox(0, 8, 100, 108),))
    window = TimeWindow(to_utc("2000-01-01T00:00Z"), MAINSHOCK)
    background = EtasSimulator(region, params, np.log(10), EtasSettings(m0=3.0)).simulate(
        window, seed=3
    )
    main = pd.DataFrame(
        {"lat_deg": [4.0], "lon_deg": [104.0], "mag": [6.0]},
        index=pd.DatetimeIndex([MAINSHOCK], name="time"),
    )
    return pd.concat([background, main]).sort_index()


def test_repo_config_loads() -> None:
    cfg = AftershockForecastConfig.from_yaml(ROOT / "configs/aftershock_manhattan_beach_2026.yaml")
    assert cfg.mainshock.mag == 5.0
    assert cfg.fit_window.end <= to_utc("2026-01-01T00:00Z")


def test_forecast_is_monotone_and_reports_mainshock(catalog) -> None:
    result = AftershockForecast(_config(), catalog).run(MAINSHOCK + duration(hours=1))
    probs = result.probabilities
    assert list(probs.index) == ["1 d", "30 d"]
    assert (probs["M>=3"] >= probs["M>=5"]).all()
    assert (probs.loc["30 d"] >= probs.loc["1 d"]).all()
    assert probs.loc["30 d", "M>=3"] > 0.9  # an M6 just happened
    assert result.counts.loc["30 d", "median"] >= result.counts.loc["1 d", "median"]
    assert result.observed["mag"].max() == 6.0
    assert "# Aftershock forecast: test" in result.to_markdown(_config())
