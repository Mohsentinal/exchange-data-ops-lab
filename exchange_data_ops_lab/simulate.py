from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from exchange_data_ops_lab.config import DEFAULT_DB_PATH, DEFAULT_SYMBOL
from exchange_data_ops_lab.models import MarketEvent
from exchange_data_ops_lab.storage.db import insert_events, init_db


def generate_events(symbol: str, events: int, seed: int = 42) -> list[MarketEvent]:
    rng = random.Random(seed)
    ts = 1_700_000_000_000
    bid = 100.00
    ask = 100.02
    bid_depth = 100.0
    ask_depth = 95.0
    out: list[MarketEvent] = []

    for i in range(events):
        # create one deterministic stale gap so data-quality logic has a realistic case
        ts += 2_500 if i == max(50, events // 3) else 100
        mid_move = rng.choice([-0.01, 0.0, 0.01])
        spread = max(0.01, 0.02 + rng.choice([-0.01, 0.0, 0.01]))
        mid = (bid + ask) / 2.0 + mid_move
        bid = round(mid - spread / 2.0, 4)
        ask = round(mid + spread / 2.0, 4)
        bid_depth = max(1.0, bid_depth + rng.uniform(-8.0, 8.0))
        ask_depth = max(1.0, ask_depth + rng.uniform(-8.0, 8.0))

        out.append(
            MarketEvent(
                ts_ms=ts,
                exchange="simulated",
                symbol=symbol,
                stream="book",
                best_bid=bid,
                best_ask=ask,
                bid_depth=round(bid_depth, 4),
                ask_depth=round(ask_depth, 4),
                raw_json=json.dumps({"source": "simulator", "i": i, "type": "book"}),
            )
        )

        if i % 5 == 0:
            side = "BUY" if rng.random() > 0.5 else "SELL"
            trade_price = ask if side == "BUY" else bid
            qty = round(rng.uniform(0.01, 1.5), 6)
            out.append(
                MarketEvent(
                    ts_ms=ts + 1,
                    exchange="simulated",
                    symbol=symbol,
                    stream="trade",
                    side=side,
                    price=trade_price,
                    qty=qty,
                    raw_json=json.dumps({"source": "simulator", "i": i, "type": "trade"}),
                )
            )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate deterministic sample market data into SQLite.")
    parser.add_argument("--db", default=DEFAULT_DB_PATH)
    parser.add_argument("--events", type=int, default=5000)
    parser.add_argument("--symbol", default=DEFAULT_SYMBOL)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    init_db(args.db)
    generated = generate_events(args.symbol.upper(), args.events, args.seed)
    inserted = insert_events(args.db, generated)
    print("Sample generation complete")
    print(f"  db: {args.db}")
    print(f"  symbol: {args.symbol.upper()}")
    print(f"  rows_inserted: {inserted}")
    print(f"  requested_book_events: {args.events}")


if __name__ == "__main__":
    main()
