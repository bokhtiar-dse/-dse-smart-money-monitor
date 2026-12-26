"""Traditional SMC baseline for the DSE comparative research lab.

Runs the shared causal Standard-SMC diagnostic core and the current
mechanical long-only sweep/BOS/displacement/OB trade model. The trade model
is explicitly a deterministic baseline proxy, not a complete discretionary
SMC implementation or full bearish short-side engine.
"""
from __future__ import annotations
from smc_core import run_standard_smc_core
from smc_backtest import run_smc_backtest, run_smc_backtest_ob_retest
from rule_validation_engine import run_rule_validation
import pandas as pd

ENGINE_ID="TRADITIONAL_SMC"
ENGINE_VERSION="2.0.0"
ENGINE_LABEL="Traditional SMC — Standard core + mechanical baseline"

def run_traditional_engine(data, *, pivot_left=3, pivot_right=3,
                           target_r=2.0, max_holding=30,
                           fee_pct_per_side=0.40, ob_retest=False,
                           liquidity_lookback=20, equal_level_tolerance_pct=0.15,
                           ob_lookback=12, dealing_range_lookback=50):
    core=run_standard_smc_core(
        data.copy(),pivot_left=pivot_left,pivot_right=pivot_right,
        liquidity_lookback=liquidity_lookback,
        equal_level_tolerance_pct=equal_level_tolerance_pct,
        ob_lookback=ob_lookback,dealing_range_lookback=dealing_range_lookback)
    runner=run_smc_backtest_ob_retest if ob_retest else run_smc_backtest
    result=runner(data.copy(),pivot_left=int(pivot_left),pivot_right=int(pivot_right),
        target_r=float(target_r),max_holding=int(max_holding),
        fee_pct_per_side=float(fee_pct_per_side))
    zone_evidence=run_rule_validation(data.copy(), pivot_left=pivot_left, pivot_right=pivot_right)
    result["zones"]=zone_evidence.get("zones", pd.DataFrame())
    result["zone_candles"]=zone_evidence.get("candles", pd.DataFrame())
    result["zone_data_quality"]=zone_evidence.get("data_quality", {})
    result["standard_core"]=core
    result["structure"]=core["structure"]
    result["fvg"]=core["fvg"]
    result["liquidity"]=core["liquidity"]
    result["order_blocks"]=core["order_blocks"]
    result["premium_discount"]=core["premium_discount"]
    result["engine"]={
        "id":ENGINE_ID,"version":ENGINE_VERSION,"label":ENGINE_LABEL,
        "architecture":"Standard SMC core + deterministic trade baseline",
        "scope":"Causal structure, FVG, OB, EQH/EQL and premium/discount diagnostics; long-only sweep + BOS/CHoCH + displacement + OB trade proxy.",
        "limitations":["Not every discretionary Traditional-SMC interpretation is formalised.",
            "Trade execution is long-only; bearish short-side trades are not implemented.",
            "Daily OHLC cannot resolve intrabar order; same-bar stop/target collision uses conservative stop-first.",
            "EQH/EQL tolerance and rolling dealing-range lookback are experimental diagnostics, not universal SMC thresholds.",
            "The fixed 2R target and next-session entry are comparison assumptions, not a claim that these are universal Traditional SMC rules."]
    }
    return result
