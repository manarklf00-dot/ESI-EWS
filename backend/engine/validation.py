"""Granger and H3 interaction diagnostics."""

import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.tsa.stattools import grangercausalitytests

from backend.config import TRAIN_END
from backend.engine.probit_model import FEATURES, standardize_features


def granger_esi_leads_vxn(df: pd.DataFrame, maxlag: int = 4) -> dict:
    sub = df.dropna(subset=["stress_probability", "vxn"]).copy()
    sub["d_vxn"] = sub["vxn"].diff()
    sub = sub.dropna()
    if len(sub) < 30:
        return {"error": "insufficient data"}
    try:
        result = grangercausalitytests(sub[["d_vxn", "stress_probability"]].astype(float), maxlag=maxlag, verbose=False)
        pvals = [result[lag][0]["ssr_ftest"][1] for lag in range(1, maxlag + 1)]
        return {
            "min_pvalue": float(min(pvals)),
            "best_lag": int(pvals.index(min(pvals)) + 1),
            "conclusion": "leads" if min(pvals) < 0.05 else "no_granger",
        }
    except Exception as e:
        return {"error": str(e)}


def interaction_lr_test(df: pd.DataFrame) -> dict:
    work = df.dropna(subset=FEATURES + ["stress"]).copy()
    work_z, _ = standardize_features(work)
    train_z = work_z[work_z["week_end"] <= TRAIN_END]
    y = train_z["stress"].astype(int)

    full = sm.Probit(y, sm.add_constant(train_z[FEATURES].astype(float))).fit(disp=0)
    reduced_cols = [c for c in FEATURES if c != "interaction"]
    reduced = sm.Probit(y, sm.add_constant(train_z[reduced_cols].astype(float))).fit(disp=0)
    lr_stat = 2 * (full.llf - reduced.llf)
    pval = float(1 - stats.chi2.cdf(lr_stat, df=1))
    return {"lr_statistic": float(lr_stat), "pvalue": pval, "interaction_significant": pval < 0.05}
