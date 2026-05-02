from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from exchange_data_ops_lab.collectors.binance_ws import stream_binance_events
from exchange_data_ops_lab.config import DEFAULT_DB_PATH, DEFAULT_SYMBOL
from exchange_data_ops_lab.storage.db import insert_events, init_db


async def collect(symbol: str, minutes: float, db_path: str, batch_size: int = 200) -> int:
    init_db(db_path)
    count = 0
    batch = []
    async for event in stream_binance_events(symbol, minutes):
        batch.append(event)
        if len(batch) >= batch_size:
            count += insert_events(db_path, batch)
            batch.clear()
    if batch:
        count += insert_events(db_path, batch)
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect public Binance market data into SQLite.")
    parser.add_argument("--symbol", default=DEFAULT_SYMBOL)
    parser.add_argument("--minutes", type=float, default=1.0)
    parser.add_argument("--db", default=DEFAULT_DB_PATH)
    args = parser.parse_args()

    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    rows = asyncio.run(collect(args.symbol.upper(), args.minutes, args.db))
    print("Live collection complete")
    print(f"  db: {args.db}")
    print(f"  symbol: {args.symbol.upper()}")
    print(f"  rows_inserted: {rows}")


if __name__ == "__main__":
    main()
