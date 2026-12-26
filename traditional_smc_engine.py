"""Traditional SMC engine adapter for the DSE head-to-head research lab.

V1 is a deterministic, causal long-only baseline:
liquidity sweep -> confirmed BOS/CHoCH -> displacement -> bearish-candle
Order Block reference -> next-session entry (or optional OB revisit).

This is deliberately labelled a mechanical Traditional-SMC proxy. It is not
a complete encoding of every discretionary SMC methodology and does not yet
produce a full bearish short-side trade catalogue.
"""
from __future__ import annotations

from smc_backtest import run_smc_backtest, run_smc_backtest_ob_retest

ENGINE_ID = "TRADITIONAL_SMC"
ENGINE_VERSION = "1.0.0"
ENGINE_LABEL = "Traditional SMC — causal baseline"


def run_traditional_engine(data, *, pivot_left=3, pivot_right=3,
                           target_r=2.0, max_holding=30,
                           fee_pct_per_side=0.40, ob_retest=False):
    """Run Engine A on the supplied OHLCV frame without mutating it."""
    runner = run_smc_backtest_ob_retest if ob_retest else run_smc_backtest
    result = runner(
        data.copy(),
        pivot_left=int(pivot_left),
        pivot_right=int(pivot_right),
        target_r=float(target_r),
        max_holding=int(max_holding),
        fee_pct_per_side=float(fee_pct_per_side),
    )
    result["engine"] = {
        "id": ENGINE_ID,
        "version": ENGINE_VERSION,
        "label": ENGINE_LABEL,
        "scope": "Long-only sweep + confirmed BOS/CHoCH + displacement + OB reference",
        "limitations": [
            "Mechanical Traditional-SMC proxy, not every discretionary interpretation.",
            "No complete bearish short-side trade engine in V1.",
            "Daily OHLC bars cannot resolve intrabar execution order.",
        ],
    }
    return result
