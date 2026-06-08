"""Cloud-side refresh — validates thesis CSVs and reruns pipeline."""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone

from backend.config import USE_THESIS_DATA
from backend.data.thesis_sync import ensure_thesis_csvs
from backend.engine.pipeline import run_pipeline

log = logging.getLogger("esi.refresh")
STATUS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "refresh_status.json")


def run_cloud_refresh() -> dict:
    """Validate thesis CSVs (or fetch Yahoo), rerun pipeline. Startup + weekly schedule."""
    started = datetime.now(timezone.utc)
    try:
        if USE_THESIS_DATA:
            ensure_thesis_csvs()
            from backend.data.validate_thesis import validate_timeseries_weekly

            validate_timeseries_weekly()
        else:
            from backend.data.fetch_market import fetch_prices

            fetch_prices()

        summary = run_pipeline(verbose=False)
        status = {
            "ok": True,
            "started_at": started.isoformat(),
            "finished_at": datetime.now(timezone.utc).isoformat(),
            "forecast_date": summary.get("latest_date"),
            "n_weeks": summary.get("n_weeks"),
            "n_alerts": summary.get("n_alerts"),
            "backtest_auc": summary.get("backtest"),
            "mock_data": False,
            "data_source": "thesis_panel" if USE_THESIS_DATA else "yahoo_finance",
        }
    except Exception as exc:
        log.exception("Cloud refresh failed")
        status = {
            "ok": False,
            "started_at": started.isoformat(),
            "finished_at": datetime.now(timezone.utc).isoformat(),
            "error": str(exc),
            "mock_data": False,
        }

    os.makedirs(os.path.dirname(STATUS_PATH), exist_ok=True)
    with open(STATUS_PATH, "w") as f:
        json.dump(status, f, indent=2)
    return status


def get_refresh_status() -> dict:
    if os.path.isfile(STATUS_PATH):
        with open(STATUS_PATH) as f:
            return json.load(f)
    return {"ok": None, "message": "No refresh run yet"}
