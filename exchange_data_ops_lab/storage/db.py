from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Sequence

from exchange_data_ops_lab.models import MarketEvent

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def ensure_parent(path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def connect(db_path: str | Path) -> sqlite3.Connection:
    ensure_parent(db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str | Path) -> None:
    conn = connect(db_path)
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()


def insert_events(db_path: str | Path, events: Iterable[MarketEvent]) -> int:
    init_db(db_path)
    rows = [
        (
            e.ts_ms,
            e.exchange,
            e.symbol,
            e.stream,
            e.side,
            e.price,
            e.qty,
            e.best_bid,
            e.best_ask,
            e.bid_depth,
            e.ask_depth,
            e.raw_json,
        )
        for e in events
    ]
    if not rows:
        return 0
    conn = connect(db_path)
    try:
        conn.executemany(
            """
            INSERT INTO market_events (
                ts_ms, exchange, symbol, stream, side, price, qty,
                best_bid, best_ask, bid_depth, ask_depth, raw_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.commit()
    finally:
        conn.close()
    return len(rows)


def fetch_events(db_path: str | Path, symbol: str | None = None) -> list[sqlite3.Row]:
    init_db(db_path)
    conn = connect(db_path)
    try:
        if symbol:
            return list(
                conn.execute(
                    "SELECT * FROM market_events WHERE symbol = ? ORDER BY ts_ms, id",
                    (symbol,),
                )
            )
        return list(conn.execute("SELECT * FROM market_events ORDER BY ts_ms, id"))
    finally:
        conn.close()


def insert_quality_issues(db_path: str | Path, issues: Sequence[tuple[int, str, str, str]]) -> int:
    init_db(db_path)
    if not issues:
        return 0
    conn = connect(db_path)
    try:
        conn.executemany(
            """
            INSERT INTO data_quality_issues (ts_ms, symbol, issue_type, details)
            VALUES (?, ?, ?, ?)
            """,
            issues,
        )
        conn.commit()
    finally:
        conn.close()
    return len(issues)


def count_events(db_path: str | Path, symbol: str | None = None) -> int:
    init_db(db_path)
    conn = connect(db_path)
    try:
        if symbol:
            return int(conn.execute("SELECT COUNT(*) FROM market_events WHERE symbol = ?", (symbol,)).fetchone()[0])
        return int(conn.execute("SELECT COUNT(*) FROM market_events").fetchone()[0])
    finally:
        conn.close()


def latest_book_event(db_path: str | Path, symbol: str) -> sqlite3.Row | None:
    init_db(db_path)
    conn = connect(db_path)
    try:
        row = conn.execute(
            """
            SELECT * FROM market_events
            WHERE symbol = ? AND best_bid IS NOT NULL AND best_ask IS NOT NULL
            ORDER BY ts_ms DESC, id DESC
            LIMIT 1
            """,
            (symbol,),
        ).fetchone()
        return row
    finally:
        conn.close()


def count_quality_issues(db_path: str | Path, symbol: str | None = None) -> int:
    init_db(db_path)
    conn = connect(db_path)
    try:
        if symbol:
            return int(conn.execute("SELECT COUNT(*) FROM data_quality_issues WHERE symbol = ?", (symbol,)).fetchone()[0])
        return int(conn.execute("SELECT COUNT(*) FROM data_quality_issues").fetchone()[0])
    finally:
        conn.close()
