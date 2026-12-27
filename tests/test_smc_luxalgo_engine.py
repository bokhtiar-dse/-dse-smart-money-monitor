"""Unit tests for the independent causal SMC engine."""
import unittest
import pandas as pd
from smc_luxalgo_engine import EngineConfig, prepare_ohlcv, run_luxalgo_smc_engine, _structure_stream


def candles(rows):
    dates = pd.date_range("2024-01-01", periods=len(rows), freq="D", tz="UTC")
    return pd.DataFrame([
        {"Date": dates[i], "Open": r[0], "High": r[1], "Low": r[2], "Close": r[3], "Volume": 1000}
        for i, r in enumerate(rows)
    ])


class TestLuxAlgoInspiredEngine(unittest.TestCase):
    def test_invalid_ohlc_is_counted_not_repaired(self):
        data = candles([(10, 11, 9, 10), (10, 9, 8, 10), (11, 12, 10, 11)])
        clean, audit = prepare_ohlcv(data)
        self.assertEqual(audit["input_rows"], 3)
        self.assertEqual(audit["invalid_rows"], 1)
        self.assertEqual(len(clean), 2)

    def test_pivot_is_published_only_after_confirmation(self):
        data = candles([
            (10, 11, 9, 10), (10, 12, 9, 11), (11, 15, 10, 12),
            (12, 13, 10, 11), (11, 12, 9, 10), (10, 11, 8, 9),
        ])
        s = _structure_stream(data, 2, "test")
        # Pivot at row 2 requires two right-side bars; not visible before row 4.
        self.assertNotEqual(s.loc[2, "Pivot Type"], "High")
        self.assertEqual(s.loc[4, "Pivot Type"], "High")
        self.assertEqual(s.loc[4, "Pivot Date"], data.loc[2, "Date"])

    def test_internal_and_swing_streams_are_separate(self):
        data = candles([(10+i*0.1, 11+i*0.1, 9+i*0.1, 10.5+i*0.1) for i in range(130)])
        result = run_luxalgo_smc_engine(data, EngineConfig(internal_length=2, swing_length=10))
        self.assertEqual(result["internal_structure"]["Stream"].iloc[0], "Internal")
        self.assertEqual(result["swing_structure"]["Stream"].iloc[0], "Swing")
        self.assertNotEqual(len(result["internal_structure"]), 0)
        self.assertNotEqual(len(result["swing_structure"]), 0)

    def test_empty_data_returns_explicit_status(self):
        result = run_luxalgo_smc_engine(pd.DataFrame())
        self.assertEqual(result["status"], "INSUFFICIENT_VALID_DATA")
        self.assertEqual(result["data_audit"]["valid_rows"], 0)


if __name__ == "__main__":
    unittest.main()
