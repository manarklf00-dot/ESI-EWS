"""Probit: P(Systemic Stress) = f(ESI, Crowding, ESI × Crowding, persistence)."""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.isotonic import IsotonicRegression

from backend.config import TRAIN_END

FEATURES = ["esi", "crowding", "interaction", "esi_persist"]


def standardize_features(work: pd.DataFrame, train_end: str = TRAIN_END) -> tuple[pd.DataFrame, dict]:
    out = work.copy()
    train = out[out["week_end"] <= train_end]
    moments = {}
    for c in FEATURES:
        mu = float(train[c].mean())
        sd = float(train[c].std())
        moments[c] = {"mean": mu, "std": sd if sd > 0 else 1.0}
        out[c] = (out[c] - mu) / moments[c]["std"]

    corr = out.loc[out["week_end"] <= train_end, "esi"].corr(
        out.loc[out["week_end"] <= train_end, "stress"]
    )
    moments["flip_esi"] = corr < 0
    if moments["flip_esi"]:
        out["esi"] *= -1
        out["interaction"] *= -1
    return out, moments


def fit_probit(df: pd.DataFrame):
    work = df.dropna(subset=FEATURES + ["stress"]).copy()
    work_z, moments = standardize_features(work)
    train = work_z[work_z["week_end"] <= TRAIN_END]
    test = work_z[work_z["week_end"] > TRAIN_END]

    X_train = sm.add_constant(train[FEATURES].astype(float))
    y_train = train["stress"].astype(int)
    res = sm.Probit(y_train, X_train).fit(disp=0, maxiter=200)

    raw_probs = np.asarray(res.predict(X_train))
    calibrator = IsotonicRegression(out_of_bounds="clip")
    calibrator.fit(raw_probs, y_train)
    moments["calibrator"] = calibrator

    return res, train, test, work_z, moments


def predict_proba(res, frame: pd.DataFrame, moments: dict | None = None) -> np.ndarray:
    X = sm.add_constant(frame[FEATURES].astype(float), has_constant="add")
    raw = np.asarray(res.predict(X))
    if moments and "calibrator" in moments:
        return moments["calibrator"].predict(raw)
    return raw
