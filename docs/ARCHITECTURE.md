# Architecture

`exchange-data-ops-lab` is designed as a small but complete market-data infrastructure project.

## Flow

```text
public exchange stream / deterministic simulator
        ↓
market_events SQLite table
        ↓
microstructure feature builder
        ↓
features.csv + data_quality_issues table
        ↓
edge validation + monitoring metrics
```

## Design choices

- SQLite is used first because it is inspectable and easy to reproduce.
- The live collector is optional so tests and CI do not depend on internet access.
- The sample pipeline is deterministic so GitHub Actions can verify the full workflow.
- Prometheus/Grafana output is included to show production-monitoring awareness without requiring a full monitoring stack.
- The edge validation is intentionally simple and transparent; it focuses on statistical discipline, not performance claims.

## Future extensions

- PostgreSQL/TimescaleDB backend
- Docker Compose with Prometheus and Grafana services
- Exchange sequence-number gap detection for venues that expose sequence IDs
- Parquet feature store
- More robust walk-forward validation
- Async task supervision and reconnect policy for live collectors
