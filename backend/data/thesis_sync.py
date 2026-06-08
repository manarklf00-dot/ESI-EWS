"""Sync thesis CSVs from masterr/data/final into esi/data/thesis."""

from __future__ import annotations

import os
import shutil

from backend.config import (
    MASTERR_FINAL,
    PANEL_QUARTERLY_PATH,
    THESIS_DIR,
    TIMESERIES_WEEKLY_PATH,
)


def ensure_thesis_csvs() -> None:
    """Copy analysis-ready finals if bundled copies are missing."""
    os.makedirs(THESIS_DIR, exist_ok=True)
    pairs = [
        (os.path.join(MASTERR_FINAL, "timeseries_weekly.csv"), TIMESERIES_WEEKLY_PATH),
        (os.path.join(MASTERR_FINAL, "panel_quarterly.csv"), PANEL_QUARTERLY_PATH),
    ]
    for src, dst in pairs:
        if os.path.isfile(dst):
            continue
        if os.path.isfile(src):
            shutil.copy2(src, dst)
