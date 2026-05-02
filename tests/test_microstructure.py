import unittest

from exchange_data_ops_lab.features.microstructure import compute_imbalance, compute_mid, compute_spread_bps


class TestMicrostructure(unittest.TestCase):
    def test_mid_spread_imbalance(self):
        self.assertAlmostEqual(compute_mid(100.0, 100.02), 100.01)
        self.assertAlmostEqual(compute_spread_bps(100.0, 100.02), 1.999800019998667)
        self.assertAlmostEqual(compute_imbalance(120.0, 80.0), 0.2)

    def test_zero_depth_imbalance(self):
        self.assertEqual(compute_imbalance(0.0, 0.0), 0.0)


if __name__ == "__main__":
    unittest.main()
