import numpy as np
import pandas as pd

from smc_core import run_standard_smc_core
from traditional_smc_engine import run_traditional_engine
from custom_smc_engine import run_custom_engine
from custom_smc_engine_v2 import (\n    run_custom_smc_engine_v2, score_zone_core, calculate_position_size\n)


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



def test_custom_v2_core_score_rules_are_exact():
    fresh = score_zone_core(
        side="Demand", base_candles=2, exciting_candles=2,
        qualifying_gap=False, completed_tests=0
    )
    assert fresh["Freshness Score"] == 3
    assert fresh["Strength Score"] == 2
    assert fresh["Time at Base Score"] == 2
    assert fresh["Core Score"] == 7
    assert fresh["Trade Qualified"] is True

    once_tested = score_zone_core(
        side="Demand", base_candles=2, exciting_candles=2,
        qualifying_gap=False, completed_tests=1
    )
    assert once_tested["Freshness Score"] == 1.5
    assert once_tested["Trade Qualified"] is False

    twice_tested = score_zone_core(
        side="Supply", base_candles=2, exciting_candles=2,
        qualifying_gap=False, completed_tests=2
    )
    assert twice_tested["Freshness Score"] == 0
    assert twice_tested["Trade Qualified"] is False


def test_custom_v2_strength_and_time_at_base_tables():
    assert score_zone_core(side="Demand", base_candles=1, exciting_candles=1,
                           qualifying_gap=True, completed_tests=0)["Strength Score"] == 2
    assert score_zone_core(side="Demand", base_candles=3, exciting_candles=2,
                           qualifying_gap=False, completed_tests=0)["Strength Score"] == 2
    assert score_zone_core(side="Demand", base_candles=4, exciting_candles=1,
                           qualifying_gap=False, completed_tests=0)["Strength Score"] == 1
    assert score_zone_core(side="Demand", base_candles=5, exciting_candles=2,
                           qualifying_gap=False, completed_tests=0)["Time at Base Score"] == 1
    assert score_zone_core(side="Demand", base_candles=6, exciting_candles=2,
                           qualifying_gap=False, completed_tests=0)["Time at Base Score"] == 0


def test_optional_points_cannot_replace_core_qualification():
    result = score_zone_core(
        side="Demand", base_candles=4, exciting_candles=2,
        qualifying_gap=False, completed_tests=0
    )
    # A hypothetical full optional score is intentionally not an input to the Core gate.
    assert result["Core Score"] == 6
    assert result["Trade Qualified"] is False


def test_custom_v2_position_sizing_uses_one_percent_risk_formula():
    sizing = calculate_position_size(100000, 100, 80)
    assert sizing["Risk Budget"] == 1000
    assert sizing["Risk Per Share"] == 20
    assert sizing["Recommended Quantity"] == 50
    assert sizing["Actual Stop-Loss Risk"] == 1000


def test_custom_v2_runs_with_core_and_zone_score_fields():
    result = run_custom_smc_engine_v2(sample_ohlcv(), symbol="SYNTHETIC_TEST_ONLY")
    assert result["engine"]["id"] == "CUSTOM_SMC_V2"
    assert result["standard_core"]["core_status"] == "EXECUTED"
    assert "zones" in result
    assert "qualified_zones" in result
    assert result["engine"]["core_gate"]["optional_can_replace_core"] is False
    assert result["engine"]["risk_management"]["default_risk_pct"] == 1.0
    assert result["trades"].empty
