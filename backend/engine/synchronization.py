"""ESI — Expectation Synchronization Index from real market data."""

from backend.data.build_weekly import build_weekly_frame


def build_synchronization_frame():
    """Build weekly ESI frame from Yahoo Finance (real data only)."""
    return build_weekly_frame()
