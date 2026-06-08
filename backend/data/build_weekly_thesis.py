"""Build weekly ESI features from Chapter 3 thesis CSVs."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from backend.config import PANEL_QUARTERLY_PATH, TIMESERIES_WEEKLY_PATH
from backend.data.validate_thesis import ThesisDataError, validate_panel_quarterly, validate_timeseries_weekly

ROLL_Z = 52


def _roll_zscore(s: pd.Series, window: int = ROLL_Z) -> pd.Series:
    mu = s.rolling(window, min_periods=26).mean()
    sd = s.rolling(window, min_periods=26).std()
    return (s - mu) / sd.replace(0, np.nan)


def _sector_iop_weekly(weekly: pd.DataFrame, panel_path: str) -> pd.Series:
    """Map quarterly sector-mean IOp to weeks (constant within calendar quarter)."""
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
    return out["iop_sector"]


def build_weekly_frame() -> pd.DataFrame:
    """
    Thesis-data ESI (Chapter 3 variables):
      Analyst sync      → low EPS dispersion + net upgrades
      Institutional     → ΔIOp sector + ETF flows
      Retail sync       → CBOE retail sentiment
      Crowding          → sector IOp (SEC 13F panel)
    """
    validate_timeseries_weekly()
    ts = pd.read_csv(TIMESERIES_WEEKLY_PATH, parse_dates=["week_end"]).sort_values("week_end")

    week = pd.DataFrame(index=ts.index)
    week["week_end"] = ts["week_end"]
    week["vix"] = ts["vix"]
    week["vxn"] = ts["vxn"]
    week["return_sector"] = ts["return_sector"]

    # Analyst: consensus (low dispersion) + directional upgrades
    disp = ts["eps_dispersion_sector"].astype(float)
    upgrades = ts["net_upgrades_sector"].astype(float)
    week["analyst_sync"] = (_roll_zscore(-disp) + _roll_zscore(upgrades)) / 2

    # Institutional: positioning change + fund flows
    diop = ts["delta_iop_sector"].astype(float) if "delta_iop_sector" in ts.columns else pd.Series(np.nan, index=ts.index)
    etf = ts["etf_flow"].astype(float)
    if diop.notna().sum() >= 50:
        week["institutional_sync"] = (_roll_zscore(diop) + _roll_zscore(etf)) / 2
    else:
        week["institutional_sync"] = _roll_zscore(etf)

    # Retail: CBOE equity put/call sentiment
    week["retail_sync"] = _roll_zscore(ts["retail_sentiment"].astype(float))

    sync_cols = ["analyst_sync", "institutional_sync", "retail_sync"]
    valid = week[sync_cols].dropna()
    if len(valid) < 52:
        raise ThesisDataError("Insufficient weekly history for ESI PCA")

    X = StandardScaler().fit_transform(valid)
    week.loc[valid.index, "esi"] = PCA(n_components=1).fit_transform(X).ravel()

    # Crowding from SEC 13F sector IOp
    panel_meta = validate_panel_quarterly()
    if panel_meta:
        iop_sector = _sector_iop_weekly(week, PANEL_QUARTERLY_PATH)
        week["crowding"] = _roll_zscore(iop_sector)
    else:
        week["crowding"] = _roll_zscore(etf)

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
