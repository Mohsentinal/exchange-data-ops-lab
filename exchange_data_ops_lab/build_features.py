from __future__ import annotations

import argparse
import csv
from dataclasses import asdict
from pathlib import Path

from exchange_data_ops_lab.config import DEFAULT_DB_PATH, DEFAULT_FEATURES_PATH
from exchange_data_ops_lab.features.microstructure import build_features_from_rows
from exchange_data_ops_lab.storage.db import fetch_events, insert_quality_issues


def write_features_csv(path: str | Path, features) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(asdict(features[0]).keys()) if features else [
        "ts_ms", "symbol", "best_bid", "best_ask", "spread", "mid", "spread_bps",
        "bid_depth", "ask_depth", "imbalance", "trade_intensity_1s", "realized_vol_10",
        "stale_ms", "quality_flags",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for feature in features:
            writer.writerow(asdict(feature))


def main() -> None:
    parser = argparse.ArgumentParser(description="Build microstructure features from SQLite market events.")
    parser.add_argument("--db", default=DEFAULT_DB_PATH)
    parser.add_argument("--out", default=DEFAULT_FEATURES_PATH)
    parser.add_argument("--symbol", default=None)
    args = parser.parse_args()

    rows = fetch_events(args.db, args.symbol.upper() if args.symbol else None)
    features, issues = build_features_from_rows(rows)
    write_features_csv(args.out, features)
    inserted_issues = insert_quality_issues(args.db, issues)

    print("Feature build complete")
    print(f"  db: {args.db}")
    print(f"  rows_read: {len(rows)}")
    print(f"  features_written: {len(features)}")
    print(f"  quality_issues_inserted: {inserted_issues}")
    print(f"  out: {args.out}")


if __name__ == "__main__":
    main()
