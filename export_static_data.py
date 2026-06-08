#!/usr/bin/env python3
"""Export ESI SQLite to JSON for Cloudflare Pages."""

import json
import os
import sqlite3
import sys
from datetime import datetime, timezone

sys.path.insert(0, ".")
from backend.config import DATA_SOURCE, DB_PATH, THESIS_META_PATH

OUT_DIR = os.path.join("frontend", "public", "data")
META_CACHE = THESIS_META_PATH
DIAG_PATH = os.path.join(os.path.dirname(DB_PATH), "diagnostics.json")


def export():
    os.makedirs(OUT_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    def dump(name, sql):
        rows = [dict(r) for r in conn.execute(sql).fetchall()]
        with open(os.path.join(OUT_DIR, f"{name}.json"), "w") as f:
            json.dump(rows, f, indent=2)
        print(f"  {name}.json ({len(rows)} rows)")

    print("Exporting ESI static data...")
    dump("current", "SELECT * FROM esi_scores ORDER BY date DESC LIMIT 1")
    dump("history", "SELECT date, esi, crowding, stress_probability, alert_level, vxn, vix FROM esi_scores ORDER BY date ASC")
    dump("components", "SELECT date, esi, analyst_sync, institutional_sync, retail_sync, crowding, interaction FROM esi_scores ORDER BY date ASC")
    dump("alerts", "SELECT * FROM esi_alerts ORDER BY date DESC LIMIT 50")
    dump("backtest", "SELECT * FROM backtest_results ORDER BY model ASC")

    latest = conn.execute("SELECT MAX(date) FROM esi_scores").fetchone()[0]
    conn.close()

    meta = {
        "data_source": DATA_SOURCE,
        "forecast_date": latest,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "mock_data": False,
    }
    if os.path.isfile(META_CACHE):
        with open(META_CACHE) as f:
            meta["market"] = json.load(f)
    if os.path.isfile(DIAG_PATH):
        with open(DIAG_PATH) as f:
            diag = json.load(f)
            meta["diagnostics"] = diag
            if "data_quality" in diag:
                meta["data_quality"] = diag["data_quality"]

    with open(os.path.join(OUT_DIR, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print("  meta.json")
    print("Done.")


if __name__ == "__main__":
    export()
