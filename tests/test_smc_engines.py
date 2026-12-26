import numpy as np
import pandas as pd

from smc_core import run_standard_smc_core


def sample_ohlcv(n=180):
    """Synthetic data for software smoke tests only; never used as DSE results."""
    rng = np.random.default_rng(20261226)
    close = 100 + np.cumsum(rng.normal(0.08, 1.2, n))
    open_ = np.r_[close[0], close[:-1]]
    spread = rng.uniform(0.2, 1.8, n)
    high = np.maximum(open_, close) + spread
    low = np.minimum(open_, close) - spread
    return pd.DataFrame({
        "Date": pd.bdate_range("2024-01-01", periods=n, tz="UTC"),
        "Open": open_, "High": high, "Low": low, "Close": close,
        "Volume": rng.integers(1000, 100000, n)
    })


def test_universal_core_returns_all_diagnostic_groups():
    data = sample_ohlcv()
    result = run_standard_smc_core(data)
    assert result["core_status"] == "EXECUTED"
    assert {"ohlcv", "structure", "fvg", "liquidity", "order_blocks", "premium_discount"} <= set(result)
    assert len(result["structure"]) == len(result["ohlcv"])


def test_universal_core_is_causal_for_confirmed_swings():
    data = sample_ohlcv(100)
    full = run_standard_smc_core(data)
    cutoff = 70
    partial = run_standard_smc_core(data.iloc[:cutoff])
    pd.testing.assert_frame_equal(
        full["structure"].iloc[:cutoff].reset_index(drop=True),
        partial["structure"].reset_index(drop=True),
        check_dtype=False,
    )


def test_universal_core_handles_empty_input():
    result = run_standard_smc_core(pd.DataFrame())
    assert result["core_status"] == "EXECUTED"
    assert result["ohlcv"].empty
    assert result["structure"].empty
    assert result["fvg"].empty
