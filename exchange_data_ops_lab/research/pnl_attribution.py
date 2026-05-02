from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PnLAttribution:
    gross_return_bps: float
    fees_bps: float
    slippage_bps: float
    net_return_bps: float


def apply_costs(gross_return_bps: float, fee_bps: float, slippage_bps: float) -> PnLAttribution:
    net = gross_return_bps - fee_bps - slippage_bps
    return PnLAttribution(
        gross_return_bps=gross_return_bps,
        fees_bps=fee_bps,
        slippage_bps=slippage_bps,
        net_return_bps=net,
    )
