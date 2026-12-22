"""Hybrid strategy and opportunity scoring engine for DSE Smart Money Monitor."""
from __future__ import annotations
import numpy as np
import pandas as pd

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

def _rsi(close, period=14):
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/period, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/period, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - 100 / (1 + rs)

def _atr(x, period=14):
    previous = x.Close.shift(1)
    tr = pd.concat([x.High-x.Low, (x.High-previous).abs(), (x.Low-previous).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1/period, adjust=False).mean()

def evaluate_symbol(symbol, data, smc_events=None, data_as_of=None, max_data_age_days=5):
    x = _normalise_ohlcv(data)
    result = {"symbol": str(symbol).upper(), "signal": "INSUFFICIENT_DATA", "score": 0,
              "risk_level": "Unknown", "strategy": "Hybrid", "last_close": np.nan,
              "data_date": None, "data_age_days": None, "reasons": [], "warnings": [],
              "entry_zone_low": np.nan, "entry_zone_high": np.nan, "stop_loss": np.nan,
              "target_1": np.nan, "risk_reward": np.nan, "position_size_risk_1pct": 0}
    if len(x) < 60:
        result["warnings"].append("At least 60 valid daily candles are required.")
        return result
    last = x.iloc[-1]
    x["ema20"] = x.Close.ewm(span=20, adjust=False).mean()
    x["ema50"] = x.Close.ewm(span=50, adjust=False).mean()
    x["rsi14"] = _rsi(x.Close)
    x["atr14"] = _atr(x)
    x["vol20"] = x.Volume.rolling(20).mean()
    row = x.iloc[-1]
    as_of = pd.Timestamp(data_as_of) if data_as_of is not None else pd.Timestamp.now(tz="UTC")
    if as_of.tzinfo is None: as_of = as_of.tz_localize("UTC")
    age = max(0, int((as_of.normalize()-last.Date.normalize()).days))
    result.update({"last_close": float(last.Close), "data_date": last.Date.date().isoformat(), "data_age_days": age})
    score, reasons, warnings = 0, [], []
    if age > max_data_age_days: warnings.append(f"Data is {age} calendar days old; signal blocked.")
    if row.Close > row.ema20 > row.ema50:
        score += 20; reasons.append("Bullish EMA20/EMA50 alignment")
    elif row.Close < row.ema20 < row.ema50:
        score -= 15; reasons.append("Bearish EMA20/EMA50 alignment")
    if np.isfinite(row.rsi14):
        if 50 <= row.rsi14 <= 68: score += 10; reasons.append("RSI supports bullish momentum")
        elif row.rsi14 > 75: score -= 8; warnings.append("RSI is overbought")
        elif row.rsi14 < 35: score -= 5; warnings.append("Weak / oversold momentum")
    else: warnings.append("RSI unavailable.")
    if np.isfinite(row.vol20) and row.vol20 > 0:
        if row.Volume > 1.5*row.vol20 and row.Close > row.Open:
            score += 15; reasons.append("Bullish high-volume candle")
        elif row.Volume < 0.5*row.vol20: score -= 5; warnings.append("Low relative volume")
    if len(x) >= 21 and last.Close > x.High.iloc[-21:-1].max():
        score += 15; reasons.append("20-session closing breakout")
    if smc_events is not None and not smc_events.empty:
        cols = {c.lower(): c for c in smc_events.columns}
        dc, tc = cols.get("direction"), cols.get("type")
        if dc and tc:
            recent = smc_events.tail(10)
            bullish = recent[recent[dc].astype(str).str.lower().str.contains("bull") &
                             recent[tc].astype(str).str.upper().isin(["BOS", "CHOCH", "MSS"])]
            bearish = recent[recent[dc].astype(str).str.lower().str.contains("bear") &
                             recent[tc].astype(str).str.upper().isin(["BOS", "CHOCH", "MSS"])]
            if not bullish.empty: score += 20; reasons.append("Recent bullish SMC structure confirmation")
            if not bearish.empty: score -= 20; warnings.append("Recent bearish SMC structure event")
    atr = float(row.atr14) if np.isfinite(row.atr14) else np.nan
    entry_low = last.Close-0.35*atr if np.isfinite(atr) else np.nan
    entry_high = last.Close+0.15*atr if np.isfinite(atr) else np.nan
    stop = last.Close-1.5*atr if np.isfinite(atr) else np.nan
    target = last.Close+3*atr if np.isfinite(atr) else np.nan
    rr = (target-last.Close)/(last.Close-stop) if np.isfinite(stop) and last.Close > stop else np.nan
    blocked = age > max_data_age_days or not np.isfinite(atr) or atr <= 0
    signal = "WAIT_DATA" if blocked else ("BUY_SETUP" if score >= 65 and np.isfinite(rr) and rr >= 1.8 else ("AVOID" if score <= -15 else "WAIT"))
    unit_risk = last.Close-stop if np.isfinite(stop) else np.nan
    size = int(1000/unit_risk) if np.isfinite(unit_risk) and unit_risk > 0 else 0
    risk = "High" if blocked or score < 20 else ("Medium" if score < 65 else "Controlled")
    result.update({"signal": signal, "score": int(max(-100, min(100, score))), "risk_level": risk,
                   "reasons": reasons, "warnings": warnings, "entry_zone_low": entry_low,
                   "entry_zone_high": entry_high, "stop_loss": stop, "target_1": target,
                   "risk_reward": rr, "position_size_risk_1pct": size})
    return result

def rank_opportunities(results):
    if not results: return pd.DataFrame()
    frame = pd.DataFrame(results)
    order = {"BUY_SETUP": 0, "WAIT": 1, "WAIT_DATA": 2, "AVOID": 3, "INSUFFICIENT_DATA": 4}
    frame["_priority"] = frame.signal.map(order).fillna(5)
    frame = frame.sort_values(["_priority", "score", "risk_reward"], ascending=[True, False, False]).drop(columns="_priority")
    frame.insert(0, "rank", range(1, len(frame)+1))
    return frame.reset_index(drop=True)

def scan_universe(history_by_symbol, smc_by_symbol=None, data_as_of=None):
    smc_by_symbol = smc_by_symbol or {}
    return rank_opportunities([evaluate_symbol(s, d, smc_by_symbol.get(s), data_as_of)
                               for s, d in history_by_symbol.items()])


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

    events = structure_events.copy() if isinstance(structure_events, pd.DataFrame) else pd.DataFrame()
    if not events.empty and {"Date", "Direction"}.issubset(events.columns):
        events["Date"] = pd.to_datetime(events["Date"], errors="coerce", utc=True)
        recent_events = events[events["Date"] >= (last.Date - pd.Timedelta(days=45))]
        if "Event Type" in recent_events.columns:
            recent_events = recent_events[recent_events["Event Type"].astype(str).str.upper().isin(["BOS", "CHOCH", "MSS"])]
    else:
        recent_events = pd.DataFrame()

    sweeps = liquidity_sweeps.copy() if isinstance(liquidity_sweeps, pd.DataFrame) else pd.DataFrame()
    if not sweeps.empty and {"Date", "Direction"}.issubset(sweeps.columns):
        sweeps["Date"] = pd.to_datetime(sweeps["Date"], errors="coerce", utc=True)
        recent_sweeps = sweeps[sweeps["Date"] >= (last.Date - pd.Timedelta(days=20))]
    else:
        recent_sweeps = pd.DataFrame()

    disp = displacement.copy() if isinstance(displacement, pd.DataFrame) else pd.DataFrame()
    if not disp.empty and {"Date", "Direction"}.issubset(disp.columns):
        disp["Date"] = pd.to_datetime(disp["Date"], errors="coerce", utc=True)
        recent_disp = disp[disp["Date"] >= (last.Date - pd.Timedelta(days=20))]
    else:
        recent_disp = pd.DataFrame()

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
            checks.append("Recent matching liquidity sweep")
        if displacement_ok:
            score += 10
            checks.append("Recent matching displacement")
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

# Deployment marker: ensure Streamlit reloads the current trade setup engine.
