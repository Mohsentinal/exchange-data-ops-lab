import unittest

from exchange_data_ops_lab.collectors.binance_ws import parse_depth_message, parse_trade_message


class TestCollectors(unittest.TestCase):
    def test_parse_depth_message(self):
        payload = {
            "stream": "btcusdt@depth5@100ms",
            "data": {
                "E": 1700000000000,
                "bids": [["100.00", "2.0"], ["99.99", "3.0"]],
                "asks": [["100.02", "1.5"], ["100.03", "4.5"]],
            },
        }
        event = parse_depth_message(payload, "BTCUSDT")
        self.assertIsNotNone(event)
        assert event is not None
        self.assertEqual(event.stream, "book")
        self.assertEqual(event.best_bid, 100.0)
        self.assertEqual(event.best_ask, 100.02)
        self.assertEqual(event.bid_depth, 5.0)
        self.assertEqual(event.ask_depth, 6.0)

    def test_parse_trade_message(self):
        payload = {
            "stream": "btcusdt@trade",
            "data": {"T": 1700000000001, "p": "100.02", "q": "0.5", "m": False},
        }
        event = parse_trade_message(payload, "BTCUSDT")
        self.assertIsNotNone(event)
        assert event is not None
        self.assertEqual(event.stream, "trade")
        self.assertEqual(event.side, "BUY")
        self.assertEqual(event.price, 100.02)


if __name__ == "__main__":
    unittest.main()
