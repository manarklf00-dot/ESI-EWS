"""SQLite helpers for ESI-EWS."""

import os
import sqlite3
from contextlib import contextmanager

from backend.config import DATA_DIR, DB_PATH


def init_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path) as f:
        schema = f.read()
    with get_conn() as conn:
        conn.executescript(schema)
        conn.commit()


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def clear_tables():
    with get_conn() as conn:
        for table in ("esi_scores", "stress_events", "backtest_results", "esi_alerts"):
            conn.execute(f"DELETE FROM {table}")
        conn.commit()
