#!/usr/bin/env python3
"""Run ESI-EWS econometric pipeline."""

import sys

sys.path.insert(0, ".")

from backend.engine.pipeline import run_pipeline

if __name__ == "__main__":
    run_pipeline(verbose=True)
