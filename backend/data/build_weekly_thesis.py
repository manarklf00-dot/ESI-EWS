"""Build weekly ESI features from Chapter 3 thesis CSVs."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from backend.config import PANEL_QUARTERLY_PATH, TIMESERIES_WEEKLY_PATH
from backend.data.data_quality import QUALITY_FALLBACK, QUALITY_PARTIAL, build_quality_flags
from backend.data.validate_thesis import ThesisDataError, validate_panel_quarterly, validate_timeseries_weekly

ROLL_Z = 52

# Module-level quality frame for diagnostics export
LAST_QUALITY: pd.DataFrame | None = None


def _roll_zscore(s: pd.Series, window: int = ROLL_Z) -> pd.Series:
    mu = s.rolling(window, min_periods=26).mean()
    sd = s.rolling(window, min_periods=26).std()
    z = (s - mu) / sd.replace(0, np.nan)
    # Flat quarterly series (13F lag): treat as neutral rather than NaN
    return z.fillna(0.0)


def _avg_z(*series: pd.Series) -> pd.Series:
    stacked = pd.concat(series, axis=1)
    return stacked.mean(axis=1, skipna=True)


def _ffill_quarterly(s: pd.Series, limit: int = 13) -> pd.Series:
    return s.ffill(limit=limit)


def _sector_iop_weekly(weekly: pd.DataFrame, panel_path: str) -> pd.Series:
    panel = pd.read_csv(panel_path)
    if "IOp" not in panel.columns:
        raise ThesisDataError("panel_quarterly.csv has no IOp column")

    sector_q = (
        panel.dropna(subset=["IOp"])
        .groupby(["year", "quarter"], as_index=False)["IOp"]
        .mean()
        .rename(columns={"IOp": "iop_sector"})
    )
    out = weekly.copy()
    out["year"] = out["week_end"].dt.year
    out["quarter"] = out["week_end"].dt.quarter
    out = out.merge(sector_q, on=["year", "quarter"], how="left")
    return _ffill_quarterly(out["iop_sector"])


def build_weekly_frame() -> pd.DataFrame:
    """
    Thesis-data ESI (Chapter 3 variables):
      Analyst sync      → EPS dispersion + revision + net upgrades
      Institutional     → ΔIOp sector + ETF flows
      Retail sync       → CBOE retail sentiment
      Crowding          → sector IOp (SEC 13F panel)
    """
    global LAST_QUALITY

    validate_timeseries_weekly()
    ts = pd.read_csv(TIMESERIES_WEEKLY_PATH, parse_dates=["week_end"]).sort_values("week_end")

    week = pd.DataFrame(index=ts.index)
    week["week_end"] = ts["week_end"]
    week["vix"] = ts["vix"]
    week["vxn"] = ts["vxn"]
    week["return_sector"] = ts["return_sector"]

    # Analyst: consensus (low dispersion) + revisions + upgrades (Chapter 3 H1/H2)
    disp = _ffill_quarterly(ts["eps_dispersion_sector"].astype(float), limit=4)
    upgrades = ts["net_upgrades_sector"].astype(float)
    revision = (
        _ffill_quarterly(ts["eps_revision_sector"].astype(float), limit=4)
        if "eps_revision_sector" in ts.columns
        else pd.Series(np.nan, index=ts.index)
    )
    week["analyst_sync"] = _avg_z(_roll_zscore(-disp), _roll_zscore(revision), _roll_zscore(upgrades))

    # Institutional: positioning change + fund flows
    diop_raw = ts["delta_iop_sector"].astype(float) if "delta_iop_sector" in ts.columns else pd.Series(np.nan, index=ts.index)
    diop = _ffill_quarterly(diop_raw, limit=13)
    etf = ts["etf_flow"].astype(float)
    week["institutional_sync"] = _avg_z(_roll_zscore(diop), _roll_zscore(etf))

    week["retail_sync"] = _roll_zscore(ts["retail_sentiment"].astype(float))

    sync_cols = ["analyst_sync", "institutional_sync", "retail_sync"]
    valid = week[sync_cols].dropna()
    if len(valid) < 52:
        raise ThesisDataError("Insufficient weekly history for ESI PCA")

    X = StandardScaler().fit_transform(valid)
    week.loc[valid.index, "esi"] = PCA(n_components=1).fit_transform(X).ravel()

    panel_meta = validate_panel_quarterly()
    crowding_etf = _roll_zscore(etf)
    crowding_iop = pd.Series(np.nan, index=week.index)
    if panel_meta:
        iop_sector = _sector_iop_weekly(week, PANEL_QUARTERLY_PATH)
        crowding_iop = _roll_zscore(iop_sector)
        week["crowding"] = crowding_iop.where(crowding_iop.notna(), crowding_etf)
    else:
        week["crowding"] = crowding_etf

    quality = build_quality_flags(ts, week)
    etf_crowding_used = crowding_iop.isna() if panel_meta else pd.Series(True, index=week.index)
    quality.loc[etf_crowding_used, "crowding_quality"] = QUALITY_FALLBACK
    for i in quality.index:
        vals = [
            quality.at[i, "analyst_quality"],
            quality.at[i, "institutional_quality"],
            quality.at[i, "retail_quality"],
            quality.at[i, "crowding_quality"],
        ]
        if QUALITY_FALLBACK in vals:
            quality.at[i, "overall_quality"] = QUALITY_FALLBACK
        elif QUALITY_PARTIAL in vals:
            quality.at[i, "overall_quality"] = QUALITY_PARTIAL
        else:
            quality.at[i, "overall_quality"] = "fresh"
    LAST_QUALITY = quality

    week["interaction"] = week["esi"] * week["crowding"]
    week["esi_persist"] = week["esi"].clip(lower=0).rolling(8, min_periods=4).mean()
    week["date"] = week["week_end"].dt.strftime("%Y-%m-%d")

    week = week.dropna(subset=["esi", "crowding", "vix", "vxn", "return_sector"])
    week = week[week["week_end"] >= "2020-01-01"].reset_index(drop=True)

    return week[
        [
            "date",
            "week_end",
            "esi",
            "analyst_sync",
            "institutional_sync",
            "retail_sync",
            "crowding",
            "interaction",
            "esi_persist",
            "vxn",
            "vix",
            "return_sector",
        ]
    ]
