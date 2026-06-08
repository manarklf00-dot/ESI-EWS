"""ESI-EWS paths and constants."""

import os

ESI_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(ESI_ROOT)
DATA_DIR = os.path.join(ESI_ROOT, "data")
RAW_DIR = os.path.join(DATA_DIR, "raw")
DB_PATH = os.path.join(DATA_DIR, "esi.db")
MARKET_CACHE = os.path.join(RAW_DIR, "market_prices.csv")

# Real data only — Yahoo Finance. Thesis CSV path is disabled.
USE_FREE_DATA = True
DATA_SOURCE = "yahoo_finance"

HORIZON_WEEKS = 13  # ~3 months early warning horizon
STRESS_PERCENTILE = 90
TRAIN_END = "2022-12-31"

# Calibrated probability cutoffs (set on train sample in backtest)
ALERT_THRESHOLDS = {
    "watch": 0.35,
    "elevated": 0.50,
    "high": 0.65,
}
