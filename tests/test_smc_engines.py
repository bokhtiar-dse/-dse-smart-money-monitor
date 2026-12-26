import numpy as np
import pandas as pd

from smc_core import run_standard_smc_core
from traditional_smc_engine import run_traditional_engine
from custom_smc_engine import run_custom_engine


def sample_ohlcv(n=180):
    """Synthetic data for software smoke tests only; never used as DSE results."""
    rng=np.random.default_rng(20261226)
    close=100+np.cumsum(rng.normal(0.08,1.2,n))
    open_=np.r_[close[0],close[:-1]]
    spread=rng.uniform(0.2,1.8,n)
    high=np.maximum(open_,close)+spread
    low=np.minimum(open_,close)-spread
    return pd.DataFrame({
        "Date":pd.bdate_range("2024-01-01",periods=n,tz="UTC"),
        "Open":open_,"High":high,"Low":low,"Close":close,
        "Volume":rng.integers(1000,100000,n)
    })


def test_standard_core_returns_all_diagnostic_groups():
    data=sample_ohlcv()
    result=run_standard_smc_core(data)
    assert result["core_status"]=="EXECUTED"
    assert {"structure","fvg","liquidity","order_blocks","premium_discount"} <= set(result)
    assert len(result["structure"])==len(data)


def test_traditional_engine_runs_on_same_ohlcv_contract():
    result=run_traditional_engine(sample_ohlcv())
    assert result["engine"]["id"]=="TRADITIONAL_SMC"
    assert "trades" in result and "standard_core" in result
    assert result["summary"]["trade_count"]>=0


def test_custom_engine_layers_rules_over_standard_core():
    result=run_custom_engine(sample_ohlcv(),symbol="SYNTHETIC_TEST_ONLY")
    assert result["engine"]["id"]=="OUR_CUSTOM_SMC"
    assert result["standard_core"]["core_status"]=="EXECUTED"
    assert "zones" in result and "liquidity" in result
    assert result["engine"]["trade_metrics_status"].startswith("REVIEW_REQUIRED")
    assert result["engine"]["qualification_gate"]["time_at_base_required"] == 2
    assert result["engine"]["qualification_gate"]["optional_points_can_replace_core"] is False
    assert result["trades"].empty
    assert "traditional_fallback_candidates" in result
