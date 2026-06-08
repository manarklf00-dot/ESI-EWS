"""Define forward-looking systemic stress events."""

import numpy as np
import pandas as pd

from backend.config import HORIZON_WEEKS, STRESS_PERCENTILE, TRAIN_END


def _forward_max_vxn(vxn: pd.Series, horizon: int) -> pd.Series:
    out = []
    for i in range(len(vxn)):
        window = vxn.iloc[i + 1 : i + 1 + horizon]
        out.append(float(window.max()) if len(window) else np.nan)
    return pd.Series(out, index=vxn.index)


def _forward_drawdown(returns: pd.Series, horizon: int) -> pd.Series:
    out = []
    for i in range(len(returns)):
        w = returns.iloc[i + 1 : i + 1 + horizon]
        if len(w) == 0:
            out.append(np.nan)
            continue
        cum = (1 + w).cumprod()
        peak = cum.cummax()
        out.append(float(((cum / peak) - 1).min()))
    return pd.Series(out, index=returns.index)


def label_stress_events(df: pd.DataFrame, vxn_col: str = "vxn", train_end: str = TRAIN_END) -> pd.DataFrame:
    out = df.copy()
    vxn = out[vxn_col].astype(float)
    rets = out["return_sector"].astype(float)

    train_mask = out["week_end"] <= train_end
    vxn_threshold = float(np.nanpercentile(vxn[train_mask], STRESS_PERCENTILE))

    out["future_max_vxn"] = _forward_max_vxn(vxn, HORIZON_WEEKS)
    out["future_drawdown"] = _forward_drawdown(rets, HORIZON_WEEKS)
    out["vxn_threshold"] = vxn_threshold

    stress_vxn = out["future_max_vxn"] >= vxn_threshold
    stress_dd = out["future_drawdown"] <= -0.08
    out["stress"] = (stress_vxn | stress_dd).astype(float)
    out.loc[out["future_max_vxn"].isna() & out["future_drawdown"].isna(), "stress"] = np.nan

    return out
