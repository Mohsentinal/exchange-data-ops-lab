from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class MarketEvent:
    ts_ms: int
    exchange: str
    symbol: str
    stream: str
    side: Optional[str] = None
    price: Optional[float] = None
    qty: Optional[float] = None
    best_bid: Optional[float] = None
    best_ask: Optional[float] = None
    bid_depth: Optional[float] = None
    ask_depth: Optional[float] = None
    raw_json: str = "{}"


@dataclass(frozen=True)
class MicrostructureFeature:
    ts_ms: int
    symbol: str
    best_bid: float
    best_ask: float
    spread: float
    mid: float
    spread_bps: float
    bid_depth: float
    ask_depth: float
    imbalance: float
    trade_intensity_1s: int
    realized_vol_10: float
    stale_ms: int
    quality_flags: str
