"""Causal, long-only indicator strategy engines for DSE daily OHLCV.

All signals use completed daily candles and enter at the next session open.
The engines share one execution model, fee assumption, 1% equity risk, and
2R initial target so comparisons are more consistent. OHLC-only fills remain
an approximation; circuit-lock queues and intraday price paths are not modeled.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

REQUIRED = ["Date", "Open", "High", "Low", "Close", "Volume"]
ENGINE_NAMES = [
    "EMA Trend", "MACD Momentum", "RSI + Bollinger Mean Reversion",
    "Supertrend", "Hybrid Confluence",
]


def _prepare(data: pd.DataFrame) -> pd.DataFrame:
    if data is None or data.empty or not set(REQUIRED).issubset(data.columns):
        return pd.DataFrame(columns=REQUIRED)
    x = data[REQUIRED].copy()
    x["Date"] = pd.to_datetime(x["Date"], errors="coerce", utc=True)
    for col in REQUIRED[1:]:
        x[col] = pd.to_numeric(x[col], errors="coerce")
    x = x.dropna(subset=REQUIRED).sort_values("Date").drop_duplicates("Date", keep="last")
    good = (
        (x[["Open", "High", "Low", "Close"]] > 0).all(axis=1)
        & (x["Volume"] >= 0)
        & (x["High"] >= x[["Open", "Low", "Close"]].max(axis=1))
        & (x["Low"] <= x[["Open", "High", "Close"]].min(axis=1))
    )
    return x.loc[good].reset_index(drop=True)


def _indicators(x: pd.DataFrame) -> pd.DataFrame:
    z = x.copy()
    c, h, lo = z["Close"], z["High"], z["Low"]
    z["EMA20"] = c.ewm(span=20, adjust=False, min_periods=20).mean()
    z["EMA50"] = c.ewm(span=50, adjust=False, min_periods=50).mean()
    z["EMA200"] = c.ewm(span=200, adjust=False, min_periods=200).mean()
    fast = c.ewm(span=12, adjust=False, min_periods=12).mean()
    slow = c.ewm(span=26, adjust=False, min_periods=26).mean()
    z["MACD"] = fast - slow
    z["MACDSignal"] = z["MACD"].ewm(span=9, adjust=False, min_periods=9).mean()
    delta = c.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    rs = gain / loss.replace(0, np.nan)
    z["RSI"] = 100 - 100 / (1 + rs)
    mid = c.rolling(20, min_periods=20).mean()
    sd = c.rolling(20, min_periods=20).std(ddof=0)
    z["BBMid"], z["BBLower"], z["BBUpper"] = mid, mid - 2*sd, mid + 2*sd
    prev_close = c.shift(1)
    tr = pd.concat([(h-lo), (h-prev_close).abs(), (lo-prev_close).abs()], axis=1).max(axis=1)
    z["ATR"] = tr.ewm(alpha=1/10, adjust=False, min_periods=10).mean()

    # Supertrend uses only current and prior completed candles.
    basic_upper = (h + lo)/2 + 3*z["ATR"]
    basic_lower = (h + lo)/2 - 3*z["ATR"]
    final_upper = np.full(len(z), np.nan)
    final_lower = np.full(len(z), np.nan)
    st_dir = np.zeros(len(z), dtype=int)
    for i in range(len(z)):
        if not np.isfinite(z["ATR"].iloc[i]):
            continue
        bu, bl = float(basic_upper.iloc[i]), float(basic_lower.iloc[i])
        if i == 0 or not np.isfinite(final_upper[i-1]):
            final_upper[i], final_lower[i] = bu, bl
            st_dir[i] = 1 if c.iloc[i] >= (h.iloc[i]+lo.iloc[i])/2 else -1
            continue
        final_upper[i] = bu if bu < final_upper[i-1] or c.iloc[i-1] > final_upper[i-1] else final_upper[i-1]
        final_lower[i] = bl if bl > final_lower[i-1] or c.iloc[i-1] < final_lower[i-1] else final_lower[i-1]
        if st_dir[i-1] >= 0:
            st_dir[i] = -1 if c.iloc[i] < final_lower[i] else 1
        else:
            st_dir[i] = 1 if c.iloc[i] > final_upper[i] else -1
    z["SupertrendDir"] = st_dir
    z["SupertrendLine"] = np.where(st_dir == 1, final_lower, final_upper)
    return z


def _signals(z: pd.DataFrame, engine: str):
    c = z["Close"]
    if engine == "EMA Trend":
        enter = (z["EMA20"] > z["EMA50"]) & (z["EMA20"].shift(1) <= z["EMA50"].shift(1)) & (c > z["EMA200"])
        exit_ = (z["EMA20"] < z["EMA50"]) | (c < z["EMA200"])
    elif engine == "MACD Momentum":
        enter = (z["MACD"] > z["MACDSignal"]) & (z["MACD"].shift(1) <= z["MACDSignal"].shift(1)) & (c > z["EMA200"])
        exit_ = (z["MACD"] < z["MACDSignal"])
    elif engine == "RSI + Bollinger Mean Reversion":
        enter = (c > z["BBLower"]) & (c.shift(1) <= z["BBLower"].shift(1)) & (z["RSI"] > 30) & (z["RSI"].shift(1) <= 30)
        exit_ = (c >= z["BBMid"]) | (z["RSI"] >= 60)
    elif engine == "Supertrend":
        enter = (z["SupertrendDir"] == 1) & (z["SupertrendDir"].shift(1) == -1)
        exit_ = (z["SupertrendDir"] == -1)
    elif engine == "Hybrid Confluence":
        votes = (
            (z["EMA20"] > z["EMA50"]).astype(int)
            + (z["MACD"] > z["MACDSignal"]).astype(int)
            + (z["RSI"] > 50).astype(int)
            + (z["SupertrendDir"] == 1).astype(int)
        )
        enter = (votes >= 3) & (votes.shift(1) < 3) & (c > z["EMA200"])
        exit_ = (votes <= 1) | (c < z["EMA50"])
    else:
        raise ValueError(f"Unknown engine: {engine}")
    return enter.fillna(False).to_numpy(dtype=bool), exit_.fillna(False).to_numpy(dtype=bool)


def run_indicator_engine(data: pd.DataFrame, engine: str, *,
                         target_r: float = 2.0, max_holding: int = 30,
                         fee_pct_per_side: float = 0.40,
                         risk_atr_multiple: float = 2.0) -> dict:
    """Run one indicator engine with next-open entries and shared risk rules."""
    x = _prepare(data)
    empty = {"trades": pd.DataFrame(), "summary": {
        "Trades": 0, "Win Rate %": None, "Profit Factor": None,
        "Net Return %": None, "Max Drawdown %": None, "Average R": None,
        "Status": "Insufficient valid candles" if len(x) < 220 else "No qualifying signals"
    }}
    if len(x) < 220:
        return empty
    z = _indicators(x)
    entries, exits = _signals(z, engine)
    trades = []
    equity = peak = 100.0
    next_free = -1
    fee = 2 * max(0.0, float(fee_pct_per_side)) / 100.0
    for signal_i in np.flatnonzero(entries):
        entry_i = int(signal_i) + 1
        if entry_i >= len(z) or entry_i <= next_free:
            continue
        entry = float(z["Open"].iloc[entry_i])
        atr = float(z["ATR"].iloc[signal_i]) if pd.notna(z["ATR"].iloc[signal_i]) else np.nan
        if not np.isfinite(atr) or atr <= 0:
            continue
        stop = entry - float(risk_atr_multiple)*atr
        if stop <= 0 or stop >= entry:
            continue
        target = entry + float(target_r)*(entry-stop)
        last_i = min(len(z)-1, entry_i + int(max_holding)-1)
        exit_i = None
        exit_price = None
        reason = None
        for j in range(entry_i, last_i+1):
            bar = z.iloc[j]
            if float(bar.Open) <= stop:
                exit_i, exit_price, reason = j, float(bar.Open), "Gap below ATR stop"
                break
            if float(bar.Open) >= target:
                exit_i, exit_price, reason = j, target, "Target gap"
                break
            hit_stop = float(bar.Low) <= stop
            hit_target = float(bar.High) >= target
            if hit_stop and hit_target:
                exit_i, exit_price, reason = j, stop, "Stop and target same candle (stop-first)"
                break
            if hit_stop:
                exit_i, exit_price, reason = j, stop, "ATR stop"
                break
            if hit_target:
                exit_i, exit_price, reason = j, target, "2R target"
                break
            if exits[j]:
                exit_i, exit_price, reason = j, float(bar.Close), "Indicator exit"
                break
        if exit_i is None:
            exit_i, exit_price, reason = last_i, float(z["Close"].iloc[last_i]), "Max holding / end of data"
        risk = entry-stop
        gross = exit_price/entry - 1.0
        net = gross-fee
        r_mult = net/(risk/entry)
        equity *= (1 + 0.01*r_mult)
        peak = max(peak, equity)
        dd = (equity/peak-1)*100
        trades.append({
            "Engine": engine, "Entry Date": z["Date"].iloc[entry_i],
            "Exit Date": z["Date"].iloc[exit_i], "Signal Date": z["Date"].iloc[signal_i],
            "Entry": entry, "Exit": exit_price, "Stop": stop, "Target": target,
            "Gross Return %": gross*100, "Net Return %": net*100, "R Multiple": r_mult,
            "Exit Reason": reason, "Holding Candles": exit_i-entry_i+1,
            "Equity After Trade": equity, "Drawdown %": dd,
        })
        next_free = exit_i
    td = pd.DataFrame(trades)
    if td.empty:
        summary = {**empty["summary"], "Status": "No qualifying signals"}
    else:
        r = pd.to_numeric(td["R Multiple"], errors="coerce").dropna()
        wins, losses = r[r > 0].sum(), abs(r[r <= 0].sum())
        summary = {
            "Trades": int(len(r)), "Win Rate %": float((r > 0).mean()*100),
            "Profit Factor": float(wins/losses) if losses else (float("inf") if wins else 0.0),
            "Net Return %": float(equity-100), "Max Drawdown %": float(td["Drawdown %"].min()),
            "Average R": float(r.mean()), "Status": "Completed",
            "First Date": z["Date"].iloc[0].date().isoformat(),
            "Last Date": z["Date"].iloc[-1].date().isoformat(),
            "Fee % per side": float(fee_pct_per_side),
            "Risk per trade %": 1.0, "Target R": float(target_r),
        }
    return {"trades": td, "summary": summary}


def run_indicator_engine_suite(data: pd.DataFrame) -> dict:
    """Run every non-SMC engine; SMC is run separately by smc_backtest.py."""
    return {name: run_indicator_engine(data, name) for name in ENGINE_NAMES}
