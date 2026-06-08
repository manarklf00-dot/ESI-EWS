"""Build weekly ESI features from free market data."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from backend.data.fetch_market import load_or_fetch
from backend.data.tickers import SECTOR_ETFS

ROLL_Z = 52  # 1-year rolling z-score — no look-ahead


def _roll_zscore(s: pd.Series, window: int = ROLL_Z) -> pd.Series:
    mu = s.rolling(window, min_periods=26).mean()
    sd = s.rolling(window, min_periods=26).std()
    return (s - mu) / sd.replace(0, np.nan)


def _pivot_close(prices: pd.DataFrame) -> pd.DataFrame:
    wide = prices.pivot_table(index="date", columns="ticker", values="Close", aggfunc="last")
    return wide.sort_index().ffill()


def _pivot_volume(prices: pd.DataFrame) -> pd.Series:
    vol = prices.pivot_table(index="date", columns="ticker", values="Volume", aggfunc="last")
    return vol["SPY"].sort_index().ffill() if "SPY" in vol.columns else pd.Series(dtype=float)


def _to_weekly(daily: pd.DataFrame) -> pd.DataFrame:
    return daily.resample("W-FRI").last()


def _sector_correlation(weekly_ret: pd.DataFrame, cols: list[str], window: int = 4) -> pd.Series:
    """High avg pairwise correlation = synchronized sector expectations."""
    out = []
    arr = weekly_ret[cols].values
    for i in range(len(arr)):
        w = arr[max(0, i - window + 1) : i + 1]
        if w.shape[0] < 2 or np.isnan(w).all():
            out.append(np.nan)
            continue
        c = np.corrcoef(w.T)
        if c is None or np.isnan(c).all():
            out.append(np.nan)
            continue
        tri = c[np.triu_indices_from(c, k=1)]
        out.append(float(np.nanmean(tri)))
    return pd.Series(out, index=weekly_ret.index)


def build_weekly_frame() -> pd.DataFrame:
    """
    Free-data ESI (Yahoo Finance, no API key):
      Analyst sync     → rising cross-sector return correlation
      Institutional    → credit risk-on (HYG/LQD) + volume pressure
      Retail sync      → small-cap herd (IWM/SPY) + tech fear (VXN/VIX)
      Crowding         → momentum + tech concentration (QQQ/SPY)
    """
    prices = load_or_fetch(start="2016-01-01")
    close = _pivot_close(prices)
    spy_vol = _pivot_volume(prices)

    weekly_close = _to_weekly(close)
    weekly_ret = weekly_close.pct_change()

    sector_cols = [c for c in SECTOR_ETFS if c in weekly_ret.columns]
    if len(sector_cols) < 5:
        raise ValueError("Insufficient sector ETF data from Yahoo Finance")

    week = pd.DataFrame(index=weekly_close.index)
    week["week_end"] = week.index
    week["vix"] = weekly_close["^VIX"]
    week["vxn"] = weekly_close["^VXN"]
    week["return_sector"] = weekly_ret["SPY"]

    # Layer 1: sector co-movement (synchronization)
    sector_corr = _sector_correlation(weekly_ret, sector_cols, window=4)
    week["analyst_sync"] = _roll_zscore(sector_corr)

    # Layer 2: institutional credit appetite + flow confirmation
    hy_lqd = weekly_close["HYG"] / weekly_close["LQD"]
    credit_on = hy_lqd.pct_change(4)
    spy_flow = _to_weekly(spy_vol).pct_change(4)
    week["institutional_sync"] = (_roll_zscore(credit_on) + _roll_zscore(spy_flow)) / 2

    # Layer 3: retail / tech fear herd
    vxn_vix = weekly_close["^VXN"] / weekly_close["^VIX"]
    iwm_beta = weekly_ret["IWM"] - weekly_ret["SPY"]
    week["retail_sync"] = (_roll_zscore(vxn_vix) + _roll_zscore(iwm_beta.rolling(4, min_periods=2).mean())) / 2

    sync_cols = ["analyst_sync", "institutional_sync", "retail_sync"]
    valid = week[sync_cols].dropna()
    if len(valid) < 52:
        raise ValueError("Insufficient weekly history for ESI")

    # PCA fit on full history for stable index (features already rolling-zscored)
    X = StandardScaler().fit_transform(valid)
    week.loc[valid.index, "esi"] = PCA(n_components=1).fit_transform(X).ravel()

    # Crowding: momentum + tech concentration
    mom = weekly_ret["SPY"].rolling(13, min_periods=8).sum()
    qqq_crowd = (weekly_close["QQQ"] / weekly_close["SPY"]).pct_change(13)
    week["crowding"] = (_roll_zscore(mom) + _roll_zscore(qqq_crowd)) / 2
    week["interaction"] = week["esi"] * week["crowding"]
    week["esi_persist"] = week["esi"].clip(lower=0).rolling(8, min_periods=4).mean()

    week["date"] = week["week_end"].dt.strftime("%Y-%m-%d")
    week = week.dropna(subset=["esi", "crowding", "vix", "vxn", "return_sector"])
    week = week[week["week_end"] >= "2018-01-01"].reset_index(drop=True)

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
