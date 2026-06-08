"""ESI-EWS paths and constants."""

import os

ESI_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(ESI_ROOT)
DATA_DIR = os.path.join(ESI_ROOT, "data")
RAW_DIR = os.path.join(DATA_DIR, "raw")
THESIS_DIR = os.path.join(DATA_DIR, "thesis")
DB_PATH = os.path.join(DATA_DIR, "esi.db")
MARKET_CACHE = os.path.join(RAW_DIR, "market_prices.csv")

# Chapter 3 thesis data (DoltHub, SEC 13F, CBOE, ETF flows). Yahoo proxy disabled.
USE_THESIS_DATA = True
USE_FREE_DATA = not USE_THESIS_DATA
DATA_SOURCE = "thesis_panel"

TIMESERIES_WEEKLY_PATH = os.path.join(THESIS_DIR, "timeseries_weekly.csv")
PANEL_QUARTERLY_PATH = os.path.join(THESIS_DIR, "panel_quarterly.csv")
THESIS_META_PATH = os.path.join(THESIS_DIR, "meta.json")

# Fallback: copy from masterr/data/final if esi/data/thesis is empty
MASTERR_FINAL = os.path.join(PROJECT_ROOT, "data", "final")

HORIZON_WEEKS = 13  # ~3 months early warning horizon
STRESS_PERCENTILE = 90
TRAIN_END = "2022-12-31"

# Calibrated probability cutoffs (set on train sample in backtest)
ALERT_THRESHOLDS = {
    "watch": 0.35,
    "elevated": 0.50,
    "high": 0.65,
}
