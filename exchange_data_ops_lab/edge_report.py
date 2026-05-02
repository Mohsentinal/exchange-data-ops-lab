from __future__ import annotations

import argparse

from exchange_data_ops_lab.config import DEFAULT_EDGE_REPORT_PATH, DEFAULT_FEATURES_PATH
from exchange_data_ops_lab.research.edge_validation import load_features, validate_imbalance_edge, write_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run simple statistical edge validation on microstructure features.")
    parser.add_argument("--features", default=DEFAULT_FEATURES_PATH)
    parser.add_argument("--out", default=DEFAULT_EDGE_REPORT_PATH)
    parser.add_argument("--horizon", type=int, default=5)
    parser.add_argument("--threshold", type=float, default=0.10)
    parser.add_argument("--fee-bps", type=float, default=1.0)
    parser.add_argument("--slippage-bps", type=float, default=0.5)
    args = parser.parse_args()

    rows = load_features(args.features)
    report = validate_imbalance_edge(
        rows,
        horizon=args.horizon,
        threshold=args.threshold,
        fee_bps=args.fee_bps,
        slippage_bps=args.slippage_bps,
    )
    write_report(args.out, report)

    print("Edge validation complete")
    print(f"  features: {args.features}")
    print(f"  out: {args.out}")
    print(f"  n_signals: {report['n_signals']}")
    print(f"  mean_net_bps: {float(report['mean_net_bps']):.6f}")
    print(f"  win_rate: {float(report['win_rate']):.4f}")
    print(f"  bootstrap_ci: [{float(report['bootstrap_ci_low']):.6f}, {float(report['bootstrap_ci_high']):.6f}]")
    print(f"  interpretation: {report['interpretation']}")


if __name__ == "__main__":
    main()
