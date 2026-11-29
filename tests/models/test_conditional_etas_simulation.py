import numpy as np
import pandas as pd

from spacegeo.common.geo import GeoBox, GeoRegion
from spacegeo.common.time import duration, to_utc
from spacegeo.models.conditional_etas_simulation import ConditionalEtasSimulator
from spacegeo.models.etas_parameters import EtasParameters, EtasSettings

REGION = GeoRegion((GeoBox(0, 8, 100, 108),))
PARAMS = EtasParameters(mu=0.05, a=0.3, alpha=1.6, c=0.02, p=1.15, d=40.0, gamma=1.0, q=1.7)
SETTINGS = EtasSettings(m0=3.0)
START = to_utc("2020-06-01T00:00Z")


def _history(mag: float, hours_before: float) -> pd.DataFrame:
    index = pd.DatetimeIndex([START - duration(hours=hours_before)], name="time")
    return pd.DataFrame({"lat_deg": [4.0], "lon_deg": [104.0], "mag": [mag]}, index=index)


def _mean_count(history: pd.DataFrame, n: int = 300) -> float:
    sim = ConditionalEtasSimulator(REGION, PARAMS, np.log(10), SETTINGS)
    return float(np.mean([len(sim.forecast(history, START, 30, seed=i)) for i in range(n)]))


def test_events_fall_inside_the_forecast_window() -> None:
    sim = ConditionalEtasSimulator(REGION, PARAMS, np.log(10), SETTINGS)
    out = sim.forecast(_history(6.0, 1), START, 30, seed=1)
    assert len(out) > 0
    assert (out.index >= START).all()
    assert (out.index < START + duration(days=30)).all()
    assert (out["mag"] >= SETTINGS.m0).all()


def test_recent_large_parent_raises_the_rate() -> None:
    quiet = _mean_count(_history(2.0, 1))  # below m0: not a parent
    active = _mean_count(_history(6.0, 1))
    assert active > quiet + 5


def test_parents_older_than_t_max_are_ignored() -> None:
    old = _mean_count(_history(6.0, 24 * (SETTINGS.t_max_days + 1)))
    quiet = _mean_count(_history(2.0, 1))
    assert abs(old - quiet) < 1.0
