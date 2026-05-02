from __future__ import annotations

from pathlib import Path

from exchange_data_ops_lab.features.microstructure import compute_imbalance, compute_mid, compute_spread_bps
from exchange_data_ops_lab.storage.db import count_events, count_quality_issues, latest_book_event


def build_prometheus_metrics(db_path: str, symbol: str) -> str:
    latest = latest_book_event(db_path, symbol)
    total_events = count_events(db_path, symbol)
    quality_issues = count_quality_issues(db_path, symbol)

    lines = [
        "# HELP exchange_events_total Total stored market events.",
        "# TYPE exchange_events_total counter",
        f'exchange_events_total{{symbol="{symbol}"}} {total_events}',
        "# HELP exchange_quality_issues_total Total detected data-quality issues.",
        "# TYPE exchange_quality_issues_total counter",
        f'exchange_quality_issues_total{{symbol="{symbol}"}} {quality_issues}',
    ]

    if latest is not None:
        bid = float(latest["best_bid"])
        ask = float(latest["best_ask"])
        bid_depth = float(latest["bid_depth"] or 0.0)
        ask_depth = float(latest["ask_depth"] or 0.0)
        lines.extend(
            [
                "# HELP exchange_latest_mid Latest computed midprice.",
                "# TYPE exchange_latest_mid gauge",
                f'exchange_latest_mid{{symbol="{symbol}"}} {compute_mid(bid, ask):.8f}',
                "# HELP exchange_latest_spread_bps Latest spread in basis points.",
                "# TYPE exchange_latest_spread_bps gauge",
                f'exchange_latest_spread_bps{{symbol="{symbol}"}} {compute_spread_bps(bid, ask):.8f}',
                "# HELP exchange_latest_imbalance Latest top-level depth imbalance.",
                "# TYPE exchange_latest_imbalance gauge",
                f'exchange_latest_imbalance{{symbol="{symbol}"}} {compute_imbalance(bid_depth, ask_depth):.8f}',
            ]
        )
    return "\n".join(lines) + "\n"


def write_metrics(path: str | Path, text: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(text, encoding="utf-8")
