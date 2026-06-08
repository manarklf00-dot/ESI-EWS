"""Fetch free market data via Yahoo Finance (no API key)."""

from __future__ import annotations

import os
from datetime import datetime, timezone

import pandas as pd
import yfinance as yf

from backend.config import MARKET_CACHE
from backend.data.tickers import ALL_TICKERS, CORE_TICKERS, SECTOR_ETFS
from backend.data.validate import DataValidationError, validate_market_prices


def fetch_prices(start: str = "2015-01-01", end: str | None = None) -> pd.DataFrame:
    """Download daily OHLCV from Yahoo Finance. Raises on incomplete data."""
    os.makedirs(os.path.dirname(MARKET_CACHE), exist_ok=True)

    raw = yf.download(
        ALL_TICKERS,
        start=start,
        end=end,
        progress=False,
        auto_adjust=True,
        group_by="ticker",
    )

    rows = []
    for ticker in ALL_TICKERS:
        if ticker not in raw.columns.get_level_values(0):
            continue
        sub = raw[ticker].copy()
        sub["ticker"] = ticker
        sub = sub.reset_index()
        rows.append(sub)

    if not rows:
        raise DataValidationError("Yahoo Finance returned no price data")

    out = pd.concat(rows, ignore_index=True)
    out.rename(columns={"Date": "date"}, inplace=True)
    out["date"] = pd.to_datetime(out["date"])

    meta = validate_market_prices(out)
    out.to_csv(MARKET_CACHE, index=False)

    meta_path = MARKET_CACHE.replace(".csv", "_meta.json")
    import json

    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    return out


def load_or_fetch(start: str = "2015-01-01", max_age_hours: int = 24, force: bool = False) -> pd.DataFrame:
    """Use cache only if fresh AND passes validation; otherwise re-download."""
    if not force and os.path.isfile(MARKET_CACHE):
        age_h = (datetime.now(timezone.utc).timestamp() - os.path.getmtime(MARKET_CACHE)) / 3600
        if age_h < max_age_hours:
            df = pd.read_csv(MARKET_CACHE, parse_dates=["date"])
            if len(df) > 100:
                try:
                    validate_market_prices(df)
                    return df
                except DataValidationError:
                    pass  # stale or bad cache → re-fetch

    return fetch_prices(start=start)
