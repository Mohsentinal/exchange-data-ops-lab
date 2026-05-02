PY ?= python
DB ?= data/sample_market.db
SYMBOL ?= BTCUSDT
EVENTS ?= 5000

.PHONY: setup sample features edge-report metrics test clean

setup:
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -e ".[dev]"

sample:
	$(PY) -m exchange_data_ops_lab.simulate --db $(DB) --events $(EVENTS) --symbol $(SYMBOL)

features:
	$(PY) -m exchange_data_ops_lab.build_features --db $(DB) --out reports/features.csv

edge-report:
	$(PY) -m exchange_data_ops_lab.edge_report --features reports/features.csv --out reports/edge_validation_summary.csv

metrics:
	$(PY) -m exchange_data_ops_lab.metrics_export --db $(DB) --out reports/metrics.prom

test:
	$(PY) -m pytest

clean:
	rm -rf data/*.db reports/*.csv reports/*.prom reports/*.json __pycache__ .pytest_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
