"""Validate Chapter 3 thesis CSVs before running ESI-EWS."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone

import pandas as pd

from backend.config import PANEL_QUARTERLY_PATH, THESIS_META_PATH, TIMESERIES_WEEKLY_PATH

MAX_STALE_DAYS = 14
MIN_WEEKS = 100

REQUIRED_WEEKLY = [
    "week_end",
    "eps_dispersion_sector",
    "net_upgrades_sector",
    "etf_flow",
    "retail_sentiment",
    "return_sector",
    "vxn",
    "vix",
]

AGENT_COLUMNS = {
    "analyst": ["eps_dispersion_sector", "net_upgrades_sector"],
    "institutional": ["delta_iop_sector", "etf_flow"],
    "retail": ["retail_sentiment"],
}


class ThesisDataError(RuntimeError):
    """Raised when thesis CSVs fail validation."""


def validate_timeseries_weekly(
    path: str = TIMESERIES_WEEKLY_PATH,
    fetched_at: datetime | None = None,
) -> dict:
    if not os.path.isfile(path):
        raise ThesisDataError(f"Missing thesis timeseries: {path}")

    df = pd.read_csv(path, parse_dates=["week_end"])
    if df.empty:
        raise ThesisDataError("timeseries_weekly.csv is empty")

    missing = [c for c in REQUIRED_WEEKLY if c not in df.columns]
    if missing:
        raise ThesisDataError(f"timeseries_weekly.csv missing columns: {missing}")

    if len(df) < MIN_WEEKS:
        raise ThesisDataError(f"Only {len(df)} weeks — need at least {MIN_WEEKS}")

    latest = df["week_end"].max()
    now = fetched_at or datetime.now(timezone.utc)
    latest_utc = latest.tz_localize("UTC") if latest.tzinfo is None else latest.tz_convert("UTC")
    age_days = (now - latest_utc.to_pydatetime()).days
    if age_days > MAX_STALE_DAYS:
        raise ThesisDataError(
            f"Thesis weekly data is {age_days} days old (latest={latest.date()}). "
            f"Run ./refresh_thesis_data.sh"
        )

    coverage = {}
    for agent, cols in AGENT_COLUMNS.items():
        ok = all(df[c].notna().sum() >= MIN_WEEKS * 0.5 for c in cols if c in df.columns)
        coverage[agent] = ok
        for c in cols:
            if c in df.columns:
                coverage[f"{agent}:{c}"] = int(df[c].notna().sum())

    if not coverage.get("analyst") or not coverage.get("retail"):
        raise ThesisDataError(f"Insufficient agent coverage: {coverage}")

    meta = {
        "source": "thesis_panel",
        "agents": {
            "analyst": "DoltHub EPS dispersion + yfinance net upgrades",
            "institutional": "SEC 13F ΔIOp + ETF.com QQQ flows",
            "retail": "CBOE equity put/call sentiment",
        },
        "latest_week": latest.strftime("%Y-%m-%d"),
        "n_weeks": int(len(df)),
        "coverage": coverage,
        "validated_at": now.isoformat(),
    }
    os.makedirs(os.path.dirname(THESIS_META_PATH), exist_ok=True)
    with open(THESIS_META_PATH, "w") as f:
        json.dump(meta, f, indent=2)
    return meta


def validate_panel_quarterly(path: str = PANEL_QUARTERLY_PATH) -> dict | None:
    if not os.path.isfile(path):
        return None
    df = pd.read_csv(path)
    if "IOp" not in df.columns or df["IOp"].notna().sum() < 50:
        raise ThesisDataError("panel_quarterly.csv missing IOp for crowding")
    return {"n_rows": int(len(df)), "iop_rows": int(df["IOp"].notna().sum())}
