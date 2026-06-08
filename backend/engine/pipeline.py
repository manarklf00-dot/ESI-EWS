"""Run ESI-EWS pipeline: sync index → stress prediction → early warning alerts."""

import json
import os

import pandas as pd

from backend.config import DATA_DIR
from backend.db.database import clear_tables, get_conn, init_db
from backend.engine.backtest import run_backtest
from backend.engine.stress import label_stress_events
from backend.config import USE_THESIS_DATA
from backend.engine.synchronization import build_synchronization_frame


def _insert_scores(conn, df):
    records = df[
        [
            "date",
            "esi",
            "analyst_sync",
            "institutional_sync",
            "retail_sync",
            "crowding",
            "interaction",
            "stress_probability",
            "alert_level",
            "vxn",
            "vix",
        ]
    ].to_dict("records")
    conn.executemany(
        """
        INSERT OR REPLACE INTO esi_scores
        (date, esi, analyst_sync, institutional_sync, retail_sync, crowding, interaction,
         stress_probability, alert_level, vxn, vix)
        VALUES (:date, :esi, :analyst_sync, :institutional_sync, :retail_sync, :crowding,
                :interaction, :stress_probability, :alert_level, :vxn, :vix)
        """,
        records,
    )


def _insert_stress(conn, df):
    records = df.dropna(subset=["stress"])[["date", "stress", "vxn", "vxn_threshold"]].to_dict("records")
    conn.executemany(
        "INSERT OR REPLACE INTO stress_events (date, stress, vxn, vxn_threshold) VALUES (:date, :stress, :vxn, :vxn_threshold)",
        records,
    )


def _insert_backtest(conn, bt):
    conn.executemany(
        """
        INSERT OR REPLACE INTO backtest_results
        (model, auc, precision_score, recall, lead_weeks_mean, n_obs, updated_at)
        VALUES (:model, :auc, :precision_score, :recall, :lead_weeks_mean, :n_obs, :updated_at)
        """,
        bt.to_dict("records"),
    )


def _insert_alerts(conn, df):
    # Actionable alerts: elevated+ in last 2 years only
    cutoff = df["week_end"].max() - pd.Timedelta(weeks=104)
    recent = df[df["week_end"] >= cutoff]
    alerts = recent[recent["alert_level"].isin(["elevated", "high"])]
    records = [
        {
            "date": r["date"],
            "alert_level": r["alert_level"],
            "probability": r["stress_probability"],
            "esi": r["esi"],
            "crowding": r["crowding"],
            "interaction": r["interaction"],
            "note": "Elevated synchronization × institutional crowding",
        }
        for _, r in alerts.iterrows()
    ]
    conn.executemany(
        """
        INSERT INTO esi_alerts (date, alert_level, probability, esi, crowding, interaction, note)
        VALUES (:date, :alert_level, :probability, :esi, :crowding, :interaction, :note)
        """,
        records,
    )


def run_pipeline(verbose: bool = True) -> dict:
    init_db()
    clear_tables()

    sync = build_synchronization_frame()
    labeled = label_stress_events(sync)
    scored, backtest, diag = run_backtest(labeled)

    latest_date = scored["date"].max()
    if USE_THESIS_DATA:
        from backend.data.build_weekly_thesis import LAST_QUALITY
        from backend.data.data_quality import quality_summary

        if LAST_QUALITY is not None:
            diag["data_quality"] = quality_summary(LAST_QUALITY, latest_date)

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(os.path.join(DATA_DIR, "diagnostics.json"), "w") as f:
        json.dump(diag, f, indent=2)

    with get_conn() as conn:
        _insert_scores(conn, scored)
        _insert_stress(conn, labeled)
        _insert_backtest(conn, backtest)
        _insert_alerts(conn, scored)
        conn.commit()

    cutoff = scored["week_end"].max() - pd.Timedelta(weeks=104)
    actionable = scored[(scored["week_end"] >= cutoff) & scored["alert_level"].isin(["elevated", "high"])]

    summary = {
        "n_weeks": int(len(scored)),
        "n_alerts": int(len(actionable)),
        "latest_date": scored["date"].max(),
        "backtest": backtest.set_index("model")["auc"].to_dict(),
        "diagnostics": diag,
    }
    if verbose:
        print("ESI-EWS pipeline complete")
        print(f"  Weeks scored: {summary['n_weeks']}")
        print(f"  Prevention alerts: {summary['n_alerts']}")
        print(f"  AUC (test): {summary['backtest']}")
        print(f"  H3 interaction: {diag.get('interaction_lr')}")
    return summary
