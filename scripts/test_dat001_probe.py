import unittest
from decimal import InvalidOperation

from dat001_probe import validate_trade, positive_decimal, failure
from urllib.error import HTTPError


class TestValidation(unittest.TestCase):
    def setUp(self):
        self.event = {"e": "aggTrade", "s": "BTCUSDT", "a": 123,
                      "E": 1700000000000, "T": 1700000000000,
                      "p": "42000.1", "q": "0.01", "m": True, "st": 1}

    def test_valid_trade(self):
        self.assertEqual(validate_trade(self.event), 123)

    def test_wrong_market_symbol_or_shape(self):
        for key, value in (("st", 2), ("s", "ETHUSDT"), ("a", True),
                           ("m", "true"), ("q", "0"), ("E", -1)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_trade({**self.event, key: value})

    def test_nonfinite_price(self):
        for value in ("NaN", "Infinity", "-1", "0"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                positive_decimal(value)
        with self.assertRaises(InvalidOperation):
            positive_decimal("bad")

    def test_http_restrictions(self):
        for status, expected in ((451, "REGION_RESTRICTED"), (429, "RATE_LIMITED"),
                                 (418, "RATE_LIMITED"), (403, "ACCESS_DENIED")):
            self.assertEqual(failure(HTTPError("https://example.invalid", status,
                                             "", {}, None))["status"], expected)


if __name__ == "__main__":
    unittest.main()
