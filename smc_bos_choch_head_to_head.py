"""BOS/CHoCH SMC head-to-head backtest.

Engine A: all matched, valid Demand and Supply OB setups.
Engine B: identical setups and execution, but Demand must be 7/7 as known
at the next-session entry. Supply is never subject to the 7/7 gate.

No displacement or liquidity-sweep requirement is imposed. The module uses
confirmed internal BOS/CHoCH events and the engine-linked internal order blocks.
All zone freshness decisions are recomputed from candles available before entry;
full-sample Forward* fields are deliberately ignored.

Execution defaults preserve the existing adapter's long-only-style risk model
but support both bullish and bearish BOS/CHoCH: next session open, OB boundary
stop with 0.2% buffer, 2R target, 30-bar maximum hold, 0.40% fee per side.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _empty():
    return {
        "trades": pd.DataFrame(),
        "equity": pd.DataFrame(),
        "summary": {"trade_count": 0},
        "diagnostics": {},
    }


def _date_series(values):
    return pd.to_datetime(values, utc=True, errors="coerce")


def _asof_demand_score(data, zone, entry_i):
    """Return causal 7/7 score as known immediately before entry candle."""
    formation_i = int(zone["_confirm_i"])
    proximal = float(zone["Proximal"])
    tests = 0
    pending_touch = False

    # Only completed candles strictly before the entry candle are considered.
    for k in range(formation_i + 1, int(entry_i)):
        candle = data.iloc[k]
        if pending_touch:
            if float(candle["Close"]) > proximal:
                tests += 1
                pending_touch = False
            continue
        if float(candle["Low"]) <= proximal:
            pending_touch = True

    freshness = 3.0 if tests == 0 else (1.5 if tests == 1 else 0.0)
    score = freshness + float(zone["Strength Score"]) + float(zone["Time at Base Score"])
    return {
        "tests_before_entry": tests,
        "pending_touch_before_entry": pending_touch,
        "freshness_score_at_entry": freshness,
        "core_score_at_entry": score,
        "qualified_7of7_at_entry": bool(score == 7.0),
    }


def _prepare_zone_records(data, zones):
    if zones is None or zones.empty:
        return []
    required = {
        "Zone Type", "Zone Date", "Proximal", "Distal",
        "Strength Score", "Time at Base Score",
    }
    if not required.issubset(zones.columns):
        return []
    z = zones.copy().reset_index(drop=False).rename(columns={"index": "_zone_id"})
    z["_zone_date"] = _date_series(z["Zone Date"])
    date_to_i = {_date: i for i, _date in enumerate(data["Date"])}
    records = []
    for _, row in z.iterrows():
        zi = date_to_i.get(row["_zone_date"])
        if zi is None or zi >= len(data):
            continue
        try:
            proximal, distal = float(row["Proximal"]), float(row["Distal"])
            strength, time_base = float(row["Strength Score"]), float(row["Time at Base Score"])
        except (TypeError, ValueError):
            continue
        if not np.isfinite([proximal, distal, strength, time_base]).all():
            continue
        item = row.to_dict()
        # The current zone builder checks the following candle to decide whether
        # a second exciting candle raises Strength from 1 to 2. When Strength=1,
        # that following candle must also be completed before the zone is known.
        # Move the causal confirmation forward one bar so an entry at that bar's
        # open cannot use its not-yet-known OHLC values.
        confirm_i = int(zi)
        if strength == 1.0 and confirm_i + 1 < len(data):
            confirm_i += 1
        item["_confirm_i"] = confirm_i
        item["_low"] = min(proximal, distal)
        item["_high"] = max(proximal, distal)
        records.append(item)
    return records


def _match_zone(ob, direction, zones, data, entry_i):
    """Match OB to nearest overlapping same-side zone, then score as-of-entry."""
    side = "Demand" if direction == "Bullish" else "Supply"
    low, high = sorted((float(ob["Low"]), float(ob["High"])))
    candidates = []
    for zone in zones:
        if zone["Zone Type"] != side or zone["_confirm_i"] >= entry_i:
            continue
        overlap = max(0.0, min(high, zone["_high"]) - max(low, zone["_low"]))
        if overlap > 0 or (low <= zone["_high"] and high >= zone["_low"]):
            candidates.append((overlap, zone))
    if not candidates:
        return None, None
    # Prefer greatest price overlap; deterministic tie-break by latest known zone.
    candidates.sort(key=lambda item: (item[0], item[1]["_confirm_i"]), reverse=True)
    matched = candidates[0][1]
    score = _asof_demand_score(data, matched, entry_i) if side == "Demand" else None
    return matched, score


def _prepare_setups(data, engine_result, zones):
    x = engine_result.get("ohlcv", pd.DataFrame()).copy()
    events = engine_result.get("internal_structure", pd.DataFrame()).copy()
    obs = engine_result.get("internal_order_blocks", pd.DataFrame()).copy()
    diag = {
        "validated_candles": int(len(x)),
        "bos_choch_events": 0,
        "events_without_next_entry_candle": 0,
        "events_without_linked_ob": 0,
        "events_without_matching_zone": 0,
        "matched_demand_setups": 0,
        "matched_supply_setups": 0,
        "demand_7of7_at_entry": 0,
        "demand_not_7of7_at_entry": 0,
    }
    if x.empty or events.empty or obs.empty:
        return x, [], diag, pd.DataFrame()

    x["Date"] = _date_series(x["Date"])
    x = x.sort_values("Date").drop_duplicates("Date", keep="last").reset_index(drop=True)
    date_to_i = {d: i for i, d in enumerate(x["Date"])}
    zrecords = _prepare_zone_records(x, zones)

    ev = events.loc[
        events["Structure"].isin(["BOS", "CHoCH"])
        & events["Direction"].isin(["Bullish", "Bearish"])
    ].copy()
    diag["bos_choch_events"] = int(len(ev))

    ob_required = {"Side", "Stream", "Break Date", "Low", "High", "Source Index"}
    if not ob_required.issubset(obs.columns):
        return x, [], diag, pd.DataFrame()
    obs = obs.loc[obs["Stream"].eq("Internal")].copy()
    ob_map = {}
    for _, ob in obs.iterrows():
        key = pd.to_datetime(ob["Break Date"], utc=True, errors="coerce")
        ob_map.setdefault(key, []).append(ob)

    setups, audit = [], []
    for _, event in ev.iterrows():
        signal_date = pd.to_datetime(event["Date"], utc=True, errors="coerce")
        si = date_to_i.get(signal_date)
        if si is None:
            continue
        entry_i = si + 1
        if entry_i >= len(x):
            diag["events_without_next_entry_candle"] += 1
            continue

        direction = str(event["Direction"])
        side = "Bullish OB" if direction == "Bullish" else "Bearish OB"
        candidates = ob_map.get(signal_date, [])
        candidates = [ob for ob in candidates if str(ob["Side"]) == side]
        if not candidates:
            diag["events_without_linked_ob"] += 1
            continue

        # The engine may emit more than one linked OB; evaluate each, do not
        # silently retain only the last candidate.
        for ob in candidates:
            matched, score = _match_zone(ob, direction, zrecords, x, entry_i)
            if matched is None:
                diag["events_without_matching_zone"] += 1
                continue
            is_demand = direction == "Bullish"
            if is_demand:
                diag["matched_demand_setups"] += 1
                if score["qualified_7of7_at_entry"]:
                    diag["demand_7of7_at_entry"] += 1
                else:
                    diag["demand_not_7of7_at_entry"] += 1
            else:
                diag["matched_supply_setups"] += 1

            setup = {
                "signal_i": si, "entry_i": entry_i,
                "direction": direction,
                "structure": str(event["Structure"]),
                "ob_low": float(ob["Low"]), "ob_high": float(ob["High"]),
                "ob_i": int(ob["Source Index"]),
                "zone_id": matched["_zone_id"],
                "zone_type": matched["Zone Type"],
                "zone_date": matched["Zone Date"],
                "zone_proximal": float(matched["Proximal"]),
                "zone_distal": float(matched["Distal"]),
                "demand_7of7_at_entry": bool(score["qualified_7of7_at_entry"]) if is_demand else None,
                "demand_score_at_entry": float(score["core_score_at_entry"]) if is_demand else None,
                "demand_freshness_at_entry": float(score["freshness_score_at_entry"]) if is_demand else None,
                "tests_before_entry": int(score["tests_before_entry"]) if is_demand else None,
            }
            setups.append(setup)
            audit.append({
                "Signal Date": signal_date,
                "Entry Date": x["Date"].iloc[entry_i],
                "Structure": setup["structure"],
                "Direction": direction,
                "OB Low": setup["ob_low"], "OB High": setup["ob_high"],
                "Matched Zone Type": setup["zone_type"],
                "Matched Zone Date": setup["zone_date"],
                "Demand Core Score at Entry": setup["demand_score_at_entry"],
                "Demand 7/7 at Entry": setup["demand_7of7_at_entry"],
                "Completed Tests Before Entry": setup["tests_before_entry"],
            })
    return x, setups, diag, pd.DataFrame(audit)


def _execute(data, setups, gate_demand_7of7, target_r, max_holding, fee_pct_per_side):
    trades, equity_rows = [], []
    equity, peak, next_free = 100.0, 100.0, -1
    skipped_gate = skipped_overlap = skipped_risk = 0
    fee = max(0.0, float(fee_pct_per_side)) * 2.0 / 100.0

    for setup in setups:
        if gate_demand_7of7 and setup["direction"] == "Bullish" and not setup["demand_7of7_at_entry"]:
            skipped_gate += 1
            continue
        entry_i = setup["entry_i"]
        if entry_i <= next_free:
            skipped_overlap += 1
            continue
        entry = float(data["Open"].iloc[entry_i])
        if setup["direction"] == "Bullish":
            stop = setup["ob_low"] * 0.998
            risk = entry - stop
            target = entry + float(target_r) * risk
        else:
            stop = setup["ob_high"] * 1.002
            risk = stop - entry
            target = entry - float(target_r) * risk
        if not np.isfinite([entry, stop, target, risk]).all() or risk <= 0:
            skipped_risk += 1
            continue

        last_i = min(len(data) - 1, entry_i + max(1, int(max_holding)) - 1)
        exit_i = exit_price = None
        reason = None
        for j in range(entry_i, last_i + 1):
            bar = data.iloc[j]
            op, hi, lo = float(bar["Open"]), float(bar["High"]), float(bar["Low"])
            if setup["direction"] == "Bullish":
                if op <= stop:
                    exit_i, exit_price, reason = j, op, "Gap below OB stop"
                    break
                if op >= target:
                    exit_i, exit_price, reason = j, target, "Target gap"
                    break
                hit_stop, hit_target = lo <= stop, hi >= target
            else:
                if op >= stop:
                    exit_i, exit_price, reason = j, op, "Gap above OB stop"
                    break
                if op <= target:
                    exit_i, exit_price, reason = j, target, "Target gap"
                    break
                hit_stop, hit_target = hi >= stop, lo <= target
            if hit_stop and hit_target:
                exit_i, exit_price, reason = j, stop, "Stop and target same candle (stop-first)"
                break
            if hit_stop:
                exit_i, exit_price, reason = j, stop, "OB stop"
                break
            if hit_target:
                exit_i, exit_price, reason = j, target, "R-multiple target"
                break
        if exit_i is None:
            exit_i, exit_price, reason = last_i, float(data["Close"].iloc[last_i]), "Max holding / end of data"

        gross = (exit_price / entry - 1.0) if setup["direction"] == "Bullish" else (entry / exit_price - 1.0)
        net = gross - fee
        r_mult = net / (risk / entry)
        equity *= 1.0 + 0.01 * r_mult
        peak = max(peak, equity)
        dd = (equity / peak - 1.0) * 100.0
        trades.append({
            "Signal Date": data["Date"].iloc[setup["signal_i"]],
            "Entry Date": data["Date"].iloc[entry_i],
            "Exit Date": data["Date"].iloc[exit_i],
            "Direction": setup["direction"],
            "Structure": setup["structure"],
            "Zone Type": setup["zone_type"],
            "Zone Date": setup["zone_date"],
            "Demand 7/7 at Entry": setup["demand_7of7_at_entry"],
            "Demand Score at Entry": setup["demand_score_at_entry"],
            "Entry": entry, "Stop": stop, "Target": target, "Exit": exit_price,
            "Gross Return %": gross * 100.0, "Net Return %": net * 100.0,
            "R Multiple": r_mult, "Exit Reason": reason,
            "Holding Candles": exit_i - entry_i + 1,
            "Equity After Trade": equity, "Drawdown %": dd,
        })
        equity_rows.append({"Date": data["Date"].iloc[exit_i], "Equity": equity, "Drawdown %": dd})
        next_free = exit_i

    td = pd.DataFrame(trades)
    if td.empty:
        summary = {"trade_count": 0, "win_rate_pct": None, "profit_factor": None,
                   "net_equity_return_pct": 0.0, "max_drawdown_pct": 0.0}
    else:
        wins = td.loc[td["Net Return %"] > 0, "R Multiple"].sum()
        losses = abs(td.loc[td["Net Return %"] <= 0, "R Multiple"].sum())
        summary = {
            "trade_count": int(len(td)),
            "win_rate_pct": float((td["Net Return %"] > 0).mean() * 100.0),
            "profit_factor": float(wins / losses) if losses > 0 else float("inf"),
            "net_equity_return_pct": float(equity - 100.0),
            "max_drawdown_pct": float(td["Drawdown %"].min()),
            "average_r": float(td["R Multiple"].mean()),
        }
    return {
        "trades": td, "equity": pd.DataFrame(equity_rows), "summary": summary,
        "diagnostics": {
            "setup_signals": int(len(setups)),
            "skipped_7of7_gate": int(skipped_gate),
            "skipped_open_position": int(skipped_overlap),
            "skipped_invalid_risk": int(skipped_risk),
        },
    }


def run_bos_choch_head_to_head(data, engine_result, zones, *, target_r=2.0,
                               max_holding=30, fee_pct_per_side=0.40):
    """Run identical BOS/CHoCH trades through all-zone and Demand-7/7 engines."""
    x, setups, diagnostics, audit = _prepare_setups(data, engine_result, zones)
    if x.empty:
        empty = _empty()
        empty["summary"]["warning"] = "No validated OHLCV data."
        return {"traditional": empty, "demand_7of7": empty,
                "diagnostics": diagnostics, "setup_audit": audit}

    common = {
        "target_r": target_r, "max_holding": max_holding,
        "fee_pct_per_side": fee_pct_per_side,
    }
    traditional = _execute(x, setups, gate_demand_7of7=False, **common)
    gated = _execute(x, setups, gate_demand_7of7=True, **common)
    diagnostics.update({
        "traditional_executed_trades": traditional["summary"]["trade_count"],
        "demand_7of7_executed_trades": gated["summary"]["trade_count"],
    })
    return {
        "traditional": traditional, "demand_7of7": gated,
        "diagnostics": diagnostics, "setup_audit": audit,
    }
