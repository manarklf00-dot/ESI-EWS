"""Probit: P(Systemic Stress) = f(ESI, Crowding, ESI × Crowding, persistence)."""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.isotonic import IsotonicRegression

from backend.config import TRAIN_END

FEATURES = ["esi", "crowding", "interaction", "esi_persist"]


def _fit_moments(labeled: pd.DataFrame, train_end: str = TRAIN_END) -> dict:
    train = labeled[labeled["week_end"] <= train_end]
    moments: dict = {}
    for c in FEATURES:
        mu = float(train[c].mean())
        sd = float(train[c].std())
        moments[c] = {"mean": mu, "std": sd if sd > 0 else 1.0}
    corr = train["esi"].corr(train["stress"])
    moments["flip_esi"] = corr < 0
    return moments


def apply_standardization(work: pd.DataFrame, moments: dict) -> pd.DataFrame:
    out = work.copy()
    for c in FEATURES:
        mu = moments[c]["mean"]
        sd = moments[c]["std"]
        out[c] = (out[c] - mu) / sd
    if moments.get("flip_esi"):
        out["esi"] *= -1
        out["interaction"] *= -1
    return out


def standardize_features(work: pd.DataFrame, train_end: str = TRAIN_END) -> tuple[pd.DataFrame, dict]:
    moments = _fit_moments(work, train_end)
    return apply_standardization(work, moments), moments


def fit_probit(df: pd.DataFrame):
    labeled = df.dropna(subset=FEATURES + ["stress"]).copy()
    all_work = df.dropna(subset=FEATURES).copy()
    moments = _fit_moments(labeled)
    work_z = apply_standardization(labeled, moments)
    train = work_z[work_z["week_end"] <= TRAIN_END]
    test = work_z[work_z["week_end"] > TRAIN_END]

    X_train = sm.add_constant(train[FEATURES].astype(float))
    y_train = train["stress"].astype(int)
    res = sm.Probit(y_train, X_train).fit(disp=0, maxiter=200)

    raw_probs = np.asarray(res.predict(X_train))
    calibrator = IsotonicRegression(out_of_bounds="clip")
    calibrator.fit(raw_probs, y_train)
    moments["calibrator"] = calibrator

    all_z = apply_standardization(all_work, moments)
    all_z["stress_probability"] = predict_proba(res, all_z, moments)
    return res, train, test, all_z, moments


def predict_proba(res, frame: pd.DataFrame, moments: dict | None = None) -> np.ndarray:
    X = sm.add_constant(frame[FEATURES].astype(float), has_constant="add")
    raw = np.asarray(res.predict(X))
    if moments and "calibrator" in moments:
        probs = moments["calibrator"].predict(raw)
        # Isotonic can collapse tail probs to exactly 0/1 — keep interpretable range
        return np.clip(probs, 0.01, 0.99)
    return np.clip(raw, 0.01, 0.99)
