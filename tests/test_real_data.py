"""Pipeline must refuse stale, incomplete, or non-real data."""

import sys

import pandas as pd
import pytest

sys.path.insert(0, ".")

from backend.data.validate import DataValidationError, validate_market_prices


def _sample_real_frame():
    dates = pd.date_range("2024-01-01", periods=600, freq="B")
    rows = []
    for t in ["SPY", "^VIX", "^VXN", "HYG", "LQD", "QQQ", "IWM"] + [
        "XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLRE", "XLB"
    ]:
        price = 100.0 if t == "SPY" else 20.0
        for d in dates:
            rows.append({"date": d, "ticker": t, "Close": price})
    return pd.DataFrame(rows)


def test_rejects_empty():
    with pytest.raises(DataValidationError):
        validate_market_prices(pd.DataFrame())


def test_rejects_stale():
    df = _sample_real_frame()
    df["date"] = df["date"] - pd.Timedelta(days=30)
    with pytest.raises(DataValidationError, match="stale"):
        validate_market_prices(df)


def test_accepts_fresh_complete():
    from datetime import datetime, timezone

    df = _sample_real_frame()
    # Use recent dates so staleness check passes
    offset = pd.Timestamp.now() - df["date"].max()
    df["date"] = df["date"] + offset
    df.loc[df["ticker"] == "SPY", "Close"] = 500.0
    df.loc[df["ticker"] == "^VIX", "Close"] = 18.0
    meta = validate_market_prices(df, fetched_at=datetime.now(timezone.utc))
    assert meta["source"] == "yahoo_finance"
    assert meta["tickers"] == 17
