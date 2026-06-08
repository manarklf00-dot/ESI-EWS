"""Out-of-sample validation: ESI-EWS vs VIX/VXN benchmarks."""

from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score, roc_auc_score, roc_curve

from backend.engine.probit_model import FEATURES, fit_probit, predict_proba
from backend.engine.validation import granger_esi_leads_vxn, interaction_lr_test


def _auc_safe(y_true, y_score):
    y_true = np.asarray(y_true)
    y_score = np.asarray(y_score)
    mask = ~np.isnan(y_true) & ~np.isnan(y_score)
    y_true, y_score = y_true[mask], y_score[mask]
    if len(np.unique(y_true)) < 2:
        return float("nan")
    auc = float(roc_auc_score(y_true, y_score))
    return max(auc, 1.0 - auc)


def _benchmark_auc(frame: pd.DataFrame, col: str) -> float:
    sub = frame.dropna(subset=[col, "stress"])
    if sub.empty:
        return float("nan")
    return _auc_safe(sub["stress"].astype(int), sub[col].astype(float))


def _optimal_threshold(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Youden's J on train sample — balances sensitivity and specificity."""
    fpr, tpr, thr = roc_curve(y_true, y_score)
    j = tpr - fpr
    if len(thr) == 0:
        return 0.5
    return float(thr[np.argmax(j)])


def _alert_levels(prob: float, thr: dict) -> str:
    if prob >= thr["high"]:
        return "high"
    if prob >= thr["elevated"]:
        return "elevated"
    if prob >= thr["watch"]:
        return "watch"
    return "normal"


def estimate_lead_weeks(frame: pd.DataFrame, prob_col: str = "stress_probability", threshold: float = 0.40):
    leads = []
    for d in frame[frame["stress"] == 1]["week_end"].tolist():
        prior = frame[(frame["week_end"] < d) & (frame[prob_col] >= threshold)]
        if not prior.empty:
            leads.append((d - prior["week_end"].max()).days / 7)
    return float(np.mean(leads)) if leads else float("nan")


def run_backtest(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    res, train, test, work_z, moments = fit_probit(df)

    work_z["stress_probability"] = predict_proba(res, work_z, moments)
    train_mask = work_z["week_end"] <= train["week_end"].max()
    y_train = train["stress"].astype(int).values
    p_train = work_z.loc[train_mask, "stress_probability"].values

    t_star = _optimal_threshold(y_train, p_train)
    alert_thr = {
        "watch": max(0.25, t_star - 0.10),
        "elevated": max(0.40, t_star),
        "high": min(0.85, t_star + 0.12),
    }

    work_z["alert_level"] = work_z["stress_probability"].apply(lambda p: _alert_levels(p, alert_thr))

    # Score every week with model features (incl. latest — stress label unknown until horizon passes)
    scored = df.dropna(subset=FEATURES).copy()
    full = scored.merge(
        work_z[["week_end", "stress_probability", "alert_level"]],
        on="week_end",
        how="left",
    )

    test_scored = full[
        (full["week_end"] > train["week_end"].max()) & full["stress"].notna()
    ].copy()
    y_test = test_scored["stress"].astype(int)
    p_test = test_scored["stress_probability"]
    pred_test = (p_test >= alert_thr["elevated"]).astype(int)

    diag = {
        "granger": granger_esi_leads_vxn(full),
        "interaction_lr": interaction_lr_test(df),
        "train_stress_rate": float(train["stress"].mean()),
        "test_stress_rate": float(test_scored["stress"].mean()),
        "data_source": __import__("backend.config", fromlist=["DATA_SOURCE"]).DATA_SOURCE,
        "alert_thresholds": alert_thr,
        "optimal_train_threshold": t_star,
    }

    rows = [
        {
            "model": "ESI-EWS",
            "auc": _auc_safe(y_test, p_test),
            "precision_score": float(precision_score(y_test, pred_test, zero_division=0)),
            "recall": float(recall_score(y_test, pred_test, zero_division=0)),
            "lead_weeks_mean": estimate_lead_weeks(test_scored, threshold=alert_thr["elevated"]),
            "n_obs": int(len(test_scored)),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        {
            "model": "VIX",
            "auc": _benchmark_auc(test_scored, "vix"),
            "precision_score": float("nan"),
            "recall": float("nan"),
            "lead_weeks_mean": float("nan"),
            "n_obs": int(len(test_scored)),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        {
            "model": "VXN",
            "auc": _benchmark_auc(test_scored, "vxn"),
            "precision_score": float("nan"),
            "recall": float("nan"),
            "lead_weeks_mean": float("nan"),
            "n_obs": int(len(test_scored)),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
    ]
    return full, pd.DataFrame(rows), diag
