# JD Gap Map

This project was built to target recurring requirements in junior quant developer and systematic trading roles.

| JD requirement | Repo proof |
|---|---|
| Strong Python fundamentals | Package structure, CLI modules, tests, CI |
| `asyncio` experience | `collectors/binance_ws.py`, `collect_live.py` |
| Exchange and market-data APIs | Optional Binance public WebSocket collector |
| Market microstructure | Spread, midprice, depth, imbalance, trade intensity, realized volatility |
| Order-book dynamics | L2 book snapshots and depth imbalance features |
| Databases / time-series data | SQLite schema and query helpers under `storage/` |
| Monitoring | Prometheus metrics export and Grafana dashboard JSON |
| Debugging latency/data gaps | stale-feed and data-quality issue detection |
| Probability/statistics | bootstrap CI, t-stat, win rate, edge uncertainty |
| Risk/PnL attribution | fee/slippage-adjusted net return report |
| Practical delivery | Makefile, Dockerfile, CI, README, changelog |

## Candidate story

Together with `lob-replay-engine`, this project helps show both sides of quant-dev readiness:

- C++ systems/order-book replay proof
- Python exchange-data infrastructure and statistical validation proof
