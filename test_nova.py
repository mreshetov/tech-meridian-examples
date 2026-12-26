"""Offline tests using the December 25 snapshot."""

import unittest
from datetime import UTC, datetime
from decimal import Decimal

from nova import LITE, MICRO, total

NOW = datetime(2026, 12, 25, 23, 32, tzinfo=UTC)
LITE_RATE = dict(model_id=LITE, input_usd_per_million="0.06", output_usd_per_million="0.24",
                 currency="USD", tier="standard", basis="standard-uncached-text-first-party",
                 stale=False, verified_at="2026-12-25T21:31:36+00:00", next_rate_on=None,
                 supported_input_tokens=300000, context_tokens=300000, max_output_tokens=10000,
                 input_token_limit=None)


class NovaTests(unittest.TestCase):
    def test_costs(self):
        micro = dict(LITE_RATE, model_id=MICRO, input_usd_per_million="0.035",
                     output_usd_per_million="0.14", supported_input_tokens=128000, context_tokens=128000)
        rows = [micro, LITE_RATE]
        self.assertEqual(total(rows, LITE, NOW), Decimal("39.60"))
        self.assertEqual(total(rows, MICRO, NOW), Decimal("23.10"))

    def test_missing_and_duplicate(self):
        for rows in ([], [LITE_RATE, LITE_RATE]):
            with self.assertRaises(ValueError):
                total(rows, LITE, NOW)

    def test_unusable_rate(self):
        for field, value in dict(stale=True, verified_at="2026-12-23T23:31:00Z",
                                 next_rate_on="2026-12-25", currency="EUR", tier="peak",
                                 supported_input_tokens=11999, max_output_tokens=2499,
                                 context_tokens=14499, input_token_limit=11999,
                                 input_usd_per_million="NaN", output_usd_per_million="-1").items():
            with self.subTest(field=field), self.assertRaises(ValueError):
                total([{**LITE_RATE, field: value}], LITE, NOW)
