"""Validate that market data is real, complete, and fresh."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pandas as pd

from backend.data.tickers import ALL_TICKERS, CORE_TICKERS

MAX_STALE_DAYS = 10
MIN_HISTORY_ROWS = 500
MIN_TICKER_COVERAGE = 0.95


class DataValidationError(RuntimeError):
    """Raised when data fails real-data checks."""


def validate_market_prices(df: pd.DataFrame, fetched_at: datetime | None = None) -> dict:
    """
    Fail fast if data looks incomplete, synthetic, or stale.
    No mock/fallback — pipeline must not run on bad data.
    """
    if df is None or df.empty:
        raise DataValidationError("Market price dataframe is empty")

    required = {"date", "ticker", "Close"}
    missing_cols = required - set(df.columns)
    if missing_cols:
        raise DataValidationError(f"Missing columns: {sorted(missing_cols)}")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    latest = df["date"].max()
    if pd.isna(latest):
        raise DataValidationError("No valid dates in market data")

    now = fetched_at or datetime.now(timezone.utc)
    if latest.tzinfo is None:
        latest_utc = latest.tz_localize("UTC")
    else:
        latest_utc = latest.tz_convert("UTC")

    age_days = (now - latest_utc.to_pydatetime()).days
    if age_days > MAX_STALE_DAYS:
        raise DataValidationError(
            f"Market data is {age_days} days old (latest={latest.date()}). "
            f"Re-fetch required; will not run on stale data."
        )

    tickers_present = set(df["ticker"].dropna().unique())
    expected = set(ALL_TICKERS)
    coverage = len(tickers_present & expected) / len(expected)
    if coverage < MIN_TICKER_COVERAGE:
        missing = sorted(expected - tickers_present)
        raise DataValidationError(
            f"Only {coverage:.0%} tickers present. Missing: {missing[:5]}…"
        )

    for t in CORE_TICKERS:
        sub = df[df["ticker"] == t].dropna(subset=["Close"])
        if len(sub) < MIN_HISTORY_ROWS:
            raise DataValidationError(f"Insufficient history for {t}: {len(sub)} rows")
        if sub["Close"].isna().mean() > 0.05:
            raise DataValidationError(f"Too many NaN prices for {t}")

    # Sanity: prices must be positive and within plausible ranges
    spy = df[df["ticker"] == "SPY"]["Close"].dropna()
    if spy.empty or spy.iloc[-1] < 50 or spy.iloc[-1] > 2000:
        raise DataValidationError(f"SPY price out of range: {spy.iloc[-1] if not spy.empty else 'n/a'}")

    vix = df[df["ticker"] == "^VIX"]["Close"].dropna()
    if vix.empty or vix.iloc[-1] < 5 or vix.iloc[-1] > 100:
        raise DataValidationError(f"VIX level implausible: {vix.iloc[-1] if not vix.empty else 'n/a'}")

    return {
        "source": "yahoo_finance",
        "latest_market_date": str(latest.date()),
        "age_days": age_days,
        "tickers": len(tickers_present & expected),
        "rows": int(len(df)),
        "validated_at": now.isoformat(),
    }
