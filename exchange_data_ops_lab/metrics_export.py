from __future__ import annotations

import argparse

from exchange_data_ops_lab.config import DEFAULT_DB_PATH, DEFAULT_METRICS_PATH, DEFAULT_SYMBOL
from exchange_data_ops_lab.monitoring.metrics_export import build_prometheus_metrics, write_metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Prometheus-style metrics from the market-data DB.")
    parser.add_argument("--db", default=DEFAULT_DB_PATH)
    parser.add_argument("--out", default=DEFAULT_METRICS_PATH)
    parser.add_argument("--symbol", default=DEFAULT_SYMBOL)
    args = parser.parse_args()

    metrics = build_prometheus_metrics(args.db, args.symbol.upper())
    write_metrics(args.out, metrics)
    print("Metrics export complete")
    print(f"  db: {args.db}")
    print(f"  out: {args.out}")
    print(metrics)


if __name__ == "__main__":
    main()
