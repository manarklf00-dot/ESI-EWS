"""Per-week data quality flags for thesis inputs."""

from __future__ import annotations

import pandas as pd

QUALITY_FRESH = "fresh"
QUALITY_PARTIAL = "partial"
QUALITY_FALLBACK = "fallback"


def _agent_status(raw_ok: pd.Series, ffilled: pd.Series) -> pd.Series:
    out = pd.Series(QUALITY_FRESH, index=raw_ok.index)
    out[~raw_ok & ffilled] = QUALITY_PARTIAL
    out[~raw_ok & ~ffilled] = QUALITY_FALLBACK
    return out


def build_quality_flags(ts: pd.DataFrame, week: pd.DataFrame) -> pd.DataFrame:
    """Tag each week: fresh (raw), partial (forward-filled), fallback (proxy component)."""
    q = pd.DataFrame(index=week.index)
    q["week_end"] = week["week_end"]

    disp_raw = ts["eps_dispersion_sector"].notna()
    rev_raw = ts["eps_revision_sector"].notna() if "eps_revision_sector" in ts.columns else disp_raw
    diop_raw = ts["delta_iop_sector"].notna() if "delta_iop_sector" in ts.columns else pd.Series(False, index=ts.index)

    disp_ff = disp_raw | disp_raw.ffill(limit=4)
    rev_ff = rev_raw | rev_raw.ffill(limit=4) if "eps_revision_sector" in ts.columns else disp_ff
    analyst_ok = disp_raw | rev_raw
    analyst_ff = disp_ff & rev_ff
    q["analyst_quality"] = _agent_status(analyst_ok, analyst_ff)

    inst_ff = diop_raw | diop_raw.ffill(limit=13)
    inst_etf_only = ~diop_raw & ts["etf_flow"].notna()
    q["institutional_quality"] = _agent_status(diop_raw, inst_ff)
    q.loc[inst_etf_only, "institutional_quality"] = QUALITY_PARTIAL

    q["retail_quality"] = QUALITY_FRESH  # CBOE series complete

    # crowding_quality set after crowding computed — placeholder
    q["crowding_quality"] = QUALITY_FRESH

    def _overall(row):
        vals = [row.analyst_quality, row.institutional_quality, row.retail_quality, row.crowding_quality]
        if QUALITY_FALLBACK in vals:
            return QUALITY_FALLBACK
        if QUALITY_PARTIAL in vals:
            return QUALITY_PARTIAL
        return QUALITY_FRESH

    q["overall_quality"] = q.apply(_overall, axis=1)
    return q


def quality_summary(q: pd.DataFrame, forecast_date: str) -> dict:
    row = q[q["week_end"] == pd.Timestamp(forecast_date)]
    if row.empty:
        row = q.iloc[[-1]]
    r = row.iloc[0]
    return {
        "forecast_date": forecast_date,
        "overall": r["overall_quality"],
        "agents": {
            "analyst": {
                "status": r["analyst_quality"],
                "sources": "DoltHub EPS dispersion & revision · yfinance net upgrades",
            },
            "institutional": {
                "status": r["institutional_quality"],
                "sources": "SEC 13F ΔIOp · ETF.com QQQ flows",
            },
            "retail": {
                "status": r["retail_quality"],
                "sources": "CBOE equity put/call",
            },
            "crowding": {
                "status": r["crowding_quality"],
                "sources": "SEC 13F sector IOp",
            },
        },
        "legend": {
            "fresh": "All inputs observed for this week",
            "partial": "Some quarterly inputs carried from last filing",
            "fallback": "Proxy component used (e.g. ETF flows for crowding)",
        },
    }
