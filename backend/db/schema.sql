-- ESI-EWS database schema

CREATE TABLE IF NOT EXISTS esi_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL UNIQUE,
    esi REAL NOT NULL,
    analyst_sync REAL NOT NULL,
    institutional_sync REAL NOT NULL,
    retail_sync REAL NOT NULL,
    crowding REAL NOT NULL,
    interaction REAL NOT NULL,
    stress_probability REAL,
    alert_level TEXT,
    vxn REAL,
    vix REAL
);

CREATE TABLE IF NOT EXISTS stress_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL UNIQUE,
    stress INTEGER NOT NULL,
    vxn REAL,
    vxn_threshold REAL
);

CREATE TABLE IF NOT EXISTS backtest_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model TEXT NOT NULL UNIQUE,
    auc REAL,
    precision_score REAL,
    recall REAL,
    lead_weeks_mean REAL,
    n_obs INTEGER,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS esi_alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    alert_level TEXT NOT NULL,
    probability REAL NOT NULL,
    esi REAL,
    crowding REAL,
    interaction REAL,
    note TEXT
);
