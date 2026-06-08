#!/usr/bin/env bash
# Refresh Chapter 3 thesis data → copy finals into esi/data/thesis/
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ESI="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-$ROOT/sfai/.venv/bin/python}"

echo "=== ESI-EWS thesis data refresh ==="
cd "$ROOT"

run() {
  echo "→ $1"
  "$PY" "$1"
}

# --- Weekly raw updates (scriptable sources) ---
run scripts/02_download_yfinance_stocks.py
run scripts/11_download_yfinance_auxiliary.py
run scripts/01_download_cboe_putcall.py
run scripts/13_download_dolt_eps_dispersion.py

# --- Weekly features ---
run scripts/16b_process_eps_dispersion_weekly.py
run scripts/16c_process_eps_revision_weekly.py
run scripts/28_process_daily_var_series.py
run scripts/29_process_weekly_var_series.py

# --- Institutional ΔIOp (quarterly SEC 13F; needs var_series first) ---
if [[ -f data/processed/quarterly/institutional_ownership.csv ]]; then
  run scripts/17b_process_delta_iop.py
  run scripts/29_process_weekly_var_series.py
else
  echo "⚠ institutional_ownership.csv missing — run scripts/14_sec_13f_bulk_hhi.py + 17 first"
fi

run scripts/22_build_timeseries_weekly.py

# --- Quarterly panel (IOp crowding; skip if 13F not present) ---
if [[ -f data/processed/quarterly/institutional_ownership.csv ]]; then
  run scripts/16_process_eps_dispersion.py
  run scripts/17_process_institutional_ownership.py
  run scripts/23_build_panel_quarterly.py
else
  echo "⚠ Skipping panel rebuild — no institutional ownership file"
fi

# --- Copy analysis-ready finals into ESI ---
mkdir -p "$ESI/data/thesis"
cp data/final/timeseries_weekly.csv "$ESI/data/thesis/timeseries_weekly.csv"
if [[ -f data/final/panel_quarterly.csv ]]; then
  cp data/final/panel_quarterly.csv "$ESI/data/thesis/panel_quarterly.csv"
fi

echo ""
echo "=== Running ESI-EWS pipeline on thesis data ==="
cd "$ESI"
"$PY" refresh_data.py

echo "Done. Thesis CSVs in esi/data/thesis/"
