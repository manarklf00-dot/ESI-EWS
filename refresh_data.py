#!/usr/bin/env python3
"""Refresh free market data, rerun ESI-EWS, export static JSON."""

import subprocess
import sys

sys.path.insert(0, ".")

from backend.data.fetch_market import fetch_prices
from backend.engine.pipeline import run_pipeline


def main():
    print("1/3 Fetching free market data (Yahoo Finance)…")
    fetch_prices()
    print("2/3 Running ESI-EWS pipeline…")
    run_pipeline(verbose=True)
    print("3/3 Exporting static JSON…")
    subprocess.run([sys.executable, "export_static_data.py"], check=True)
    print("Done. Rebuild frontend: cd frontend && NEXT_PUBLIC_STATIC_DEPLOY=true npm run build")


if __name__ == "__main__":
    main()
