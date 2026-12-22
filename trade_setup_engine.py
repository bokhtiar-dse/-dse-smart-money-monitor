"""Standalone SMC trade setup confirmation engine."""
from __future__ import annotations
import numpy as np
import pandas as pd
from adaptive_smc_rules import get_lookbacks, filter_events_by_candles

REQUIRED = ["Date", "Open", "High", "Low", "Close", "Volume"]

def _normalise_ohlcv(data):
    if data is None or data.empty:
        return pd.DataFrame(columns=REQUIRED)
    missing = [c for c in REQUIRED if c not in data.columns]
    if missing:
        raise ValueError("Missing OHLCV columns: " + ", ".join(missing))
    x = data[REQUIRED].copy()
    x["Date"] = pd.to_datetime(x["Date"], errors="coerce", utc=True)
    for col in REQUIRED[1:]:
        x[col] = pd.to_numeric(x[col], errors="coerce")
    x = x.dropna(subset=REQUIRED).sort_values("Date").drop_duplicates("Date", keep="last")
    valid = ((x.Open > 0) & (x.High > 0) & (x.Low > 0) & (x.Close > 0) & (x.Volume >= 0) &
             (x.High >= x[["Open", "Close", "Low"]].max(axis=1)) &
             (x.Low <= x[["Open", "Close", "High"]].min(axis=1)))
    return x.loc[valid].reset_index(drop=True)

def _atr(x, period=14):
    previous = x.Close.shift(1)
    tr = pd.concat([x.High-x.Low, (x.High-previous).abs(), (x.Low-previous).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1/period, adjust=False).mean()

def evaluate_trade_setup(
    symbol,
    data,
    order_blocks=None,
    structure_events=None,
    liquidity_sweeps=None,
    displacement=None,
    mtf_results=None,
    confluence=None,
    data_as_of=None,
    max_data_age_days=5,
):
    """Conservative, confirmation-based SMC setup evaluator.

    A setup is only emitted when price has interacted with an active OB,
    the latest candle shows directional rejection, a recent matching
    structure event exists, and the calculated reward/risk is at least 2.
    This is a rule-based screen, not a prediction or execution instruction.
    """
    x = _normalise_ohlcv(data)
    result = {
        "symbol": str(symbol).upper(),
        "signal": "INSUFFICIENT_DATA",
        "direction": "None",
        "score": 0,
        "last_close": np.nan,
        "data_date": None,
        "data_age_days": None,
        "entry": np.nan,
        "stop_loss": np.nan,
        "target_1": np.nan,
        "risk_reward": np.nan,
        "zone_low": np.nan,
        "zone_high": np.nan,
        "zone_status": "None",
        "checks": [],
        "warnings": [],
    }
    if len(x) < 60:
        result["warnings"].append("At least 60 valid daily candles are required.")
        return result

    last = x.iloc[-1]
    previous = x.iloc[-2]
    close = float(last.Close)
    high = float(last.High)
    low = float(last.Low)
    open_price = float(last.Open)
    body = abs(close - open_price)
    lower_wick = min(open_price, close) - low
    upper_wick = high - max(open_price, close)
    atr = float(_atr(x, 14).iloc[-1])
    as_of = pd.Timestamp(data_as_of) if data_as_of is not None else pd.Timestamp.now(tz="UTC")
    if as_of.tzinfo is None:
        as_of = as_of.tz_localize("UTC")
    age = max(0, int((as_of.normalize() - last.Date.normalize()).days))
    result.update({
        "last_close": close,
        "data_date": last.Date.date().isoformat(),
        "data_age_days": age,
    })
    if not np.isfinite(atr) or atr <= 0:
        result["warnings"].append("ATR unavailable; risk levels cannot be calculated.")
        return result
    if age > max_data_age_days:
        result["signal"] = "WAIT_DATA"
        result["warnings"].append(f"Latest candle is {age} calendar days old; entries are blocked.")
        return result

    obs = order_blocks.copy() if isinstance(order_blocks, pd.DataFrame) else pd.DataFrame()
    if not obs.empty:
        required = {"Direction", "Zone Low", "Zone High", "Status"}
        if not required.issubset(obs.columns):
            obs = pd.DataFrame()
        else:
            obs = obs[obs["Status"].isin(["Fresh", "Mitigated"])].copy()
            obs["Zone Low"] = pd.to_numeric(obs["Zone Low"], errors="coerce")
            obs["Zone High"] = pd.to_numeric(obs["Zone High"], errors="coerce")
            obs = obs.dropna(subset=["Zone Low", "Zone High"])
            obs = obs[(obs["Zone Low"] > 0) & (obs["Zone High"] > obs["Zone Low"])]

    # Daily execution uses trading-candle windows, not calendar-day windows.
    lookbacks = get_lookbacks("Daily")
    events = structure_events.copy() if isinstance(structure_events, pd.DataFrame) else pd.DataFrame()
    recent_events = filter_events_by_candles(events, x, lookbacks["structure"])
    if not recent_events.empty and "Event Type" in recent_events.columns:
        recent_events = recent_events[recent_events["Event Type"].astype(str).str.upper().isin(["BOS", "CHOCH", "MSS"])]

    sweeps = liquidity_sweeps.copy() if isinstance(liquidity_sweeps, pd.DataFrame) else pd.DataFrame()
    recent_sweeps = filter_events_by_candles(sweeps, x, lookbacks["sweep"])

    disp = displacement.copy() if isinstance(displacement, pd.DataFrame) else pd.DataFrame()
    recent_disp = filter_events_by_candles(disp, x, lookbacks["displacement"])

    mtf = mtf_results or {}
    trend_map = {
        str(tf): str(info.get("Trend", "Unavailable"))
        for tf, info in mtf.items() if isinstance(info, dict)
    }
    daily_trend = trend_map.get("Daily", "Unavailable")
    weekly_trend = trend_map.get("Weekly", "Unavailable")
    monthly_trend = trend_map.get("Monthly", "Unavailable")

    def evaluate_direction(direction):
        bullish = direction == "Bullish"
        direction_events = recent_events[recent_events["Direction"].astype(str).str.lower() == direction.lower()] if not recent_events.empty else pd.DataFrame()
        direction_sweeps = recent_sweeps[recent_sweeps["Direction"].astype(str).str.lower() == direction.lower()] if not recent_sweeps.empty else pd.DataFrame()
        direction_disp = recent_disp[recent_disp["Direction"].astype(str).str.lower() == direction.lower()] if not recent_disp.empty else pd.DataFrame()

        if obs.empty:
            candidates = pd.DataFrame()
        else:
            candidates = obs[obs["Direction"].astype(str).str.lower() == direction.lower()].copy()
            if bullish:
                candidates = candidates[candidates["Zone Low"] <= high]
            else:
                candidates = candidates[candidates["Zone High"] >= low]

        best_zone = None
        best_zone_score = -1
        for _, zone in candidates.iterrows():
            zlow, zhigh = float(zone["Zone Low"]), float(zone["Zone High"])
            touched = low <= zhigh and high >= zlow
            if not touched:
                continue
            # Rejection candle must close in the directional half of the zone
            # and show a wick rejecting the zone.
            midpoint = (zlow + zhigh) / 2
            if bullish:
                reaction = close > open_price and close >= midpoint and lower_wick >= max(body * 0.5, atr * 0.05)
            else:
                reaction = close < open_price and close <= midpoint and upper_wick >= max(body * 0.5, atr * 0.05)
            if not reaction:
                continue
            quality = float(zone.get("Zone Score", 0) or 0)
            if str(zone.get("Status", "")) == "Mitigated":
                quality -= 5
            if quality > best_zone_score:
                best_zone, best_zone_score = zone, quality

        zone_ok = best_zone is not None
        structure_ok = not direction_events.empty
        sweep_ok = not direction_sweeps.empty
        displacement_ok = not direction_disp.empty
        mtf_support = sum(1 for trend in (daily_trend, weekly_trend, monthly_trend) if trend == direction)
        mtf_conflict = sum(1 for trend in (daily_trend, weekly_trend, monthly_trend) if trend in ("Bullish", "Bearish") and trend != direction)
        confluence_score = 0
        if isinstance(confluence, dict):
            confluence_score = int(confluence.get("Bullish Score" if bullish else "Bearish Score", 0) or 0)

        score = 0
        checks = []
        if zone_ok:
            score += 25
            checks.append("Active Order Block touched with directional rejection")
        else:
            checks.append("No qualifying Order Block rejection on latest candle")
        if structure_ok:
            score += 25
            checks.append("Recent matching BOS / CHoCH / MSS")
        else:
            checks.append("No recent matching structure confirmation")
        if sweep_ok:
            score += 15
            latest_sweep_date = direction_sweeps["Date"].max() if sweep_ok else None
            sweep_age = int((len(x) - 1) - x.index[x["Date"] <= latest_sweep_date].max()) if sweep_ok and pd.notna(latest_sweep_date) else None
            checks.append(f"Recent matching liquidity sweep: {pd.Timestamp(latest_sweep_date).date()} ({sweep_age} candles ago)")
        if displacement_ok:
            score += 10
            latest_disp_date = direction_disp["Date"].max() if displacement_ok else None
            disp_age = int((len(x) - 1) - x.index[x["Date"] <= latest_disp_date].max()) if displacement_ok and pd.notna(latest_disp_date) else None
            checks.append(f"Recent matching displacement: {pd.Timestamp(latest_disp_date).date()} ({disp_age} candles ago)")
        score += min(15, mtf_support * 5)
        if mtf_support:
            checks.append(f"{mtf_support}/3 timeframes support {direction.lower()} direction")
        if mtf_conflict:
            checks.append(f"{mtf_conflict}/3 timeframes conflict with {direction.lower()} direction")
        score += min(10, max(0, confluence_score) // 10)

        entry = close
        if bullish:
            stop = float(best_zone["Zone Low"]) - 0.5 * atr if zone_ok else close - 1.5 * atr
            risk = entry - stop
            opposite = obs[(obs["Direction"].astype(str).str.lower() == "bearish") & (obs["Zone Low"] > entry)] if not obs.empty else pd.DataFrame()
            target = float(opposite["Zone Low"].min()) if not opposite.empty else entry + 2.0 * risk
            rr = (target - entry) / risk if risk > 0 else np.nan
        else:
            stop = float(best_zone["Zone High"]) + 0.5 * atr if zone_ok else close + 1.5 * atr
            risk = stop - entry
            opposite = obs[(obs["Direction"].astype(str).str.lower() == "bullish") & (obs["Zone High"] < entry)] if not obs.empty else pd.DataFrame()
            target = float(opposite["Zone High"].max()) if not opposite.empty else entry - 2.0 * risk
            rr = (entry - target) / risk if risk > 0 else np.nan

        rr_ok = np.isfinite(rr) and rr >= 2.0
        if sweep_ok or displacement_ok:
            checks.append("Liquidity sweep or displacement confirmation present")
        else:
            checks.append("Neither matching liquidity sweep nor displacement; trade blocked")
        if rr_ok:
            checks.append("Risk / Reward is at least 1:2")
        else:
            checks.append("Risk / Reward is below 1:2; trade blocked")

        # Strict gates prevent a high score alone from generating an entry.
        valid = zone_ok and structure_ok and (sweep_ok or displacement_ok) and rr_ok and score >= 70
        if bullish:
            valid = valid and daily_trend != "Bearish"
        else:
            valid = valid and daily_trend != "Bullish"

        return {
            "direction": direction,
            "score": int(min(100, score)),
            "valid": bool(valid),
            "entry": entry,
            "stop": stop,
            "target": target,
            "rr": rr,
            "zone": best_zone,
            "checks": checks,
            "sweep_ok": sweep_ok,
            "displacement_ok": displacement_ok,
            "mtf_support": mtf_support,
            "mtf_conflict": mtf_conflict,
        }

    buy = evaluate_direction("Bullish")
    sell = evaluate_direction("Bearish")
    result["buy_score"] = buy["score"]
    result["sell_score"] = sell["score"]
    chosen = buy if buy["score"] >= sell["score"] else sell
    result.update({
        "direction": chosen["direction"],
        "score": chosen["score"],
        "checks": chosen["checks"],
        "entry": chosen["entry"],
        "stop_loss": chosen["stop"],
        "target_1": chosen["target"],
        "risk_reward": chosen["rr"],
    })
    zone = chosen["zone"]
    if zone is not None:
        result["zone_low"] = float(zone["Zone Low"])
        result["zone_high"] = float(zone["Zone High"])
        result["zone_status"] = str(zone["Status"])

    if buy["valid"]:
        result["signal"] = "BUY_SETUP"
        chosen = buy
    elif sell["valid"]:
        result["signal"] = "SELL_SETUP"
        chosen = sell
    else:
        result["signal"] = "WAIT_CONFIRMATION"
        result["warnings"].append("Required confirmation gates are not all satisfied. No entry signal.")
        if daily_trend in ("Bullish", "Bearish"):
            result["warnings"].append(f"Daily structure is {daily_trend.lower()}.")
        chosen = buy if buy["score"] >= sell["score"] else sell

    result.update({
        "direction": chosen["direction"],
        "score": chosen["score"],
        "checks": chosen["checks"],
        "entry": chosen["entry"],
        "stop_loss": chosen["stop"],
        "target_1": chosen["target"],
        "risk_reward": chosen["rr"],
    })
    if chosen["zone"] is not None:
        result["zone_low"] = float(chosen["zone"]["Zone Low"])
        result["zone_high"] = float(chosen["zone"]["Zone High"])
        result["zone_status"] = str(chosen["zone"]["Status"])
    return result
