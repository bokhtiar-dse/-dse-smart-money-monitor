"""Causal Standard-SMC diagnostic core for DSE OHLCV data.

All structure events are emitted at the candle close where the break is confirmed.
EQH/EQL tolerances and rolling dealing ranges remain experimental parameters.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

COLS = ["Date", "Open", "High", "Low", "Close", "Volume"]


def prepare_ohlcv(data):
    if data is None or data.empty or not set(COLS).issubset(data.columns):
        return pd.DataFrame(columns=COLS)
    x = data[COLS].copy()
    x["Date"] = pd.to_datetime(x["Date"], errors="coerce", utc=True)
    for col in COLS[1:]:
        x[col] = pd.to_numeric(x[col], errors="coerce")
    x = x.dropna(subset=COLS).sort_values("Date").drop_duplicates("Date", keep="last")
    p = x[["Open", "High", "Low", "Close"]]
    valid = (
        p.gt(0).all(axis=1)
        & x.Volume.ge(0)
        & x.High.ge(p[["Open", "Low", "Close"]].max(axis=1))
        & x.Low.le(p[["Open", "High", "Close"]].min(axis=1))
    )
    return x.loc[valid].reset_index(drop=True)


def confirmed_structure(data, left=3, right=3):
    """Confirm pivots after right bars; emit a break once on a close-through."""
    x = prepare_ohlcv(data)
    columns = ["Date", "Swing High", "Swing Low", "BOS", "CHoCH",
               "Structure Break", "Trend", "Broken Level", "Break Direction"]
    if x.empty:
        return pd.DataFrame(columns=columns)

    left, right = max(1, int(left)), max(1, int(right))
    last_hi = last_lo = np.nan
    hi_broken = lo_broken = False
    trend = 0
    rows = []

    for i in range(len(x)):
        pivot = i - right
        if pivot >= left:
            high_window = x.High.iloc[pivot-left:pivot+right+1]
            low_window = x.Low.iloc[pivot-left:pivot+right+1]
            if x.High.iloc[pivot] == high_window.max() and (high_window == x.High.iloc[pivot]).sum() == 1:
                last_hi = float(x.High.iloc[pivot])
                hi_broken = False
            if x.Low.iloc[pivot] == low_window.min() and (low_window == x.Low.iloc[pivot]).sum() == 1:
                last_lo = float(x.Low.iloc[pivot])
                lo_broken = False

        close = float(x.Close.iloc[i])
        previous_close = float(x.Close.iloc[i-1]) if i else np.nan
        bos = choch = structure_break = False
        broken_level = np.nan
        direction = None

        # A break must occur on this candle's close, not merely remain beyond a level.
        if (np.isfinite(last_hi) and not hi_broken and close > last_hi
                and (not np.isfinite(previous_close) or previous_close <= last_hi)):
            structure_break = True
            choch = trend < 0
            bos = not choch
            broken_level, direction = last_hi, "Bullish"
            hi_broken, trend = True, 1
        elif (np.isfinite(last_lo) and not lo_broken and close < last_lo
                and (not np.isfinite(previous_close) or previous_close >= last_lo)):
            structure_break = True
            choch = trend > 0
            bos = not choch
            broken_level, direction = last_lo, "Bearish"
            lo_broken, trend = True, -1

        rows.append({
            "Date": x.Date.iloc[i], "Swing High": last_hi, "Swing Low": last_lo,
            "BOS": bos, "CHoCH": choch, "Structure Break": structure_break,
            "Trend": trend, "Broken Level": broken_level, "Break Direction": direction,
        })
    return pd.DataFrame(rows, columns=columns)


def fair_value_gaps(data):
    x = prepare_ohlcv(data)
    out = []
    for i in range(2, len(x)):
        if float(x.Low.iloc[i]) > float(x.High.iloc[i-2]):
            out.append({"Date": x.Date.iloc[i], "Side": "Bullish",
                        "Start": float(x.High.iloc[i-2]), "End": float(x.Low.iloc[i]),
                        "Gap Size": float(x.Low.iloc[i] - x.High.iloc[i-2]),
                        "Start Candle": x.Date.iloc[i-2], "End Candle": x.Date.iloc[i]})
        if float(x.High.iloc[i]) < float(x.Low.iloc[i-2]):
            out.append({"Date": x.Date.iloc[i], "Side": "Bearish",
                        "Start": float(x.High.iloc[i]), "End": float(x.Low.iloc[i-2]),
                        "Gap Size": float(x.Low.iloc[i-2] - x.High.iloc[i]),
                        "Start Candle": x.Date.iloc[i-2], "End Candle": x.Date.iloc[i]})
    return pd.DataFrame(out)


def liquidity_pools(data, lookback=20, tolerance_pct=0.15):
    """Find actual groups of at least two nearby highs/lows; experimental tolerance."""
    x = prepare_ohlcv(data)
    out = []
    lb = max(3, int(lookback))
    tol = max(0.0, float(tolerance_pct)) / 100.0
    for i in range(lb, len(x)):
        prior = x.iloc[i-lb:i]
        for side, series in (("EQH", prior.High), ("EQL", prior.Low)):
            values = series.astype(float).to_numpy()
            emitted_centres = []
            for anchor in np.sort(np.unique(values)):
                threshold = max(abs(float(anchor)) * tol, 1e-12)
                hits = values[np.abs(values - anchor) <= threshold]
                if len(hits) < 2:
                    continue
                centre = float(np.mean(hits))
                if any(abs(centre - old) <= max(abs(old) * tol, 1e-12) for old in emitted_centres):
                    continue
                emitted_centres.append(centre)
                out.append({
                    "Date": x.Date.iloc[i], "Type": side, "Level": centre,
                    "Touches": int(len(hits)), "Window Start": x.Date.iloc[i-lb],
                })
    result = pd.DataFrame(out)
    if result.empty:
        return pd.DataFrame(columns=["Date", "Type", "Level", "Touches", "Window Start"])
    return result.drop_duplicates(["Date", "Type", "Level"]).reset_index(drop=True)


def order_blocks(data, structure=None, lookback=12):
    """Last opposite-colour candle before a confirmed directional structure break."""
    x = prepare_ohlcv(data)
    s = structure if structure is not None else confirmed_structure(x)
    out = []
    lb = max(1, int(lookback))
    for i, row in s.iterrows():
        if i >= len(x) or not (bool(row.get("BOS", False)) or bool(row.get("CHoCH", False))):
            continue
        direction = row.get("Break Direction")
        if direction not in ("Bullish", "Bearish"):
            level = row.get("Broken Level", np.nan)
            direction = "Bullish" if pd.notna(level) and float(x.Close.iloc[i]) > float(level) else "Bearish"
        bullish = direction == "Bullish"
        start = max(0, i-lb)
        candidates = []
        for j in range(start, i):
            is_bearish = float(x.Close.iloc[j]) < float(x.Open.iloc[j])
            is_bullish = float(x.Close.iloc[j]) > float(x.Open.iloc[j])
            if (bullish and is_bearish) or ((not bullish) and is_bullish):
                candidates.append(j)
        if candidates:
            j = candidates[-1]
            out.append({
                "Break Date": x.Date.iloc[i], "Date": x.Date.iloc[j],
                "Side": "Bullish OB" if bullish else "Bearish OB",
                "High": float(x.High.iloc[j]), "Low": float(x.Low.iloc[j]),
                "Break Type": "CHoCH" if bool(row.get("CHoCH", False)) else "BOS",
                "Break Direction": direction,
            })
    return pd.DataFrame(out)


def premium_discount(data, lookback=50):
    """Rolling dealing range using completed candles only."""
    x = prepare_ohlcv(data)
    if x.empty:
        return {"Range High": None, "Range Low": None, "Equilibrium": None,
                "Location": "Insufficient Data"}
    window = x.tail(max(2, int(lookback)))
    high, low = float(window.High.max()), float(window.Low.min())
    equilibrium = (high + low) / 2
    close = float(x.Close.iloc[-1])
    return {
        "Range High": high, "Range Low": low, "Equilibrium": equilibrium,
        "Location": "Premium" if close > equilibrium else ("Discount" if close < equilibrium else "Equilibrium"),
        "As Of": x.Date.iloc[-1],
    }



def _is_base_candle(row):
    body = abs(float(row.Close) - float(row.Open))
    upper = float(row.High) - max(float(row.Open), float(row.Close))
    lower = min(float(row.Open), float(row.Close)) - float(row.Low)
    return body < (upper + lower)


def _is_exciting_candle(row):
    candle_range = float(row.High) - float(row.Low)
    body = abs(float(row.Close) - float(row.Open))
    return candle_range > 0 and body > candle_range / 2


def identify_supply_demand_zones(data):
    """Identify DBR/RBR demand and RBD/DBD supply candidates and test lifecycle.

    Zone creation is causal: only a completed leg-in, base and leg-out are used.
    Test state is evaluated from candles after the leg-out through the dataset end.
    """
    x = prepare_ohlcv(data)
    columns = [
        "Zone Type", "Pattern", "Base Start", "Base End", "Leg-in Date",
        "Leg-out Date", "Zone Date", "Base Candle Count", "Proximal",
        "Distal", "Leg-out Price Achievement", "Test Count",
        "Test Status", "Last Test Date", "Lifecycle Status", "Invalidation Date",
        "Invalidation Reason", "Freshness Score", "Strength Score",
        "Time at Base Score", "Core Score", "Core Qualification", "Forward Test Count", "Forward Freshness Score", "Forward Core Score",
        "Forward Core Qualification", "Forward Max Favorable Move %", "Forward Max Adverse Move %",
    ]
    if len(x) < 3:
        return pd.DataFrame(columns=columns)

    zones = []
    i = 1
    while i < len(x) - 1:
        if not _is_base_candle(x.iloc[i]):
            i += 1
            continue

        base_start = i
        base_end = i
        while base_end + 1 < len(x) - 1 and _is_base_candle(x.iloc[base_end + 1]):
            base_end += 1
        base_count = base_end - base_start + 1
        leg_in_idx = base_start - 1
        leg_out_idx = base_end + 1

        leg_in = x.iloc[leg_in_idx]
        leg_out = x.iloc[leg_out_idx]
        base = x.iloc[base_start:base_end + 1]
        if not _is_exciting_candle(leg_out):
            i = base_end + 1
            continue

        leg_in_up = float(leg_in.Close) > float(leg_in.Open)
        leg_in_down = float(leg_in.Close) < float(leg_in.Open)
        leg_out_up = float(leg_out.Close) > float(leg_out.Open)
        leg_out_down = float(leg_out.Close) < float(leg_out.Open)
        base_high = float(base.High.max())
        base_low = float(base.Low.min())

        zone_type = pattern = None
        if leg_out_up and float(leg_out.Close) > base_high and (leg_in_down or leg_in_up):
            zone_type = "Demand"
            pattern = "DBR" if leg_in_down else "RBR"
            proximal = float(base[["Open", "Close"]].max(axis=1).max())
            distal = base_low
        elif leg_out_down and float(leg_out.Close) < base_low and (leg_in_up or leg_in_down):
            zone_type = "Supply"
            pattern = "RBD" if leg_in_up else "DBD"
            proximal = float(base[["Open", "Close"]].min(axis=1).min())
            distal = float(base.High.max())

        if zone_type is None:
            i = base_end + 1
            continue

        # Score at formation uses only candles available at confirmation.
        # A gap-out is a leg-out candle opening beyond the complete base range.
        freshness_score = 3
        gap_out = (
            (zone_type == "Demand" and float(leg_out.Open) > base_high)
            or (zone_type == "Supply" and float(leg_out.Open) < base_low)
        )
        strength_score = 2 if gap_out else 1
        next_idx = leg_out_idx + 1
        if not gap_out and next_idx < len(x):
            next_candle = x.iloc[next_idx]
            same_direction = (
                (zone_type == "Demand" and float(next_candle.Close) > float(next_candle.Open))
                or (zone_type == "Supply" and float(next_candle.Close) < float(next_candle.Open))
            )
            if same_direction and _is_exciting_candle(next_candle):
                strength_score = 2
        time_at_base_score = 2 if base_count <= 3 else (1 if base_count <= 5 else 0)
        core_score = freshness_score + strength_score + time_at_base_score
        core_qualification = "7/7 Qualified" if core_score == 7 else "Not 7/7"
        zone_confirm_idx = next_idx if strength_score == 2 else leg_out_idx

        # Standard close-based SMC invalidation: a close beyond the distal
        # boundary invalidates the zone; a wick alone does not.
        invalidation_idx = None
        invalidation_reason = None
        for k in range(zone_confirm_idx + 1, len(x)):
            candle = x.iloc[k]
            if zone_type == "Demand" and float(candle.Close) < distal:
                invalidation_idx = k
                invalidation_reason = "Close below Distal"
                break
            if zone_type == "Supply" and float(candle.Close) > distal:
                invalidation_idx = k
                invalidation_reason = "Close above Distal"
                break

        lifecycle_status = "Invalidated" if invalidation_idx is not None else "Active"
        invalidation_date = x.Date.iloc[invalidation_idx] if invalidation_idx is not None else None

        # Count completed tests only while the zone remains valid. Merely
        # entering the zone is not a completed test.
        test_count = 0
        pending_touch = False
        last_test_date = None
        lifecycle_end = invalidation_idx if invalidation_idx is not None else len(x)
        for k in range(zone_confirm_idx + 1, lifecycle_end):
            candle = x.iloc[k]
            if zone_type == "Demand":
                if pending_touch:
                    if float(candle.Close) > proximal:
                        test_count += 1
                        pending_touch = False
                        last_test_date = candle.Date
                    continue
                if float(candle.Low) <= proximal:
                    pending_touch = True
            else:
                if pending_touch:
                    if float(candle.Close) < proximal:
                        test_count += 1
                        pending_touch = False
                        last_test_date = candle.Date
                    continue
                if float(candle.High) >= proximal:
                    pending_touch = True

        if test_count == 0 and pending_touch:
            test_status = "Pending Test"
        elif test_count == 0:
            test_status = "Fresh"
        elif test_count == 1:
            test_status = "Tested Once"
        else:
            test_status = "Repeatedly Tested"

        forward_freshness_score = 3 if test_count == 0 else (1.5 if test_count == 1 else 0)
        forward_core_score = forward_freshness_score + strength_score + time_at_base_score
        forward_core_qualification = "7/7 Qualified" if forward_core_score == 7 else "Not 7/7"

        forward = x.iloc[zone_confirm_idx + 1:]
        if forward.empty:
            forward_favorable_pct = None
            forward_adverse_pct = None
        elif zone_type == "Demand":
            forward_favorable_pct = max(0.0, (float(forward.High.max()) - proximal) / abs(proximal) * 100.0)
            forward_adverse_pct = max(0.0, (proximal - float(forward.Low.min())) / abs(proximal) * 100.0)
        else:
            forward_favorable_pct = max(0.0, (proximal - float(forward.Low.min())) / abs(proximal) * 100.0)
            forward_adverse_pct = max(0.0, (float(forward.High.max()) - proximal) / abs(proximal) * 100.0)

        zones.append({
            "Zone Type": zone_type,
            "Pattern": pattern,
            "Base Start": x.Date.iloc[base_start],
            "Base End": x.Date.iloc[base_end],
            "Leg-in Date": leg_in.Date,
            "Leg-out Date": x.Date.iloc[zone_confirm_idx],
            "Zone Date": x.Date.iloc[zone_confirm_idx],
            "Base Candle Count": base_count,
            "Proximal": proximal,
            "Distal": distal,
            "Leg-out Price Achievement": "Close beyond base range",
            "Test Count": test_count,
            "Test Status": test_status,
            "Last Test Date": last_test_date,
            "Lifecycle Status": lifecycle_status,
            "Invalidation Date": invalidation_date,
            "Invalidation Reason": invalidation_reason,
            "Freshness Score": freshness_score,
            "Strength Score": strength_score,
            "Time at Base Score": time_at_base_score,
            "Core Score": core_score,
            "Core Qualification": core_qualification,
            "Forward Test Count": test_count,
            "Forward Freshness Score": forward_freshness_score,
            "Forward Core Score": forward_core_score,
            "Forward Core Qualification": forward_core_qualification,
            "Forward Max Favorable Move %": forward_favorable_pct,
            "Forward Max Adverse Move %": forward_adverse_pct,
        })
        i = base_end + 1

    return pd.DataFrame(zones, columns=columns)

def run_standard_smc_core(data, *, pivot_left=3, pivot_right=3,
                          liquidity_lookback=20, equal_level_tolerance_pct=0.15,
                          ob_lookback=12, dealing_range_lookback=50):
    x = prepare_ohlcv(data)
    structure = confirmed_structure(x, pivot_left, pivot_right)
    return {
        "ohlcv": x, "structure": structure, "fvg": fair_value_gaps(x),
        "liquidity": liquidity_pools(x, liquidity_lookback, equal_level_tolerance_pct),
        "order_blocks": order_blocks(x, structure, ob_lookback),
        "supply_demand_zones": identify_supply_demand_zones(x),
        "premium_discount": premium_discount(x, dealing_range_lookback),
        "core_status": "EXECUTED",
        "experimental_assumptions": {
            "equal_level_tolerance_pct": float(equal_level_tolerance_pct),
            "liquidity_lookback": int(liquidity_lookback),
            "note": "EQH/EQL tolerance and rolling dealing-range window are experimental diagnostics, not approved Rule Book thresholds.",
        },
    }
