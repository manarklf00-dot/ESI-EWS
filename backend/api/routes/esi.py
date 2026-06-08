"""ESI-EWS REST endpoints."""

import json
import os
import sqlite3
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from backend.cloud_refresh import get_refresh_status
from backend.config import DATA_SOURCE, DB_PATH, THESIS_META_PATH

router = APIRouter(prefix="/api/esi", tags=["esi"])


def _query(sql: str):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in conn.execute(sql).fetchall()]
    finally:
        conn.close()


@router.get("/current")
def current():
    rows = _query(
        """
        SELECT date, esi, analyst_sync, institutional_sync, retail_sync, crowding, interaction,
               stress_probability, alert_level, vxn, vix
        FROM esi_scores ORDER BY date DESC LIMIT 1
        """
    )
    if not rows:
        raise HTTPException(404, "No ESI scores. Run pipeline first.")
    return rows[0]


@router.get("/history")
def history():
    return _query(
        """
        SELECT date, esi, crowding, stress_probability, alert_level, vxn, vix
        FROM esi_scores ORDER BY date ASC
        """
    )


@router.get("/components")
def components():
    return {
        "series": _query(
            """
            SELECT date, esi, analyst_sync, institutional_sync, retail_sync, crowding, interaction
            FROM esi_scores ORDER BY date ASC
            """
        )
    }


@router.get("/alerts")
def alerts():
    return _query("SELECT * FROM esi_alerts ORDER BY date DESC LIMIT 50")


@router.get("/backtest")
def backtest():
    return _query("SELECT * FROM backtest_results ORDER BY model ASC")


@router.get("/meta")
def meta():
    latest = _query("SELECT date FROM esi_scores ORDER BY date DESC LIMIT 1")
    forecast_date = latest[0]["date"] if latest else None

    market_meta = {}
    if os.path.isfile(THESIS_META_PATH):
        with open(THESIS_META_PATH) as f:
            market_meta = json.load(f)

    diag = {}
    diag_path = os.path.join(os.path.dirname(DB_PATH), "diagnostics.json")
    if os.path.isfile(diag_path):
        with open(diag_path) as f:
            diag = json.load(f)

    data_quality = (diag or {}).get("data_quality")
    return {
        "data_source": DATA_SOURCE,
        "forecast_date": forecast_date,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "mock_data": False,
        "market": market_meta or None,
        "refresh": get_refresh_status(),
        "diagnostics": diag or None,
        "data_quality": data_quality,
    }
