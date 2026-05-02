import csv
import tempfile
import unittest
from pathlib import Path

from exchange_data_ops_lab.build_features import write_features_csv
from exchange_data_ops_lab.features.microstructure import build_features_from_rows
from exchange_data_ops_lab.research.edge_validation import validate_imbalance_edge
from exchange_data_ops_lab.simulate import generate_events
from exchange_data_ops_lab.storage.db import fetch_events, insert_events, init_db


class TestPipeline(unittest.TestCase):
    def test_sample_pipeline_core(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "sample.db"
            init_db(db)
            events = generate_events("BTCUSDT", 200, seed=123)
            inserted = insert_events(db, events)
            self.assertGreater(inserted, 200)

            rows = fetch_events(db, "BTCUSDT")
            features, issues = build_features_from_rows(rows)
            self.assertGreater(len(features), 100)
            self.assertTrue(any(issue[2] == "stale_feed" for issue in issues))

            features_path = Path(tmp) / "features.csv"
            write_features_csv(features_path, features)
            with features_path.open(newline="", encoding="utf-8") as f:
                loaded = list(csv.DictReader(f))
            report = validate_imbalance_edge(loaded, horizon=3, threshold=0.05)
            self.assertIn("mean_net_bps", report)
            self.assertIn("bootstrap_ci_low", report)


if __name__ == "__main__":
    unittest.main()
