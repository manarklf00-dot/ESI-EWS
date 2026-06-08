#!/usr/bin/env python3
"""Refresh thesis data, rerun ESI-EWS, export static JSON."""

import subprocess
import sys

sys.path.insert(0, ".")

from backend.config import USE_THESIS_DATA
from backend.data.thesis_sync import ensure_thesis_csvs
from backend.engine.pipeline import run_pipeline


def main():
    if USE_THESIS_DATA:
        print("1/3 Validating Chapter 3 thesis CSVs…")
        ensure_thesis_csvs()
        from backend.data.validate_thesis import validate_panel_quarterly, validate_timeseries_weekly

        meta = validate_timeseries_weekly()
        panel = validate_panel_quarterly()
        print(f"   {meta['n_weeks']} weeks · latest {meta['latest_week']}")
        if panel:
            print(f"   panel: {panel['iop_rows']} IOp rows for crowding")
    else:
        print("1/3 Fetching Yahoo Finance proxies…")
        from backend.data.fetch_market import fetch_prices

        fetch_prices()

    print("2/3 Running ESI-EWS pipeline…")
    run_pipeline(verbose=True)
    print("3/3 Exporting static JSON…")
    subprocess.run([sys.executable, "export_static_data.py"], check=True)
    print("Done.")


if __name__ == "__main__":
    main()
