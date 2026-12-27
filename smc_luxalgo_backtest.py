"""Causal long-only backtest adapter for the LuxAlgo-inspired SMC engine.

Signals come only from the engine's confirmed internal BOS/CHoCH, its confirmed
swing-liquidity sweeps, and the engine-linked internal bullish OB. The optional
custom gate matches that OB to a previously confirmed 7/7 Demand zone by price
overlap. Future mitigation / forward-test fields are never used for decisions.
"""
import numpy as np
import pandas as pd


def _empty_result(reason="No qualifying causal SMC setups in this sample."):
    return {
        "trades": pd.DataFrame(),
        "equity": pd.DataFrame(),
        "zone_audit": pd.DataFrame(),
        "summary": {"trade_count": 0, "warning": reason},
        "signal_diagnostics": {
            "raw_setup_signals": 0, "filter_passed_signals": 0,
            "filter_rejected_signals": 0,
        },
    }


def _zone_matches_ob(signal_date, ob_low, ob_high, zones):
    """Return a prior/known 7/7 Demand zone overlapping the SMC OB."""
    if zones is None or zones.empty:
        return False, None
    required = {"Zone Type", "Zone Date", "Proximal", "Distal", "Core Qualification"}
    if not required.issubset(zones.columns):
        return False, None
    known = zones.loc[
        zones["Zone Type"].eq("Demand")
        & zones["Core Qualification"].eq("7/7 Qualified")
        & (pd.to_datetime(zones["Zone Date"], utc=True, errors="coerce") <= signal_date)
    ]
    for idx, zone in known.iterrows():
        z_low = min(float(zone["Proximal"]), float(zone["Distal"]))
        z_high = max(float(zone["Proximal"]), float(zone["Distal"]))
        if max(z_low, float(ob_low)) <= min(z_high, float(ob_high)):
            return True, idx
    return False, None


def _prepare_signals(data, engine_result, zones, sweep_window=10,
                     displacement_multiple=1.25):
    x = engine_result.get("ohlcv", pd.DataFrame()).copy()
    internal = engine_result.get("internal_structure", pd.DataFrame())
    obs = engine_result.get("internal_order_blocks", pd.DataFrame())
    sweeps = engine_result.get("liquidity_sweeps", pd.DataFrame())
    if x.empty or internal.empty or obs.empty or sweeps.empty:
        return x, [], pd.DataFrame()

    x = x.reset_index(drop=True)
    x["Range"] = x["High"] - x["Low"]
    x["Body"] = (x["Close"] - x["Open"]).abs()
    avg_range = x["Range"].rolling(20, min_periods=10).mean()
    sweep_rows = sweeps.loc[sweeps["Type"].eq("Bullish Liquidity Sweep")]
    sweep_by_date = {
        pd.Timestamp(row["Date"]): i
        for i, row in sweep_rows.iterrows()
    }
    date_to_index = {pd.Timestamp(d): i for i, d in enumerate(x["Date"])}
    bullish_obs = obs.loc[
        obs["Side"].eq("Bullish OB") & obs["Stream"].eq("Internal")
    ].copy()
    ob_by_break = {}
    for _, ob in bullish_obs.iterrows():
        ob_by_break.setdefault(pd.Timestamp(ob["Break Date"]), []).append(ob)

    signals = []
    audit_rows = []
    internal_events = internal.loc[
        internal["Structure"].isin(["BOS", "CHoCH"])
        & internal["Direction"].eq("Bullish")
    ]
    for _, event in internal_events.iterrows():
        signal_date = pd.Timestamp(event["Date"])
        i = date_to_index.get(signal_date)
        if i is None or i >= len(x) - 1:
            continue
        row = x.iloc[i]
        candle_range = float(row["Range"])
        body_ratio = float(row["Body"] / candle_range) if candle_range > 0 else 0.0
        displacement = (
            row["Close"] > row["Open"]
            and pd.notna(avg_range.iloc[i])
            and candle_range >= float(displacement_multiple) * float(avg_range.iloc[i])
            and body_ratio >= 0.55
        )
        if not displacement:
            continue

        recent_sweeps = [
            (sdate, sidx) for sdate, sidx in sweep_by_date.items()
            if 0 <= i - date_to_index.get(sdate, -10**9) <= int(sweep_window)
        ]
        if not recent_sweeps:
            continue
        sweep_date, _ = max(recent_sweeps, key=lambda item: item[1])
        candidates = ob_by_break.get(signal_date, [])
        if not candidates:
            continue
        ob = candidates[-1]
        ob_low, ob_high = float(ob["Low"]), float(ob["High"])
        passed, zone_idx = _zone_matches_ob(signal_date, ob_low, ob_high, zones)
        signals.append({
            "signal_i": i, "ob_i": int(ob["Source Index"]),
            "ob_low": ob_low, "ob_high": ob_high,
            "sweep_date": sweep_date,
            "structure": str(event["Structure"]),
            "zone_pass": bool(passed), "zone_index": zone_idx,
        })
        audit_rows.append({
            "Signal Date": signal_date,
            "Structure Event": str(event["Structure"]),
            "Liquidity Sweep Date": sweep_date,
            "OB Date": pd.Timestamp(ob["Date"]),
            "OB Low": ob_low, "OB High": ob_high,
            "7/7 Demand Overlap": bool(passed),
            "Matched Demand Zone Index": zone_idx,
        })
    return x, signals, pd.DataFrame(audit_rows)


def _execute(data, signals, target_r=2.0, max_holding=30, fee_pct_per_side=0.40,
             require_7of7=False):
    if data.empty or not signals:
        out = _empty_result()
        out["signal_diagnostics"] = {
            "raw_setup_signals": int(len(signals)),
            "filter_passed_signals": 0,
            "filter_rejected_signals": int(len(signals)) if require_7of7 else 0,
        }
        return out

    trades, equity_rows = [], []
    equity, peak, next_free = 100.0, 100.0, -1
    fee = max(0.0, float(fee_pct_per_side)) * 2.0 / 100.0
    passed_count = rejected_count = 0

    for signal in signals:
        if require_7of7 and not signal["zone_pass"]:
            rejected_count += 1
            continue
        passed_count += 1
        si = int(signal["signal_i"])
        entry_i = si + 1
        if entry_i >= len(data) or entry_i <= next_free:
            continue
        entry = float(data["Open"].iloc[entry_i])
        stop = float(signal["ob_low"]) * 0.998
        risk = entry - stop
        if not np.isfinite(entry) or risk <= 0:
            continue
        target = entry + float(target_r) * risk
        last_i = min(len(data) - 1, entry_i + max(1, int(max_holding)) - 1)
        exit_i = None
        exit_price = None
        reason = None

        for j in range(entry_i, last_i + 1):
            bar = data.iloc[j]
            if float(bar["Open"]) <= stop:
                exit_i, exit_price, reason = j, float(bar["Open"]), "Gap below OB stop"
                break
            if float(bar["Open"]) >= target:
                exit_i, exit_price, reason = j, target, "Target gap"
                break
            hit_stop = float(bar["Low"]) <= stop
            hit_target = float(bar["High"]) >= target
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

        gross = exit_price / entry - 1.0
        net = gross - fee
        r_mult = net / (risk / entry)
        equity *= 1.0 + 0.01 * r_mult
        peak = max(peak, equity)
        drawdown = (equity / peak - 1.0) * 100.0
        trades.append({
            "Signal Date": data["Date"].iloc[si],
            "Entry Date": data["Date"].iloc[entry_i],
            "Exit Date": data["Date"].iloc[exit_i],
            "Entry": entry, "Exit": exit_price, "Stop": stop, "Target": target,
            "Gross Return %": gross * 100.0, "Net Return %": net * 100.0,
            "R Multiple": r_mult, "Exit Reason": reason,
            "Holding Candles": exit_i - entry_i + 1,
            "Liquidity Sweep Date": signal["sweep_date"],
            "OB Date": data["Date"].iloc[int(signal["ob_i"])],
            "Structure Event": signal["structure"],
            "Matched 7/7 Demand": bool(signal["zone_pass"]),
            "Equity After Trade": equity, "Drawdown %": drawdown,
        })
        equity_rows.append({"Date": data["Date"].iloc[exit_i], "Equity": equity, "Drawdown %": drawdown})
        next_free = exit_i

    td = pd.DataFrame(trades)
    if td.empty:
        summary = {"trade_count": 0, "warning": "No executable setups after filters and risk checks."}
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
            "average_holding_candles": float(td["Holding Candles"].mean()),
            "fee_pct_per_side": float(fee_pct_per_side),
            "entry_model": "Next session open after confirmed internal BOS/CHoCH",
            "warning": "Long-only causal SMC adapter; fixed 1% equity risk, OHLC fills, stop-first same-candle assumption. No short trades, circuit-lock/queue model, slippage, or intraday path modelling.",
        }
    return {
        "trades": td,
        "equity": pd.DataFrame(equity_rows),
        "summary": summary,
        "signal_diagnostics": {
            "raw_setup_signals": int(len(signals)),
            "filter_passed_signals": int(passed_count),
            "filter_rejected_signals": int(rejected_count),
        },
    }


def run_luxalgo_smc_backtest(data, engine_result, zones, sweep_window=10,
                             displacement_multiple=1.25, target_r=2.0,
                             max_holding=30, fee_pct_per_side=0.40):
    """Return side-by-side all-setups baseline and 7/7-Demand-gated results."""
    x, signals, audit = _prepare_signals(
        data, engine_result, zones, sweep_window, displacement_multiple
    )
    if x.empty:
        empty = _empty_result("No validated OHLCV data from the SMC engine.")
        return {"baseline": empty, "gated": empty, "zone_audit": audit}
    common = {
        "target_r": target_r, "max_holding": max_holding,
        "fee_pct_per_side": fee_pct_per_side,
    }
    baseline = _execute(x, signals, require_7of7=False, **common)
    gated = _execute(x, signals, require_7of7=True, **common)
    return {"baseline": baseline, "gated": gated, "zone_audit": audit}
