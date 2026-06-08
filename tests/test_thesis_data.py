"""Thesis CSV validation and ESI feature build."""

import os
import sys

import pandas as pd
import pytest

sys.path.insert(0, ".")

from backend.config import PANEL_QUARTERLY_PATH, THESIS_DIR, TIMESERIES_WEEKLY_PATH
from backend.data.thesis_sync import ensure_thesis_csvs
from backend.data.validate_thesis import ThesisDataError, validate_timeseries_weekly


@pytest.fixture(scope="module")
def thesis_csvs():
    os.makedirs(THESIS_DIR, exist_ok=True)
    ensure_thesis_csvs()
    if not os.path.isfile(TIMESERIES_WEEKLY_PATH):
        pytest.skip("thesis timeseries not available")
    return TIMESERIES_WEEKLY_PATH


def test_thesis_csvs_present(thesis_csvs):
    assert os.path.isfile(thesis_csvs)
    assert os.path.isfile(PANEL_QUARTERLY_PATH)


def test_validates_thesis_weekly(thesis_csvs):
    from datetime import datetime, timezone

    df = pd.read_csv(thesis_csvs, parse_dates=["week_end"])
    offset = pd.Timestamp.now(tz="UTC") - df["week_end"].max().tz_localize("UTC")
    df["week_end"] = df["week_end"] + offset
    tmp = os.path.join(THESIS_DIR, "_test_timeseries.csv")
    df.to_csv(tmp, index=False)
    meta = validate_timeseries_weekly(tmp, fetched_at=datetime.now(timezone.utc))
    assert meta["source"] == "thesis_panel"
    assert meta["n_weeks"] >= 100
    os.remove(tmp)


def test_build_weekly_thesis(thesis_csvs):
    import backend.data.build_weekly_thesis as bw
    from backend.data.data_quality import quality_summary

    frame = bw.build_weekly_frame()
    assert len(frame) >= 100
    for col in ["esi", "analyst_sync", "institutional_sync", "retail_sync", "crowding"]:
        assert col in frame.columns
        assert frame[col].notna().sum() > 50
    assert bw.LAST_QUALITY is not None
    summary = quality_summary(bw.LAST_QUALITY, frame["date"].max())
    assert summary["overall"] in ("fresh", "partial", "fallback")
    assert "analyst" in summary["agents"]


def test_rejects_missing_thesis():
    with pytest.raises(ThesisDataError):
        validate_timeseries_weekly("/nonexistent/timeseries_weekly.csv")
