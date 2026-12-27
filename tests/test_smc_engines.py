import numpy as np
import pandas as pd

from smc_core import (
    liquidity_pools,
    order_blocks,
    identify_supply_demand_zones,
    run_standard_smc_core,
)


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
    result = run_standard_smc_core(sample_ohlcv())
    assert result["core_status"] == "EXECUTED"
    assert {"ohlcv", "structure", "fvg", "liquidity", "order_blocks", "premium_discount"} <= set(result)
    assert len(result["structure"]) == len(result["ohlcv"])
    assert {"Break Direction", "Structure Break"} <= set(result["structure"].columns)


def test_confirmed_structure_does_not_repeat_a_consumed_break():
    data = pd.DataFrame({
        "Date": pd.bdate_range("2024-01-01", periods=7, tz="UTC"),
        "Open":   [9, 10, 11, 11, 15, 16, 13],
        "High":   [10, 11, 15, 12, 17, 17, 14],
        "Low":    [8, 9, 10, 9, 10, 11, 10],
        "Close":  [9, 10, 11, 11, 16, 16.5, 13],
        "Volume": [1000] * 7,
    })
    result = run_standard_smc_core(data, pivot_left=1, pivot_right=1)
    breaks = result["structure"]
    assert int(breaks["BOS"].sum()) == 1
    event = breaks.loc[breaks["BOS"]].iloc[0]
    assert event["Break Direction"] == "Bullish"
    assert event["Broken Level"] == 15.0


def test_order_block_side_uses_break_direction_not_break_candle_colour():
    data = pd.DataFrame({
        "Date": pd.bdate_range("2024-01-01", periods=5, tz="UTC"),
        "Open": [10, 10, 12, 11, 12],
        "High": [11, 13, 13, 14, 16],
        "Low": [9, 9, 10, 10, 11],
        "Close": [9.5, 12, 11, 13, 15],
        "Volume": [1000] * 5,
    })
    structure = pd.DataFrame({
        "BOS": [False, False, False, False, False],
        "CHoCH": [False, False, False, False, True],
        "Break Direction": [None, None, None, None, "Bearish"],
        "Broken Level": [np.nan, np.nan, np.nan, np.nan, 10.5],
    })
    result = order_blocks(data, structure=structure, lookback=4)
    assert len(result) == 1
    assert result.iloc[0]["Side"] == "Bearish OB"
    assert result.iloc[0]["Date"] == data["Date"].iloc[3]
    assert result.iloc[0]["Break Type"] == "CHoCH"


def test_eqh_eql_finds_nearby_pairs_not_only_median_matches():
    data = pd.DataFrame({
        "Date": pd.bdate_range("2024-01-01", periods=5, tz="UTC"),
        "Open": [9.5, 9.6, 19.0, 29.0, 39.0],
        "High": [10.00, 10.01, 20.0, 30.0, 40.0],
        "Low": [5.00, 5.005, 15.0, 25.0, 35.0],
        "Close": [9.0, 9.5, 19.5, 29.5, 39.5],
        "Volume": [1000] * 5,
    })
    pools = liquidity_pools(data, lookback=4, tolerance_pct=0.15)
    eqh = pools.loc[pools["Type"] == "EQH"]
    eql = pools.loc[pools["Type"] == "EQL"]
    assert not eqh.empty
    assert not eql.empty
    assert int(eqh.iloc[0]["Touches"]) == 2
    assert int(eql.iloc[0]["Touches"]) == 2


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
    assert result["liquidity"].empty
    assert result["order_blocks"].empty



def test_demand_zone_db_r_and_completed_test_lifecycle():
    data = pd.DataFrame({
        "Date": pd.bdate_range("2025-01-01", periods=9, tz="UTC"),
        "Open":   [12.0, 10.0, 10.0, 10.5, 10.5, 10.0, 10.0, 10.5, 10.0],
        "High":   [12.5, 11.0, 11.2, 12.5, 11.0, 11.5, 11.0, 11.0, 11.0],
        "Low":    [9.5, 9.5, 9.7, 9.8, 9.8, 10.1, 9.9, 9.8, 9.9],
        "Close":  [10.0, 10.2, 10.1, 12.0, 10.0, 10.0, 10.5, 10.0, 10.5],
        "Volume": [1000] * 9,
    })
    zones = identify_supply_demand_zones(data)
    demand = zones.loc[zones["Zone Type"] == "Demand"]
    assert len(demand) == 1
    zone = demand.iloc[0]
    assert zone["Pattern"] == "DBR"
    assert zone["Proximal"] == 10.2
    assert zone["Distal"] == 9.5
    assert zone["Test Count"] == 2
    assert zone["Test Status"] == "Repeatedly Tested"
    assert zone["Freshness Score"] == 3
    assert zone["Forward Freshness Score"] == 0
    assert zone["Forward Core Score"] == zone["Strength Score"] + zone["Time at Base Score"]


def test_supply_zone_rbd_and_fresh_status():
    data = pd.DataFrame({
        "Date": pd.bdate_range("2025-02-01", periods=4, tz="UTC"),
        "Open":   [10.0, 12.0, 12.0, 10.0],
        "High":   [12.5, 12.5, 12.2, 11.9],
        "Low":    [9.5, 11.0, 10.0, 8.5],
        "Close":  [12.0, 12.2, 10.5, 9.0],
        "Volume": [1000] * 4,
    })
    zones = identify_supply_demand_zones(data)
    supply = zones.loc[zones["Zone Type"] == "Supply"]
    assert len(supply) == 1
    zone = supply.iloc[0]
    assert zone["Pattern"] == "RBD"
    assert zone["Proximal"] == 12.0
    assert zone["Distal"] == 12.5
    assert zone["Test Count"] == 0
    assert zone["Test Status"] == "Fresh"
    assert zone["Forward Freshness Score"] == 3
    assert zone["Forward Core Score"] == 6


def test_zone_detection_handles_empty_and_short_data():
    assert identify_supply_demand_zones(pd.DataFrame()).empty
    assert identify_supply_demand_zones(sample_ohlcv(2)).empty


def test_zone_7_of_7_score_is_confirmed_only_after_second_exciting_legout():
    data = pd.DataFrame({
        "Date": pd.bdate_range("2025-03-01", periods=4, tz="UTC"),
        "Open":   [12.0, 10.0, 10.5, 12.0],
        "High":   [12.5, 11.2, 12.5, 14.5],
        "Low":    [9.5, 9.5, 9.8, 11.8],
        "Close":  [10.0, 10.2, 12.0, 14.0],
        "Volume": [1000] * 4,
    })
    zones = identify_supply_demand_zones(data)
    demand = zones.loc[zones["Zone Type"] == "Demand"]
    assert len(demand) == 1
    zone = demand.iloc[0]
    assert zone["Freshness Score"] == 3
    assert zone["Strength Score"] == 2
    assert zone["Time at Base Score"] == 2
    assert zone["Core Score"] == 7
    assert zone["Core Qualification"] == "7/7 Qualified"
    assert zone["Zone Date"] == data["Date"].iloc[3]


def test_time_at_base_score_uses_all_three_approved_bands():
    def make_data(base_count):
        opens = [12.0] + [10.0] * base_count + [10.2, 10.0]
        closes = [10.0] + [10.1] * base_count + [12.0, 10.5]
        highs = [12.5] + [11.0] * base_count + [12.5, 11.0]
        lows = [9.5] + [9.8] * base_count + [10.0, 9.8]
        return pd.DataFrame({
            "Date": pd.bdate_range("2025-04-01", periods=len(opens), tz="UTC"),
            "Open": opens, "High": highs, "Low": lows, "Close": closes,
            "Volume": [1000] * len(opens),
        })

    scores = {}
    for count in (2, 4, 6):
        zones = identify_supply_demand_zones(make_data(count))
        demand = zones.loc[zones["Zone Type"] == "Demand"]
        assert len(demand) == 1
        scores[count] = int(demand.iloc[0]["Time at Base Score"])
    assert scores == {2: 2, 4: 1, 6: 0}
