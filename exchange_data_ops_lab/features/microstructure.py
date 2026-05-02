from __future__ import annotations

import math
from collections import deque
from statistics import pstdev
from typing import Iterable

from exchange_data_ops_lab.features.data_quality import flags_to_string, quality_flags
from exchange_data_ops_lab.models import MicrostructureFeature


def compute_mid(best_bid: float, best_ask: float) -> float:
    return (best_bid + best_ask) / 2.0


def compute_spread_bps(best_bid: float, best_ask: float) -> float:
    mid = compute_mid(best_bid, best_ask)
    if mid <= 0:
        return 0.0
    return (best_ask - best_bid) / mid * 10_000.0


def compute_imbalance(bid_depth: float, ask_depth: float) -> float:
    denom = bid_depth + ask_depth
    if denom <= 0:
        return 0.0
    return (bid_depth - ask_depth) / denom


def build_features_from_rows(rows: Iterable) -> tuple[list[MicrostructureFeature], list[tuple[int, str, str, str]]]:
    features: list[MicrostructureFeature] = []
    issues: list[tuple[int, str, str, str]] = []

    last_bid: float | None = None
    last_ask: float | None = None
    last_bid_depth: float = 0.0
    last_ask_depth: float = 0.0
    last_ts: int | None = None
    mids: deque[float] = deque(maxlen=10)
    trade_times: deque[int] = deque()

    for row in rows:
        ts_ms = int(row["ts_ms"])
        symbol = str(row["symbol"])
        stream = str(row["stream"])

        if stream == "book":
            if row["best_bid"] is not None:
                last_bid = float(row["best_bid"])
            if row["best_ask"] is not None:
                last_ask = float(row["best_ask"])
            if row["bid_depth"] is not None:
                last_bid_depth = float(row["bid_depth"])
            if row["ask_depth"] is not None:
                last_ask_depth = float(row["ask_depth"])
        elif stream == "trade":
            trade_times.append(ts_ms)

        if last_bid is None or last_ask is None:
            continue

        while trade_times and ts_ms - trade_times[0] > 1_000:
            trade_times.popleft()

        spread = last_ask - last_bid
        mid = compute_mid(last_bid, last_ask)
        spread_bps = compute_spread_bps(last_bid, last_ask)
        imbalance = compute_imbalance(last_bid_depth, last_ask_depth)
        stale_ms = 0 if last_ts is None else ts_ms - last_ts

        mids.append(mid)
        if len(mids) >= 2:
            returns = [math.log(mids[i] / mids[i - 1]) for i in range(1, len(mids)) if mids[i - 1] > 0]
            realized_vol_10 = pstdev(returns) * 10_000 if len(returns) > 1 else 0.0
        else:
            realized_vol_10 = 0.0

        row_issues = quality_flags(
            symbol=symbol,
            ts_ms=ts_ms,
            best_bid=last_bid,
            best_ask=last_ask,
            mid=mid,
            spread_bps=spread_bps,
            stale_ms=stale_ms,
        )
        issues.extend(row_issues)

        features.append(
            MicrostructureFeature(
                ts_ms=ts_ms,
                symbol=symbol,
                best_bid=last_bid,
                best_ask=last_ask,
                spread=spread,
                mid=mid,
                spread_bps=spread_bps,
                bid_depth=last_bid_depth,
                ask_depth=last_ask_depth,
                imbalance=imbalance,
                trade_intensity_1s=len(trade_times),
                realized_vol_10=realized_vol_10,
                stale_ms=stale_ms,
                quality_flags=flags_to_string(row_issues),
            )
        )
        last_ts = ts_ms

    return features, issues
