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
