"""Aftershock forecast for one sequence from the space-time ETAS model.

Reads the catalog archive (refresh it first with
``scripts/update_catalog.py --only comcat_M2.5_california_baja``), fits ETAS
on the configured region and simulates the sequence from ``--as-of``. Writes
``runs/<UTC>_aftershock_<name>/`` (forecast.md, CSVs, parameters, config).

Usage::

    uv run python scripts/aftershock_forecast.py
    uv run python scripts/aftershock_forecast.py --config configs/aftershock_<name>.yaml
    uv run python scripts/aftershock_forecast.py --as-of 2026-11-29T17:00Z
"""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from spacegeo.common.log import get_logger
from spacegeo.common.paths import ProjectPaths
from spacegeo.common.run import GitState, RunDirectory
from spacegeo.common.time import to_utc
from spacegeo.data.io.catalog_archive import CatalogArchive
from spacegeo.monitoring.aftershock_forecast import AftershockForecast, AftershockForecastConfig

_log = get_logger("aftershock_forecast")


class ForecastCommand:
    """Wires the archive, forecast and run directory together."""

    def __init__(self, project: ProjectPaths, config: AftershockForecastConfig) -> None:
        self._project = project
        self._config = config

    def run(self, as_of: pd.Timestamp) -> Path:
        """Run the forecast from ``as_of`` and write the run directory."""
        catalog = CatalogArchive(self._project.root / self._config.catalog).read()
        result = AftershockForecast(self._config, catalog).run(as_of)
        slug = f"aftershock_{self._config.mainshock.name}"
        run = RunDirectory(
            self._project.runs, slug, GitState.read(self._project.root), self._config.seed
        )
        self._config.to_yaml(run.path / "config.yaml")
        run.write_frame("probabilities.csv", result.probabilities, index=True)
        run.write_frame("counts.csv", result.counts, index=True)
        run.write_frame("observed.csv", result.observed, index=True)
        run.write_json("parameters.json", result.parameters)
        report = run.write_text("forecast.md", result.to_markdown(self._config))
        _log.info("Wrote %s\n%s", report, result.probabilities.round(3).to_string())
        return report


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ETAS aftershock forecast.")
    parser.add_argument(
        "--config", type=Path, default=Path("configs/aftershock_manhattan_beach_2026.yaml")
    )
    parser.add_argument("--as-of", help="Forecast start (UTC). Default: now.")
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    project = ProjectPaths.discover()
    config = AftershockForecastConfig.from_yaml(project.root / args.config)
    start = to_utc(args.as_of) if args.as_of else to_utc(datetime.now(UTC))
    ForecastCommand(project, config).run(start)
