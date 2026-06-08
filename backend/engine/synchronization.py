"""ESI — Expectation Synchronization Index from thesis or market data."""

from backend.config import USE_THESIS_DATA


def build_synchronization_frame():
    """Build weekly ESI frame from Chapter 3 thesis CSVs (default) or Yahoo proxies."""
    if USE_THESIS_DATA:
        from backend.data.build_weekly_thesis import build_weekly_frame as build_thesis
        from backend.data.thesis_sync import ensure_thesis_csvs

        ensure_thesis_csvs()
        return build_thesis()

    from backend.data.build_weekly import build_weekly_frame as build_yahoo

    return build_yahoo()
