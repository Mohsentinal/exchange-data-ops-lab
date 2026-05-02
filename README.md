# exchange-data-ops-lab

Python market-data engineering lab for junior quant developer roles.

This project demonstrates an end-to-end research-infrastructure workflow:

- `asyncio` exchange market-data ingestion architecture
- L2/order-book and trade event storage in SQL
- microstructure feature generation
- data-quality checks for stale feeds, crossed books, missing prices, and abnormal spreads
- monitoring-ready Prometheus metrics and a starter Grafana dashboard JSON
- statistical edge validation with bootstrap confidence intervals and PnL attribution
- tests, CI, Docker/Makefile, and reproducible sample-mode commands

It is intentionally **not** a trading bot and does not require exchange keys. The goal is to prove the job-description skills demanded by junior quant developer / systematic trading roles: exchange APIs, market-data infrastructure, SQL/time-series storage, monitoring, order-book features, and statistical validation.

## What this project proves

| Hiring signal | Proof in this repo |
|---|---|
| Python trading/data systems | package layout, CLI modules, tests, CI |
| `asyncio` / exchange APIs | optional Binance public WebSocket collector |
| SQL / time-series storage | SQLite schema and query helpers |
| Market microstructure | spread, midprice, depth, imbalance, trade intensity, realized volatility |
| Data-quality debugging | stale-feed, crossed-book, missing-price, abnormal-spread checks |
| Monitoring | Prometheus-style metrics export + Grafana dashboard JSON |
| Statistical edge validation | signal buckets, bootstrap CI, t-stat, win rate, PnL attribution |
| Public-proof discipline | README, CHANGELOG, tests, CI, Docker, Makefile |

## Repository layout

```text
exchange_data_ops_lab/       Python package
  collectors/                Live exchange WebSocket collector
  storage/                   SQLite schema and persistence helpers
  features/                  Microstructure and data-quality features
  research/                  Edge validation, bootstrap, PnL attribution
  monitoring/                Metrics export helpers
scripts/                     Small local runner wrappers
tests/                       Unit tests using stdlib unittest
docs/                        Architecture and JD skill mapping
monitoring/                  Grafana dashboard JSON
.github/workflows/ci.yml     CI for tests + sample pipeline
```

## Quick start: offline deterministic pipeline

This path does not require internet access.

```bash
python -m venv .venv
# Windows PowerShell:
# .\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

python -m exchange_data_ops_lab.simulate --db data/sample_market.db --events 5000 --symbol BTCUSDT
python -m exchange_data_ops_lab.build_features --db data/sample_market.db --out reports/features.csv
python -m exchange_data_ops_lab.edge_report --features reports/features.csv --out reports/edge_validation_summary.csv
python -m exchange_data_ops_lab.metrics_export --db data/sample_market.db --out reports/metrics.prom
python -m pytest
# Alternative without pytest:
# python -m unittest discover -s tests
```

Expected generated files:

```text
reports/features.csv
reports/edge_validation_summary.csv
reports/metrics.prom
data/sample_market.db
```

## Makefile shortcuts

```bash
make setup
make sample
make features
make edge-report
make metrics
make test
make clean
```

On Windows without `make`, use the direct `python -m ...` commands from the quick start.

## Optional live Binance public WebSocket collection

This requires internet access and the optional `websockets` package:

```bash
python -m pip install -e .[live]
python -m exchange_data_ops_lab.collect_live --symbol BTCUSDT --minutes 2 --db data/live_market.db
```

The collector uses public market-data streams only. No API key is required.

## SQL schema

The core table is `market_events`:

```sql
ts_ms INTEGER,
exchange TEXT,
symbol TEXT,
stream TEXT,
side TEXT,
price REAL,
qty REAL,
best_bid REAL,
best_ask REAL,
bid_depth REAL,
ask_depth REAL,
raw_json TEXT
```

The design is intentionally simple so the project is easy to inspect and reproduce. A production system would usually split raw events, normalized book updates, trades, features, and monitoring tables.

## Edge-validation method

The baseline edge report is deliberately simple:

1. Build a signal from order-book imbalance.
2. Compare signal direction with future midprice movement.
3. Estimate net return after fees/slippage assumptions.
4. Report win rate, mean return, t-statistic, bootstrap confidence interval, and PnL attribution.

This is not meant to claim a tradable edge. It is meant to show a realistic research workflow: form a hypothesis, compute a feature, avoid pure hindsight, include costs, and report uncertainty.

## Monitoring output

`metrics_export` writes Prometheus-style text metrics, for example:

```text
exchange_events_total{symbol="BTCUSDT"} 5000
exchange_latest_spread{symbol="BTCUSDT"} 0.02
exchange_latest_imbalance{symbol="BTCUSDT"} 0.14
exchange_quality_issues_total{symbol="BTCUSDT"} 3
```

A starter dashboard is included at:

```text
monitoring/grafana_dashboard.json
```

## Current scope and deliberate limits

This is a portfolio-grade market-data infrastructure lab, not a production trading system. It does not place orders, manage accounts, hold private exchange keys, or execute trades. It focuses on the skills most directly demanded by junior quant developer roles: data ingestion, SQL storage, market microstructure features, monitoring, and statistical validation.

## Suggested GitHub topics

```text
python asyncio market-data sql quantitative-finance microstructure trading-systems backtesting monitoring grafana
```
