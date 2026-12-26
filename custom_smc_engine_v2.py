"""Custom SMC Engine V2 — explicit Core 7/7 scoring and 1% position sizing.

This is a separate engine module. Traditional SMC remains untouched.
Core qualification is evaluated using only candles available through as_of_date.
Optional six-point criteria are exposed as REVIEW_REQUIRED until their exact
approved operational tests are wired in; they never replace Core 7/7.
"""
from __future__ import annotations

import math
import numpy as np
import pandas as pd

from smc_core import run_standard_smc_core
from rule_validation_engine import run_rule_validation, validate_ohlcv

try:
    from smc_backtest import run_smc_backtest
except Exception:  # pragma: no cover - keeps diagnostics importable if backtest is unavailable
    run_smc_backtest = None

ENGINE_ID = "CUSTOM_SMC_V2"
ENGINE_VERSION = "2.0.0"
ENGINE_LABEL = "Custom SMC V2 — Core 7/7 + Optional 6 + Risk Management"

OPTIONAL_COMPONENTS = ("MLTFA", "EMA20", "RSI", "Sector Support", "Origin", "Trend")


def score_zone_core(*, side, base_candles, exciting_candles,
                    qualifying_gap, completed_tests):
    """Return the exact user-defined Freshness / Strength / Time-at-Base scores."""
    tests = max(0, int(completed_tests))
    base_count = max(0, int(base_candles))
    exciting_count = max(0, int(exciting_candles))

    if tests == 0:
        freshness_score, freshness_status = 3.0, "FRESH"
    elif tests == 1:
        freshness_score, freshness_status = 1.5, "TESTED_ONCE"
    else:
        freshness_score, freshness_status = 0.0, "TESTED_TWICE_OR_MORE"

    if bool(qualifying_gap):
        strength_score, strength_status = 2.0, "GAP_LEG_OUT"
    elif exciting_count >= 2:
        strength_score, strength_status = 2.0, "TWO_OR_MORE_EXCITING_CANDLES"
    elif exciting_count == 1:
        strength_score, strength_status = 1.0, "ONE_EXCITING_CANDLE_NO_GAP"
    else:
        strength_score, strength_status = 0.0, "NO_QUALIFYING_EXCITING_CANDLE"

    if 1 <= base_count <= 3:
        time_score, time_status = 2.0, "ONE_TO_THREE_BASE_CANDLES"
    elif 4 <= base_count <= 5:
        time_score, time_status = 1.0, "FOUR_TO_FIVE_BASE_CANDLES"
    else:
        time_score, time_status = 0.0, "MORE_THAN_FIVE_OR_INVALID_BASE_CANDLES"

    core_total = freshness_score + strength_score + time_score
    qualified = (
        freshness_score == 3.0
        and strength_score == 2.0
        and time_score == 2.0
        and core_total == 7.0
    )
    return {
        "Freshness Score": freshness_score,
        "Freshness Status": freshness_status,
        "Completed Tests": tests,
        "Strength Score": strength_score,
        "Strength Status": strength_status,
        "Leg-out Exciting Candle Count": exciting_count,
        "Qualifying Gap": bool(qualifying_gap),
        "Time at Base Score": time_score,
        "Time at Base Status": time_status,
        "Core Score": core_total,
        "Core 7/7 Status": "QUALIFIED" if qualified else "NOT_QUALIFIED",
        "Trade Qualified": qualified,
    }


def calculate_position_size(trading_capital, entry_price, stop_loss,
                            risk_pct=1.0, cap_to_cash=True):
    """Calculate whole-share quantity using Capital × risk% / |Entry − SL|.

    DSE cash-equity affordability is optionally applied as a second cap.
    Brokerage, taxes, slippage and tick-size rounding are not included.
    """
    capital = float(trading_capital)
    entry = float(entry_price)
    stop = float(stop_loss)
    pct = float(risk_pct)
    if not all(math.isfinite(v) for v in (capital, entry, stop, pct)):
        raise ValueError("Capital, Entry, Stop Loss and risk percentage must be finite.")
    if capital <= 0 or entry <= 0 or stop <= 0:
        raise ValueError("Capital, Entry and Stop Loss must be greater than zero.")
    if not 0 < pct <= 100:
        raise ValueError("risk_pct must be greater than 0 and no more than 100.")
    per_share_risk = abs(entry - stop)
    if per_share_risk <= 0:
        raise ValueError("Entry and Stop Loss must be different.")

    risk_budget = capital * pct / 100.0
    risk_based_qty = int(math.floor(risk_budget / per_share_risk))
    affordable_qty = int(math.floor(capital / entry)) if cap_to_cash else risk_based_qty
    quantity = max(0, min(risk_based_qty, affordable_qty))
    actual_risk = quantity * per_share_risk
    return {
        "Trading Capital": capital,
        "Risk Percentage": pct,
        "Risk Budget": risk_budget,
        "Entry Price": entry,
        "Stop Loss": stop,
        "Risk Per Share": per_share_risk,
        "Risk-Based Quantity": risk_based_qty,
        "Cash-Affordable Quantity": affordable_qty if cap_to_cash else None,
        "Recommended Quantity": quantity,
        "Estimated Position Value": quantity * entry,
        "Actual Stop-Loss Risk": actual_risk,
        "Unused Risk Budget": max(0.0, risk_budget - actual_risk),
        "Status": (
            "NO_WHOLE_SHARE_WITHIN_RISK_BUDGET" if quantity == 0
            else "CASH_LIMITED" if cap_to_cash and quantity < risk_based_qty
            else "OK"
        ),
        "Notes": "Excludes brokerage, taxes, slippage, circuit/queue effects and tick-size rounding.",
    }


def _find_date_index(candles, value):
    """Find an exact UTC candle date; tolerate unavailable/empty candle frames."""
    if not isinstance(candles, pd.DataFrame) or candles.empty or "Date" not in candles.columns:
        return None
    target = pd.to_datetime(value, utc=True, errors="coerce")
    if pd.isna(target):
        return None
    dates = pd.to_datetime(candles["Date"], utc=True, errors="coerce")
    matches = np.flatnonzero(dates.eq(target).to_numpy())
    return int(matches[0]) if len(matches) else None


def _completed_test_count(candles, side, proximal, legout_date, end_index=None):
    """Count completed PL retests only through the requested as-of candle."""
    start = _find_date_index(candles, legout_date)
    end = len(candles) - 1 if end_index is None else min(len(candles) - 1, int(end_index))
    if start is None or start >= end:
        return 0
    touched = False
    count = 0
    for i in range(start + 1, end + 1):
        row = candles.iloc[i]
        if side == "Demand":
            if float(row["Low"]) <= float(proximal):
                touched = True
            if touched and float(row["Close"]) > float(proximal):
                count += 1
                touched = False
        else:
            if float(row["High"]) >= float(proximal):
                touched = True
            if touched and float(row["Close"]) < float(proximal):
                count += 1
                touched = False
    return count


def _legout_evidence(candles, zone, end_index=None):
    """Count leg-out evidence using candles available at the requested as-of index.

    The first leg-out candle establishes the base-to-leg-out gap proxy. The
    exciting-candle sequence is counted only through end_index, preventing
    later candles from changing a historical signal's Core 7/7 qualification.
    """
    side = str(zone.get("Side", ""))
    base_end = _find_date_index(candles, zone.get("Base End"))
    if base_end is None or base_end + 1 >= len(candles):
        return 0, False, "LEG_OUT_EVIDENCE_UNAVAILABLE"

    first = base_end + 1
    last = len(candles) - 1 if end_index is None else min(len(candles) - 1, int(end_index))
    if last < first:
        return 0, False, "LEG_OUT_NOT_YET_AVAILABLE"

    count = 0
    for i in range(first, last + 1):
        row = candles.iloc[i]
        candle_range = float(row["High"] - row["Low"])
        body = abs(float(row["Close"] - row["Open"]))
        directional = (
            float(row["Close"]) > float(row["Open"])
            if side == "Demand"
            else float(row["Close"]) < float(row["Open"])
        )
        exciting = candle_range > 0 and body / candle_range > 0.5
        if directional and exciting:
            count += 1
        else:
            break

    base_count = int(zone.get("Base Candles", 1))
    base_start = max(0, base_end - base_count + 1)
    base = candles.iloc[base_start:base_end + 1]
    legout = candles.iloc[first]
    if side == "Demand":
        gap = float(legout["Low"]) > float(base["High"].max())
    else:
        gap = float(legout["High"]) < float(base["Low"].min())
    return count, bool(gap), "BASE_TO_LEGOUT_RANGE_NON_OVERLAP_PROXY"



def _core7_allows_traditional_signal(candles, zones, signal_i, ob_i, backtest_candles, audit_records=None):
    """Evaluate Core 7/7 strictly as of each historical Traditional signal candle."""
    signal_date = backtest_candles.iloc[int(signal_i)]["Date"]
    ob_date = backtest_candles.iloc[int(ob_i)]["Date"] if ob_i is not None else pd.NaT
    candle_signal_i = _find_date_index(candles, signal_date)
    candle_ob_i = _find_date_index(candles, ob_date) if pd.notna(ob_date) else None
    candidates = []
    if candle_signal_i is not None and candle_ob_i is not None and zones is not None and not zones.empty:
        ob = candles.iloc[candle_ob_i]
        ob_low, ob_high = float(ob["Low"]), float(ob["High"])
        for _, zone in zones.iterrows():
            if str(zone.get("Side")) != "Demand":
                continue
            legout_i = _find_date_index(candles, zone.get("Leg-out Date"))
            if legout_i is None or legout_i > candle_signal_i:
                continue
            zone_low = min(float(zone["Proximal"]), float(zone["Distal"]))
            zone_high = max(float(zone["Proximal"]), float(zone["Distal"]))
            if ob_high < zone_low or ob_low > zone_high:
                continue
            exciting_count, gap, gap_method = _legout_evidence(candles, zone, end_index=candle_signal_i)
            completed_tests = _completed_test_count(
                candles, "Demand", float(zone["Proximal"]),
                zone["Leg-out Date"], end_index=candle_signal_i
            )
            score = score_zone_core(
                side="Demand", base_candles=zone["Base Candles"],
                exciting_candles=exciting_count, qualifying_gap=gap,
                completed_tests=completed_tests,
            )
            candidates.append({
                "Zone Base Start": zone.get("Base Start"),
                "Zone Leg-out Date": zone.get("Leg-out Date"),
                "Freshness Score (at signal)": score["Freshness Score"],
                "Completed Tests (at signal)": score["Completed Tests"],
                "Strength Score (at signal)": score["Strength Score"],
                "Exciting Candles (at signal)": score["Leg-out Exciting Candle Count"],
                "Qualifying Gap (proxy)": score["Qualifying Gap"],
                "Time at Base Score": score["Time at Base Score"],
                "Core Score (at signal)": score["Core Score"],
                "Core 7/7 Status (at signal)": score["Core 7/7 Status"],
                "Gap Detection Method": gap_method,
            })
    passed = any(row["Core 7/7 Status (at signal)"] == "QUALIFIED" for row in candidates)
    if audit_records is not None:
        best = next((row for row in candidates if row["Core 7/7 Status (at signal)"] == "QUALIFIED"),
                    candidates[0] if candidates else {})
        audit_records.append({
            "Signal Date": signal_date, "Traditional OB Date": ob_date,
            "Overlapping Demand Zones": len(candidates),
            "Historical Core 7/7 Result": "PASSED" if passed else "REJECTED",
            **best,
            "Evaluation Basis": "Only candles up to and including this signal date",
        })
    return passed


def _build_core7_entry_filter(candles, zones):
    """Return the causal entry filter and its per-signal audit log."""
    audit_records = []
    def _allows(signal_i, ob_i, backtest_candles):
        return _core7_allows_traditional_signal(
            candles, zones, signal_i, ob_i, backtest_candles, audit_records
        )
    return _allows, audit_records


def _apply_core_scores(zones, candles):
    out = zones.copy()
    if out.empty:
        return out
    scored = []
    for _, zone in out.iterrows():
        exciting_count, gap, gap_method = _legout_evidence(
            candles, zone, end_index=len(candles) - 1
        )
        completed_tests = _completed_test_count(
            candles, str(zone["Side"]), float(zone["Proximal"]), zone["Leg-out Date"]
        )
        score = score_zone_core(
            side=zone["Side"],
            base_candles=zone["Base Candles"],
            exciting_candles=exciting_count,
            qualifying_gap=gap,
            completed_tests=completed_tests,
        )
        score["Gap Detection Method"] = gap_method
        score["Gap Formula Status"] = "PROXY — Episode 18 gap-zone-start refinement not implemented"
        # Six optional criteria are retained as distinct fields, not guessed.
        for item in OPTIONAL_COMPONENTS:
            score[f"Optional {item} Score"] = pd.NA
            score[f"Optional {item} Status"] = "REVIEW_REQUIRED — exact scoring condition not operationalised"
        score["Optional Score Total"] = pd.NA
        score["Optional Score Status"] = "REVIEW_REQUIRED — optional criteria are not yet calculated"
        score["Trade Execution Ready"] = False
        score["Execution Status"] = (
            "REVIEW_REQUIRED — approved tick buffer, invalidation and target/exit policy "
            "must be operational before an executable order can be emitted"
        )
        scored.append(score)
    score_frame = pd.DataFrame(scored, index=out.index)
    return pd.concat([out, score_frame], axis=1)


def run_custom_smc_engine_v2(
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
    risk_pct=1.0,
    as_of_date=None,
    traditional_result=None,
):
    """Run Traditional diagnostic foundation plus explicit Custom Core 7/7.

    A supplied as_of_date truncates source candles before detection and scoring,
    preventing later observations from leaking into a historical snapshot.
    """
    if data is None or not isinstance(data, pd.DataFrame):
        frame = pd.DataFrame()
    else:
        frame = data.copy()
    if "Date" in frame.columns:
        frame["Date"] = pd.to_datetime(frame["Date"], errors="coerce", utc=True)
        frame = frame.dropna(subset=["Date"]).sort_values("Date").reset_index(drop=True)
    if as_of_date is not None and not frame.empty:
        cutoff = pd.to_datetime(as_of_date, errors="coerce", utc=True)
        if pd.isna(cutoff):
            raise ValueError("as_of_date could not be parsed.")
        frame = frame.loc[frame["Date"] <= cutoff].reset_index(drop=True)

    core = run_standard_smc_core(
        frame.copy(), pivot_left=pivot_left, pivot_right=pivot_right,
        liquidity_lookback=liquidity_lookback,
        equal_level_tolerance_pct=equal_level_tolerance_pct,
        ob_lookback=ob_lookback,
        dealing_range_lookback=dealing_range_lookback,
    )
    # Traditional Engine is the single source of Demand/Supply zone identity.
    # Do not run a second independent zone detector when its result is supplied.
    if isinstance(traditional_result, dict):
        rules = dict(traditional_result)
        candles = rules.get("zone_candles")
        traditional_zones = rules.get("zones", pd.DataFrame()).copy()
        # The Traditional wrapper normally supplies zone_candles. Older cached
        # results or partial results may omit it or provide a column-less frame.
        # Rebuild the exact Rule Validation candle set from the same input rather
        # than passing an unusable empty frame into historical date lookup.
        if not isinstance(candles, pd.DataFrame) or "Date" not in candles.columns:
            candles, _ = validate_ohlcv(frame.copy())
        else:
            candles = candles.copy()
    else:
        rules = run_rule_validation(
            frame.copy(), symbol=symbol,
            pivot_left=pivot_left, pivot_right=pivot_right,
        )
        candles = rules.get("candles", pd.DataFrame()).copy()
        traditional_zones = rules.get("zones", pd.DataFrame()).copy()
        if "Date" not in candles.columns:
            candles, _ = validate_ohlcv(frame.copy())
    rules["candles"] = candles
    zones = _apply_core_scores(traditional_zones, candles)
    qualified = zones.loc[zones["Trade Qualified"].eq(True)].copy() if not zones.empty else pd.DataFrame()

    # Custom trades use the same Traditional SMC setup, entry, stop, target,
    # exit and management code. The sole additional filter is Core 7/7 on an
    # overlapping, still-fresh Demand zone at the signal candle.
    custom_backtest = {"trades": pd.DataFrame(), "equity": pd.DataFrame(),
                       "summary": {"trade_count": 0, "warning": "Traditional SMC backtest unavailable."}}
    if run_smc_backtest is not None:
        entry_filter, historical_signal_audit_records = _build_core7_entry_filter(candles, zones)
        custom_backtest = run_smc_backtest(
            frame.copy(), pivot_left=int(pivot_left), pivot_right=int(pivot_right),
            ob_lookback=int(ob_lookback),
            sweep_window=10,
            target_r=float(target_r), max_holding=int(max_holding),
            fee_pct_per_side=float(fee_pct_per_side),
            entry_allowed=entry_filter,
        )
    historical_signal_audit = pd.DataFrame(historical_signal_audit_records if run_smc_backtest is not None else [])
    custom_trades = custom_backtest.get("trades", pd.DataFrame()).copy()
    if not custom_trades.empty:
        custom_trades["Is Custom Trade"] = True
        custom_trades["Trade Label"] = "Custom SMC V2 — Traditional execution + Core 7/7 gate"
    fallback = run_smc_backtest(
        frame.copy(), pivot_left=int(pivot_left), pivot_right=int(pivot_right),
        sweep_window=10,
        target_r=float(target_r), max_holding=int(max_holding),
        fee_pct_per_side=float(fee_pct_per_side),
    ) if run_smc_backtest is not None else {"trades": pd.DataFrame()}
    fallback_trades = fallback.get("trades", pd.DataFrame()).copy()
    if not fallback_trades.empty:
        fallback_trades["Is Custom Trade"] = False
        fallback_trades["Trade Label"] = "Traditional baseline — shown for comparison only"

    result = {
        **rules,
        "engine": {
            "id": ENGINE_ID,
            "version": ENGINE_VERSION,
            "label": ENGINE_LABEL,
            "architecture": "Traditional Engine zone detection → same zones scored by Core 7/7 → identical Traditional execution backtest",
            "core_gate": {
                "freshness": 3.0,
                "strength": 2.0,
                "time_at_base": 2.0,
                "required_total": 7.0,
                "optional_can_replace_core": False,
            },
            "optional_components": list(OPTIONAL_COMPONENTS),
            "optional_score_status": "REVIEW_REQUIRED until each approved component has exact operational criteria",
            "risk_management": {
                "default_risk_pct": float(risk_pct),
                "risk_per_trade_formula": "Trading Capital × Risk Percentage",
                "quantity_formula": "floor(Risk Budget / abs(Entry Price − Stop Loss))",
                "cash_affordability_cap": True,
            },
            "trade_metrics_status": "EXECUTED — shared Traditional zones and execution rules filtered by mandatory Custom Core 7/7 gate",
            "execution_inherited_from": "run_smc_backtest — same baseline entry, stop, target, exit and trade management as Traditional Engine",
            "limitations": [
                "The six Optional criteria are visible but not assigned guessed scores.",
                "Gap is detected as a transparent Base-to-Leg-out range non-overlap proxy; Episode 18 gap-zone-start refinement remains outstanding.",
                "Passing Core 7/7 is a qualification gate; an overlapping qualified Demand zone must also pass the existing Traditional signal logic.",
                "Custom trades inherit the exact same deterministic Traditional backtest entry, stop, target, exit and management logic; only the Core 7/7 gate is added.",
                "The repository's current Traditional execution model is a long-only deterministic proxy; bearish short-side execution is not yet implemented in that shared baseline.",
                "Position sizing excludes brokerage, taxes, slippage, circuit/queue effects and tick-size rounding.",
            ],
        },
        "standard_core": core,
        "zones": zones,
        "qualified_zones": qualified,
        "historical_signal_audit": historical_signal_audit,
        "traditional_fallback_candidates": fallback_trades,
        "trades": custom_trades,
        "equity": custom_backtest.get("equity", pd.DataFrame()),
        "signal_diagnostics": custom_backtest.get("signal_diagnostics", {
            "raw_setup_signals": 0, "filter_passed_signals": 0,
            "filter_rejected_signals": 0, "filter_evaluated": False,
        }),
        "structure": core.get("structure", pd.DataFrame()),
        "fvg": core.get("fvg", pd.DataFrame()),
        "liquidity": core.get("liquidity", pd.DataFrame()),
        "order_blocks": core.get("order_blocks", pd.DataFrame()),
        "premium_discount": core.get("premium_discount", {}),
        "summary": {
            **rules.get("summary", {}),
            "status": "CUSTOM_SMC_V2_CORE_7_OF_7",
            "demand_candidates": int((zones["Side"] == "Demand").sum()) if not zones.empty else 0,
            "supply_candidates": int((zones["Side"] == "Supply").sum()) if not zones.empty else 0,
            "core_qualified_zones": int(len(qualified)),
            "traditional_fallback_candidate_trades": int(len(fallback_trades)),
            "custom_trade_count": int(len(custom_trades)),
            "signal_diagnostics": custom_backtest.get("signal_diagnostics", {}),
            "trade_metrics": custom_backtest.get("summary", {}),

        },
    }
    return result
