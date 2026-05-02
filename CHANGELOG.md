# Changelog

## v0.1.1 - 2026-05-02

Packaging and developer-experience fix.

Changed:

- Added `pytest>=8.0` to the development extra so `pip install -e ".[dev]"` installs the test runner.
- Updated README, Makefile, and CI to use `python -m pytest` consistently.
- Kept `unittest` as an optional fallback because tests remain stdlib-compatible.

## v0.1.0 - 2026-05-02

Initial portfolio-ready release of `exchange-data-ops-lab`.

Added:

- Deterministic offline market-data simulator
- SQLite schema and storage helpers
- Optional Binance public WebSocket collector using `asyncio`
- Microstructure feature builder: spread, midprice, imbalance, trade intensity, realized volatility
- Data-quality checks for crossed books, stale feeds, missing prices, and abnormal spreads
- Statistical edge-validation report with bootstrap confidence intervals and PnL attribution
- Prometheus-style monitoring metrics export
- Starter Grafana dashboard JSON
- Unit tests using stdlib `unittest`
- GitHub Actions CI
- Dockerfile, docker-compose, Makefile, README, and JD gap map
