"""Our Custom SMC: complete Traditional baseline + mandatory project qualification.

Traditional SMC execution is the fallback wherever the project Rule Book has
no separate operational rule. Approved custom rules override that fallback.
The mandatory Core 7/7 gate is never waived by optional points. Time-at-Base
2/2 remains unresolved, so no candidate can currently pass the complete gate.
"""
from __future__ import annotations

import pandas as pd

from smc_core import run_standard_smc_core
from rule_validation_engine import run_rule_validation
from smc_backtest import run_smc_backtest

ENGINE_ID = "OUR_CUSTOM_SMC"
ENGINE_VERSION = "2.1.0"
ENGINE_LABEL = "Our Custom SMC — Traditional SMC + Approved Rules + Core 7/7"


def _qualify_zone_candidates(zones: pd.DataFrame) -> pd.DataFrame:
    """Attach explicit Core 7/7 evidence; never infer unresolved points."""
    out = zones.copy()
    if out.empty:
        return out

    # Freshness can only be scored as-of the candidate's formation date here.
    # Later retest fields are retained as retrospective diagnostics and are
    # deliberately not used to backdate a qualification decision.
    out["Freshness Score"] = 3.0
    out["Freshness Status at Formation"] = "FRESH"
    out["Strength Score"] = 1.0
    out["Strength Status"] = "ONE_EXCITING_LEG_OUT"
    out["Time at Base Score"] = pd.NA
    out["Time at Base Status"] = "REVIEW_REQUIRED — approved 2/2 definition not operational"
    out["Core Score"] = pd.NA
    out["Core 7/7 Status"] = "REVIEW_REQUIRED"
    out["Trade Qualified"] = False
    out["Qualification Reason"] = (
        "Time-at-Base 2/2 is unresolved; optional points cannot replace a missing Core point."
    )
    out["Optional Points"] = "Diagnostic only; cannot compensate for Core 7/7"
    return out


def run_custom_engine(
    data,
    symbol="UNKNOWN",
    *,
    pivot_left=3,
    pivot_right=3,
    target_r=2.0,
    max_holding=30,
    fee_pct_per_side=0.40,
    liquidity_lookback=20,
    equal_level_tolerance_pct=0.15,
    ob_lookback=12,
    dealing_range_lookback=50,
):
    """Run shared Traditional SMC foundation, then apply the custom rule gate.

    The same deterministic Traditional execution model is retained as the
    default for entry/exit parameters not separately operationalised by the
    approved custom rulebook. Its trades are candidate opportunities only;
    they are NOT Custom trades unless a Custom zone passes all 7 Core points.
    """
    core = run_standard_smc_core(
        data.copy(),
        pivot_left=pivot_left,
        pivot_right=pivot_right,
        liquidity_lookback=liquidity_lookback,
        equal_level_tolerance_pct=equal_level_tolerance_pct,
        ob_lookback=ob_lookback,
        dealing_range_lookback=dealing_range_lookback,
    )
    rules = run_rule_validation(
        data.copy(), symbol=symbol,
        pivot_left=pivot_left, pivot_right=pivot_right,
    )
    zones = _qualify_zone_candidates(rules.get("zones", pd.DataFrame()).copy())

    # Traditional default execution is used as the fallback candidate model.
    # Do not report these as Custom trades: the mandatory qualification gate
    # is currently blocked by the unresolved Time-at-Base definition.
    fallback = run_smc_backtest(
        data.copy(),
        pivot_left=int(pivot_left),
        pivot_right=int(pivot_right),
        target_r=float(target_r),
        max_holding=int(max_holding),
        fee_pct_per_side=float(fee_pct_per_side),
    )
    candidate_trades = fallback.get("trades", pd.DataFrame()).copy()
    if not candidate_trades.empty:
        candidate_trades["Custom Qualification Status"] = "BLOCKED — Core 7/7 not computable"
        candidate_trades["Is Custom Trade"] = False

    qualified_zones = zones[zones.get("Trade Qualified", pd.Series(dtype=bool)).eq(True)] if not zones.empty else pd.DataFrame()
    custom_trades = pd.DataFrame()
    demand_count = int((zones["Side"] == "Demand").sum()) if not zones.empty else 0
    supply_count = int((zones["Side"] == "Supply").sum()) if not zones.empty else 0

    result = {
        **rules,
        "engine": {
            "id": ENGINE_ID,
            "version": ENGINE_VERSION,
            "label": ENGINE_LABEL,
            "architecture": "Complete Traditional SMC foundation + approved Custom Rule Book + mandatory Core 7/7 gate",
            "trade_metrics_status": "REVIEW_REQUIRED — Time-at-Base 2/2 unresolved",
            "rule_priority": {
                "approved_custom_rule": "Overrides the corresponding Traditional SMC default",
                "no_custom_rule": "Use the same Traditional SMC default execution/rule",
                "neither_rule_operational": "REVIEW_REQUIRED; do not guess",
            },
            "implemented_rule_groups": [
                "Shared causal Standard SMC structure, FVG, liquidity, OB and premium/discount",
                "Applied Base/Exciting Candle and Demand/Supply zone candidate evidence",
                "Mandatory Freshness 3/3 + Strength 2/2 + Time-at-Base 2/2 qualification gate",
                "Traditional execution fallback for parameters without a separate operational Custom rule",
            ],
            "qualification_gate": {
                "freshness_required": 3,
                "strength_required": 2,
                "time_at_base_required": 2,
                "optional_points_can_replace_core": False,
                "qualified_zones": len(qualified_zones),
                "blocked_reason": "Time-at-Base 2/2 operational definition is not yet approved/implemented",
            },
            "not_yet_operational": [
                "Time-at-Base 2/2 exact operational definition",
                "Complete Gap Theory start/eligibility and no-double-count logic",
                "Multi-leg-out strength and repeated completed-test counting",
                "Lower-timeframe base search (intraday source candles unavailable)",
                "MTA alignment beyond available completed daily/weekly/monthly data",
                "DSE tick schedule and exact entry buffer where Custom rule overrides Traditional default",
                "Approved Custom invalidation/target/exit overrides",
                "Complete bearish short-side execution",
            ],
            "limitations": [
                "Traditional fallback trades are candidate opportunities, not Custom trades.",
                "No Custom trade is emitted unless an associated Custom zone passes all 7 Core points.",
                "Optional points cannot compensate for a Core score below 7/7.",
                "Retrospective price achievement/retest history is not used as formation-date information.",
            ],
        },
        "standard_core": core,
        "zones": zones,
        "qualified_zones": qualified_zones,
        "traditional_fallback_candidates": candidate_trades,
        "trades": custom_trades,
        "structure": core.get("structure", pd.DataFrame()),
        "fvg": core.get("fvg", pd.DataFrame()),
        "liquidity": core.get("liquidity", pd.DataFrame()),
        "order_blocks": core.get("order_blocks", pd.DataFrame()),
        "premium_discount": core.get("premium_discount", {}),
        "summary": {
            **rules.get("summary", {}),
            "status": "TRADITIONAL_CORE_PLUS_CUSTOM_7_OF_7_GATE",
            "demand_candidates": demand_count,
            "supply_candidates": supply_count,
            "traditional_fallback_candidate_trades": int(len(candidate_trades)),
            "custom_qualified_zones": int(len(qualified_zones)),
            "custom_trade_count": 0,
            "trade_metrics": "REVIEW_REQUIRED — no candidate can pass while Time-at-Base 2/2 is unresolved.",
        },
    }
    return result
