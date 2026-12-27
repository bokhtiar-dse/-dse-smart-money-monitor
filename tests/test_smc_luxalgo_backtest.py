import pandas as pd

from smc_luxalgo_backtest import _zone_matches_ob, run_luxalgo_smc_backtest


def _sample():
    dates = pd.date_range("2024-01-01", periods=25, freq="D", tz="UTC")
    rows = []
    for i, d in enumerate(dates):
        if i == 20:
            o, h, l, c = 10.0, 13.0, 9.0, 12.5
        elif i == 21:
            o, h, l, c = 12.5, 13.0, 12.0, 12.8
        elif i == 22:
            o, h, l, c = 12.8, 21.0, 12.5, 20.0
        else:
            o, h, l, c = 10.0, 11.0, 9.0, 10.0
        rows.append({"Date": d, "Open": o, "High": h, "Low": l, "Close": c, "Volume": 1000})
    data = pd.DataFrame(rows)
    internal = pd.DataFrame([{
        "Date": dates[20], "Structure": "BOS", "Direction": "Bullish",
        "Broken Level": 10.5, "Trend": 1,
    }])
    obs = pd.DataFrame([{
        "Stream": "Internal", "Side": "Bullish OB", "Break Type": "BOS",
        "Break Date": dates[20], "Date": dates[18], "High": 9.5,
        "Low": 8.5, "Midpoint": 9.0, "Mitigation Date": dates[23],
        "Status": "Mitigated", "Source Index": 18,
    }])
    sweeps = pd.DataFrame([{
        "Date": dates[15], "Type": "Bullish Liquidity Sweep",
        "Level": 9.0, "Reference Pivot Date": dates[10], "Confirmation Index": 15,
    }])
    engine_result = {
        "ohlcv": data,
        "internal_structure": internal,
        "internal_order_blocks": obs,
        "liquidity_sweeps": sweeps,
    }
    zones = pd.DataFrame([{
        "Zone Type": "Demand", "Zone Date": dates[19],
        "Proximal": 9.5, "Distal": 8.5,
        "Core Qualification": "7/7 Qualified",
        "Test Status": "Tested Once",
        "Forward Core Qualification": "Not 7/7",
    }])
    return data, engine_result, zones


def test_gate_requires_prior_7of7_demand_overlap():
    _, _, zones = _sample()
    ok, _ = _zone_matches_ob(pd.Timestamp("2024-01-21", tz="UTC"), 8.5, 9.5, zones)
    assert ok
    zones.loc[0, "Zone Date"] = pd.Timestamp("2024-01-22", tz="UTC")
    ok, _ = _zone_matches_ob(pd.Timestamp("2024-01-21", tz="UTC"), 8.5, 9.5, zones)
    assert not ok


def test_supply_and_non_7of7_zones_do_not_pass_demand_gate():
    _, _, zones = _sample()
    zones.loc[0, "Zone Type"] = "Supply"
    assert not _zone_matches_ob(pd.Timestamp("2024-01-21", tz="UTC"), 8.5, 9.5, zones)[0]
    zones.loc[0, "Zone Type"] = "Demand"
    zones.loc[0, "Core Qualification"] = "Not 7/7"
    assert not _zone_matches_ob(pd.Timestamp("2024-01-21", tz="UTC"), 8.5, 9.5, zones)[0]


def test_baseline_and_7of7_gate_use_same_smc_signal_and_exit_rules():
    data, engine_result, zones = _sample()
    result = run_luxalgo_smc_backtest(
        data, engine_result, zones,
        sweep_window=10, displacement_multiple=1.0,
        target_r=2.0, max_holding=10, fee_pct_per_side=0.0,
    )
    assert result["baseline"]["signal_diagnostics"]["raw_setup_signals"] == 1
    assert result["baseline"]["summary"]["trade_count"] == 1
    assert result["gated"]["summary"]["trade_count"] == 1
    assert result["baseline"]["trades"].iloc[0]["Entry Date"] == result["gated"]["trades"].iloc[0]["Entry Date"]
    assert result["baseline"]["trades"].iloc[0]["Exit Date"] == result["gated"]["trades"].iloc[0]["Exit Date"]


def test_gate_rejects_signal_without_7of7_but_baseline_keeps_it():
    data, engine_result, zones = _sample()
    zones.loc[0, "Core Qualification"] = "Not 7/7"
    result = run_luxalgo_smc_backtest(
        data, engine_result, zones,
        sweep_window=10, displacement_multiple=1.0,
        target_r=2.0, max_holding=10, fee_pct_per_side=0.0,
    )
    assert result["baseline"]["summary"]["trade_count"] == 1
    assert result["gated"]["summary"]["trade_count"] == 0
    assert result["gated"]["signal_diagnostics"]["filter_rejected_signals"] == 1
