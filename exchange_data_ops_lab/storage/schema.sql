CREATE TABLE IF NOT EXISTS market_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts_ms INTEGER NOT NULL,
    exchange TEXT NOT NULL,
    symbol TEXT NOT NULL,
    stream TEXT NOT NULL,
    side TEXT,
    price REAL,
    qty REAL,
    best_bid REAL,
    best_ask REAL,
    bid_depth REAL,
    ask_depth REAL,
    raw_json TEXT NOT NULL DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_market_events_symbol_ts
ON market_events(symbol, ts_ms);

CREATE INDEX IF NOT EXISTS idx_market_events_stream
ON market_events(stream);

CREATE TABLE IF NOT EXISTS data_quality_issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts_ms INTEGER NOT NULL,
    symbol TEXT NOT NULL,
    issue_type TEXT NOT NULL,
    details TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_quality_symbol_ts
ON data_quality_issues(symbol, ts_ms);
