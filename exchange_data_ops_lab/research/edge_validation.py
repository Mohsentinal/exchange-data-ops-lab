from __future__ import annotations

import csv
import math
from pathlib import Path
from statistics import mean, pstdev

from exchange_data_ops_lab.config import DEFAULT_FEE_BPS, DEFAULT_SLIPPAGE_BPS
from exchange_data_ops_lab.research.bootstrap import bootstrap_mean_ci
from exchange_data_ops_lab.research.pnl_attribution import apply_costs


def _normal_two_sided_pvalue(z: float) -> float:
    # two-sided normal approximation using erf; enough for a lightweight portfolio project
    return max(0.0, min(1.0, 2.0 * (1.0 - 0.5 * (1.0 + math.erf(abs(z) / math.sqrt(2.0))))))


def load_features(path: str | Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def validate_imbalance_edge(
    rows: list[dict[str, str]],
    *,
    horizon: int = 5,
    threshold: float = 0.10,
    fee_bps: float = DEFAULT_FEE_BPS,
    slippage_bps: float = DEFAULT_SLIPPAGE_BPS,
) -> dict[str, float | int | str]:
    trades: list[float] = []
    gross: list[float] = []
    wins = 0

    for i in range(0, max(0, len(rows) - horizon)):
        imbalance = float(rows[i]["imbalance"])
        mid_now = float(rows[i]["mid"])
        mid_future = float(rows[i + horizon]["mid"])
        if mid_now <= 0:
            continue
        direction = 1 if imbalance > threshold else -1 if imbalance < -threshold else 0
        if direction == 0:
            continue
        future_return_bps = (mid_future - mid_now) / mid_now * 10_000.0
        gross_return = direction * future_return_bps
        attribution = apply_costs(gross_return, fee_bps, slippage_bps)
        gross.append(gross_return)
        trades.append(attribution.net_return_bps)
        wins += int(attribution.net_return_bps > 0)

    n = len(trades)
    if n == 0:
        return {
            "n_signals": 0,
            "mean_net_bps": 0.0,
            "mean_gross_bps": 0.0,
            "win_rate": 0.0,
            "std_net_bps": 0.0,
            "t_stat": 0.0,
            "p_value_approx": 1.0,
            "bootstrap_ci_low": 0.0,
            "bootstrap_ci_high": 0.0,
            "total_net_bps": 0.0,
            "fee_bps_per_trade": fee_bps,
            "slippage_bps_per_trade": slippage_bps,
            "interpretation": "No imbalance signals passed the threshold.",
        }

    avg = mean(trades)
    std = pstdev(trades) if len(trades) > 1 else 0.0
    t_stat = avg / (std / math.sqrt(n)) if std > 0 else 0.0
    ci_low, ci_high = bootstrap_mean_ci(trades)
    p_val = _normal_two_sided_pvalue(t_stat)
    interpretation = "positive_after_costs" if avg > 0 and ci_low > 0 else "not_statistically_clear"

    return {
        "n_signals": n,
        "mean_net_bps": avg,
        "mean_gross_bps": mean(gross) if gross else 0.0,
        "win_rate": wins / n,
        "std_net_bps": std,
        "t_stat": t_stat,
        "p_value_approx": p_val,
        "bootstrap_ci_low": ci_low,
        "bootstrap_ci_high": ci_high,
        "total_net_bps": sum(trades),
        "fee_bps_per_trade": fee_bps,
        "slippage_bps_per_trade": slippage_bps,
        "interpretation": interpretation,
    }


def write_report(path: str | Path, report: dict[str, float | int | str]) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(report.keys()))
        writer.writeheader()
        writer.writerow(report)
