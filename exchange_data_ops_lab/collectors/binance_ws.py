from __future__ import annotations

import asyncio
import json
import time
from typing import AsyncIterator

from exchange_data_ops_lab.models import MarketEvent

BINANCE_WS_BASE = "wss://stream.binance.com:9443/stream?streams="


def _now_ms() -> int:
    return int(time.time() * 1000)


def parse_depth_message(payload: dict, symbol: str) -> MarketEvent | None:
    data = payload.get("data", payload)
    bids = data.get("bids") or data.get("b") or []
    asks = data.get("asks") or data.get("a") or []
    if not bids or not asks:
        return None
    best_bid = float(bids[0][0])
    best_ask = float(asks[0][0])
    bid_depth = sum(float(level[1]) for level in bids[:5])
    ask_depth = sum(float(level[1]) for level in asks[:5])
    ts_ms = int(data.get("E") or _now_ms())
    return MarketEvent(
        ts_ms=ts_ms,
        exchange="binance",
        symbol=symbol.upper(),
        stream="book",
        best_bid=best_bid,
        best_ask=best_ask,
        bid_depth=bid_depth,
        ask_depth=ask_depth,
        raw_json=json.dumps(payload, separators=(",", ":")),
    )


def parse_trade_message(payload: dict, symbol: str) -> MarketEvent | None:
    data = payload.get("data", payload)
    if "p" not in data or "q" not in data:
        return None
    ts_ms = int(data.get("T") or data.get("E") or _now_ms())
    is_buyer_maker = bool(data.get("m", False))
    side = "SELL" if is_buyer_maker else "BUY"
    return MarketEvent(
        ts_ms=ts_ms,
        exchange="binance",
        symbol=symbol.upper(),
        stream="trade",
        side=side,
        price=float(data["p"]),
        qty=float(data["q"]),
        raw_json=json.dumps(payload, separators=(",", ":")),
    )


async def stream_binance_events(symbol: str, minutes: float = 1.0) -> AsyncIterator[MarketEvent]:
    """Yield public Binance book/trade events for a limited time.

    This function imports `websockets` lazily so the offline sample pipeline and
    tests do not require network-only dependencies.
    """
    try:
        import websockets  # type: ignore
    except ImportError as exc:  # pragma: no cover - live-only branch
        raise RuntimeError("Install live dependencies first: python -m pip install -e .[live]") from exc

    lower = symbol.lower()
    streams = f"{lower}@depth5@100ms/{lower}@trade"
    url = BINANCE_WS_BASE + streams
    end_at = time.monotonic() + minutes * 60.0

    async with websockets.connect(url, ping_interval=20, ping_timeout=20) as ws:  # pragma: no cover - network
        while time.monotonic() < end_at:
            timeout = max(0.1, end_at - time.monotonic())
            try:
                msg = await asyncio.wait_for(ws.recv(), timeout=timeout)
            except asyncio.TimeoutError:
                break
            payload = json.loads(msg)
            stream_name = payload.get("stream", "")
            if "depth" in stream_name:
                event = parse_depth_message(payload, symbol)
            elif "trade" in stream_name:
                event = parse_trade_message(payload, symbol)
            else:
                event = None
            if event:
                yield event
