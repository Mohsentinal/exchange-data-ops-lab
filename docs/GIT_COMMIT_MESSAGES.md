# Suggested commit messages

Use a clean sequence if you want to commit in professional chunks.

```bash
git add .
git commit -m "Add exchange market data ops lab baseline"
```

If splitting into multiple commits:

```bash
git add exchange_data_ops_lab/storage exchange_data_ops_lab/models.py exchange_data_ops_lab/config.py
git commit -m "Add SQL storage layer for market data events"

git add exchange_data_ops_lab/simulate.py exchange_data_ops_lab/collectors exchange_data_ops_lab/collect_live.py
git commit -m "Add deterministic simulator and async exchange collector"

git add exchange_data_ops_lab/features exchange_data_ops_lab/build_features.py
git commit -m "Add microstructure feature and data quality pipeline"

git add exchange_data_ops_lab/research exchange_data_ops_lab/edge_report.py
git commit -m "Add statistical edge validation report"

git add exchange_data_ops_lab/monitoring exchange_data_ops_lab/metrics_export.py monitoring
git commit -m "Add monitoring metrics and Grafana dashboard"

git add tests .github README.md CHANGELOG.md pyproject.toml Makefile Dockerfile docker-compose.yml docs .gitignore LICENSE
git commit -m "Add tests CI docs and release hygiene"
```

Suggested release tag:

```bash
git tag -a v0.1.0 -m "v0.1.0: initial exchange data ops lab"
git push origin v0.1.0
```
