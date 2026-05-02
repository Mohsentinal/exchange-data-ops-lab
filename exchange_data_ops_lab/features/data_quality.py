from __future__ import annotations

from exchange_data_ops_lab.config import DEFAULT_ABNORMAL_SPREAD_BPS, DEFAULT_STALE_THRESHOLD_MS


def quality_flags(
    *,
    symbol: str,
    ts_ms: int,
    best_bid: float | None,
    best_ask: float | None,
    mid: float | None,
    spread_bps: float | None,
    stale_ms: int,
    stale_threshold_ms: int = DEFAULT_STALE_THRESHOLD_MS,
    abnormal_spread_bps: float = DEFAULT_ABNORMAL_SPREAD_BPS,
) -> list[tuple[int, str, str, str]]:
    flags: list[tuple[int, str, str, str]] = []
    if best_bid is None or best_ask is None:
        flags.append((ts_ms, symbol, "missing_book", "best_bid or best_ask is missing"))
        return flags
    if best_bid >= best_ask:
        flags.append((ts_ms, symbol, "crossed_book", f"bid={best_bid} ask={best_ask}"))
    if stale_ms > stale_threshold_ms:
        flags.append((ts_ms, symbol, "stale_feed", f"gap_ms={stale_ms}"))
    if mid and spread_bps and spread_bps > abnormal_spread_bps:
        flags.append((ts_ms, symbol, "abnormal_spread", f"spread_bps={spread_bps:.4f}"))
    return flags


def flags_to_string(flags: list[tuple[int, str, str, str]]) -> str:
    return ";".join(flag[2] for flag in flags)
