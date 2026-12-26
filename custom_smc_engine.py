"""Our Custom SMC engine adapter for the DSE head-to-head research lab.

V1 executes the currently implemented subset of approved project rules for
Demand/Supply zone evidence. Unresolved qualification, tick-size, invalidation,
and exit rules remain REVIEW_REQUIRED; this module never fabricates trades.
"""
from __future__ import annotations

from rule_validation_engine import run_rule_validation

ENGINE_ID = "OUR_CUSTOM_SMC"
ENGINE_VERSION = "1.0.0"
ENGINE_LABEL = "Our Custom SMC — approved-rule subset"


def run_custom_engine(data, symbol="UNKNOWN", *, pivot_left=3, pivot_right=3):
    """Run Engine B against the same OHLCV frame used by Engine A."""
    result = run_rule_validation(
        data.copy(),
        symbol=symbol,
        pivot_left=int(pivot_left),
        pivot_right=int(pivot_right),
    )
    result["engine"] = {
        "id": ENGINE_ID,
        "version": ENGINE_VERSION,
        "label": ENGINE_LABEL,
        "scope": "Implemented approved Demand/Supply zone rules plus structure/FVG diagnostics",
        "trade_metrics_status": "REVIEW_REQUIRED",
        "limitations": [
            "Not all approved Rule Book clauses are executable yet.",
            "Core 7/7 Time-at-Base operational scoring is unresolved.",
            "DSE tick-size schedule and complete entry/stop/exit/target policy are unresolved.",
            "BC-C17 adjacent-base envelope exception is not yet implemented.",
        ],
    }
    return result
