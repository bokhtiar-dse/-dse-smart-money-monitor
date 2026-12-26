"""Our Custom SMC: shared Standard-SMC core plus approved project rule layer.

The standard core is executed first and retained as a common foundation.
The custom layer adds the applied-rule zone detector (including BC-C17),
approved demand/supply boundary and test semantics, and project qualification
status. Unresolved rule operationalisations remain REVIEW_REQUIRED; no
synthetic trades or invented Core 7/7 qualification are emitted.
"""
from __future__ import annotations
import pandas as pd
from smc_core import run_standard_smc_core, prepare_ohlcv
from rule_validation_engine import run_rule_validation

ENGINE_ID="OUR_CUSTOM_SMC"
ENGINE_VERSION="2.0.0"
ENGINE_LABEL="Our Custom SMC — Standard Core + Applied Rule Book"

def run_custom_engine(data, symbol="UNKNOWN", *, pivot_left=3, pivot_right=3,
                      liquidity_lookback=20, equal_level_tolerance_pct=0.15,
                      ob_lookback=12, dealing_range_lookback=50):
    # Both engines receive the exact same source frame. The shared core is
    # executed as the foundation, then the custom rule layer is applied.
    core=run_standard_smc_core(
        data.copy(), pivot_left=pivot_left, pivot_right=pivot_right,
        liquidity_lookback=liquidity_lookback,
        equal_level_tolerance_pct=equal_level_tolerance_pct,
        ob_lookback=ob_lookback,
        dealing_range_lookback=dealing_range_lookback)
    rules=run_rule_validation(data.copy(),symbol=symbol,
                              pivot_left=pivot_left,pivot_right=pivot_right)
    zones=rules.get("zones",pd.DataFrame()).copy()
    if not zones.empty:
        # Preserve the approved first-leg-out / PL retest distinction.
        zones["Freshness Status"]="FRESH"
        if "First Retest" in zones:
            zones.loc[zones["First Retest"].notna(),"Freshness Status"]="FIRST_RETEST_OBSERVED"
        zones["Core 7/7 Status"]="REVIEW_REQUIRED"
        zones["Trade Qualified"]=False
        zones["Qualification Note"]="Time-at-Base 2/2 operational definition unresolved; no zone may be marked Trade Qualified."
        zones["BC-C17 Applied"]="Yes — adjacent full-range-inside-envelope exception"
        zones["Execution Status"]="ZONE_CANDIDATE_ONLY"
    result={
        **rules,
        "engine":{"id":ENGINE_ID,"version":ENGINE_VERSION,"label":ENGINE_LABEL,
            "architecture":"Shared Standard SMC core -> approved Custom Rule Book layer",
            "trade_metrics_status":"REVIEW_REQUIRED",
            "implemented_rule_groups":["BC-C01/C05/C08/C14/C16/C17","EC-C01/C02/C04/C10",
                "DZ-C01..C11 candidate detection and PL/DL/price-achievement/test evidence",
                "SZ-C01..C11 mirrored candidate detection and PL/DL/test evidence",
                "Standard SMC structure, FVG, OB, EQH/EQL and premium/discount diagnostics"],
            "not_yet_operational":["Core 7/7 Time-at-Base 2/2","complete Gap Theory start/eligibility and no-double-count logic",
                "lower-timeframe base search (intraday source candles unavailable)","MTA alignment beyond available completed daily/weekly/monthly data",
                "DSE tick schedule/buffer","approved invalidation/lifecycle and target/exit policy",
                "complete bearish and bullish trade execution","numeric zone accuracy success/failure outcome definition"],
            "limitations":["Unresolved rules are not silently guessed or promoted to ACTIVE.",
                "Price Achievement and later retest history are retrospective zone evidence; they must not be treated as information available on the zone-formation date.",
                "No Trade Qualified status is emitted while Core 7/7 is not fully computable."]},
        "standard_core":core,
        "zones":zones,
        "structure":core.get("structure",pd.DataFrame()),
        "fvg":core.get("fvg",pd.DataFrame()),
        "liquidity":core.get("liquidity",pd.DataFrame()),
        "order_blocks":core.get("order_blocks",pd.DataFrame()),
        "premium_discount":core.get("premium_discount",{}),
        "summary":{**rules.get("summary",{}),
            "status":"CUSTOM_CORE_PLUS_RULE_LAYER",
            "trade_metrics":"REVIEW_REQUIRED — no trades fabricated while approved entry/exit/qualification operational details remain unresolved."}
    }
    return result
