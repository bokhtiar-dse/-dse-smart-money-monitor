"""Independent, causal LuxAlgo-inspired Smart Money Concepts engine for DSE OHLCV.

This is an independent implementation of publicly documented SMC concepts, not
LuxAlgo source code. All confirmed pivots become available only after right_bars.
Signals are stamped on the confirmation candle to prevent look-ahead leakage.

Core modules:
- Separate internal and swing structure (BOS / CHoCH / HH / HL / LH / LL)
- Internal and swing order blocks linked to their own structure breaks
- Fair Value Gaps with optional ATR-based significance threshold
- Equal Highs / Equal Lows from confirmed pivots
- Liquidity sweeps against confirmed swing levels
- Previous daily/weekly/monthly high and low
- Premium / Discount / Equilibrium anchored to confirmed swing range

The user's custom Supply/Demand formation rules and 7/7 gate are intentionally
not mixed into this engine. They remain separate research modules.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional
import numpy as np
import pandas as pd

COLS = ["Date", "Open", "High", "Low", "Close", "Volume"]


@dataclass(frozen=True)
class EngineConfig:
    internal_length: int = 5
    swing_length: int = 50
    equal_level_atr_tolerance: float = 0.10
    equal_level_confirmation_bars: int = 3
    fvg_auto_threshold: bool = True
    fvg_atr_fraction: float = 0.05
    ob_lookback: int = 30
    ob_mitigation: str = "Wick"  # Wick, Close, Average
    show_internal: bool = True
    show_swing: bool = True
    confluence_filter: bool = False


def prepare_ohlcv(data: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Validate OHLCV without silently repairing malformed candles."""
    if data is None or data.empty or not set(COLS).issubset(data.columns):
        return pd.DataFrame(columns=COLS), {
            "input_rows": 0 if data is None else int(len(data)),
            "valid_rows": 0, "invalid_rows": 0, "duplicate_dates": 0,
        }
    x = data[COLS].copy()
    x["Date"] = pd.to_datetime(x["Date"], errors="coerce", utc=True)
    for c in COLS[1:]:
        x[c] = pd.to_numeric(x[c], errors="coerce")
    duplicate_dates = int(x["Date"].duplicated(keep="last").sum())
    numeric_ok = x[COLS].notna().all(axis=1)
    prices = x[["Open", "High", "Low", "Close"]]
    valid = (
        numeric_ok
        & prices.gt(0).all(axis=1)
        & x["Volume"].ge(0)
        & x["High"].ge(prices[["Open", "Low", "Close"]].max(axis=1))
        & x["Low"].le(prices[["Open", "High", "Close"]].min(axis=1))
    )
    invalid_rows = int((~valid).sum())
    x = x.loc[valid].sort_values("Date").drop_duplicates("Date", keep="last")
    x = x.reset_index(drop=True)
    return x, {
        "input_rows": int(len(data)), "valid_rows": int(len(x)),
        "invalid_rows": invalid_rows, "duplicate_dates": duplicate_dates,
    }


def _atr(x: pd.DataFrame, period: int = 14) -> pd.Series:
    prev = x["Close"].shift(1)
    tr = pd.concat([
        x["High"] - x["Low"],
        (x["High"] - prev).abs(),
        (x["Low"] - prev).abs(),
    ], axis=1).max(axis=1)
    return tr.rolling(period, min_periods=1).mean()


def _structure_stream(x: pd.DataFrame, length: int, label: str,
                      confluence_filter: bool = False) -> pd.DataFrame:
    """Causal pivot structure stream; pivot is published at confirmation bar."""
    cols = ["Date", "Structure", "Direction", "Broken Level", "Pivot Date",
            "Pivot Type", "Pivot Price", "Trend", "Swing High", "Swing Low",
            "High Date", "Low Date", "Confirmation Index"]
    if x.empty:
        return pd.DataFrame(columns=cols)
    left = max(1, int(length))
    right = left
    last_high = last_low = np.nan
    high_date = low_date = pd.NaT
    high_broken = low_broken = False
    trend = 0
    prior_pivot_high = prior_pivot_low = np.nan
    rows = []
    for i in range(len(x)):
        p = i - right
        pivot_event = None
        pivot_price = np.nan
        pivot_date = pd.NaT
        if p >= left:
            hw = x["High"].iloc[p-left:p+right+1]
            lw = x["Low"].iloc[p-left:p+right+1]
            ph = float(x["High"].iloc[p])
            pl = float(x["Low"].iloc[p])
            if ph == float(hw.max()) and int((hw == ph).sum()) == 1:
                pivot_event, pivot_price, pivot_date = "High", ph, x["Date"].iloc[p]
                last_high, high_date, high_broken = ph, x["Date"].iloc[p], False
            if pl == float(lw.min()) and int((lw == pl).sum()) == 1:
                # A candle may technically be both a high and low pivot.
                if pivot_event is None:
                    pivot_event, pivot_price, pivot_date = "Low", pl, x["Date"].iloc[p]
                last_low, low_date, low_broken = pl, x["Date"].iloc[p], False

        structure = None
        direction = None
        broken_level = np.nan
        if np.isfinite(last_high) and not high_broken:
            if float(x["Close"].iloc[i]) > last_high:
                candle_range = float(x["High"].iloc[i] - x["Low"].iloc[i])
                body = abs(float(x["Close"].iloc[i] - x["Open"].iloc[i]))
                valid_confluence = (not confluence_filter or
                                    (candle_range > 0 and body / candle_range >= 0.35))
                if valid_confluence:
                    direction = "Bullish"
                    structure = "CHoCH" if trend < 0 else "BOS"
                    broken_level, high_broken, trend = last_high, True, 1
        if structure is None and np.isfinite(last_low) and not low_broken:
            if float(x["Close"].iloc[i]) < last_low:
                candle_range = float(x["High"].iloc[i] - x["Low"].iloc[i])
                body = abs(float(x["Close"].iloc[i] - x["Open"].iloc[i]))
                valid_confluence = (not confluence_filter or
                                    (candle_range > 0 and body / candle_range >= 0.35))
                if valid_confluence:
                    direction = "Bearish"
                    structure = "CHoCH" if trend > 0 else "BOS"
                    broken_level, low_broken, trend = last_low, True, -1

        rows.append({
            "Date": x["Date"].iloc[i], "Structure": structure,
            "Direction": direction, "Broken Level": broken_level,
            "Pivot Date": pivot_date, "Pivot Type": pivot_event,
            "Pivot Price": pivot_price, "Trend": trend,
            "Swing High": last_high, "Swing Low": last_low,
            "High Date": high_date, "Low Date": low_date,
            "Confirmation Index": i,
        })
    out = pd.DataFrame(rows, columns=cols)
    # Add HH/HL/LH/LL labels at the confirmation time, not at the historical pivot.
    labels = []
    seen_high = seen_low = np.nan
    for _, r in out.iterrows():
        tag = None
        if r["Pivot Type"] == "High" and pd.notna(r["Pivot Price"]):
            tag = "HH" if not np.isfinite(seen_high) or r["Pivot Price"] > seen_high else "LH"
            seen_high = float(r["Pivot Price"])
        elif r["Pivot Type"] == "Low" and pd.notna(r["Pivot Price"]):
            tag = "LL" if not np.isfinite(seen_low) or r["Pivot Price"] < seen_low else "HL"
            seen_low = float(r["Pivot Price"])
        labels.append(tag)
    out["Swing Label"] = labels
    out["Stream"] = label
    return out


def _order_blocks(x: pd.DataFrame, structure: pd.DataFrame, stream: str,
                  lookback: int, mitigation: str) -> pd.DataFrame:
    cols = ["Stream", "Side", "Break Type", "Break Date", "Date", "High",
            "Low", "Midpoint", "Mitigation Date", "Status", "Source Index"]
    if x.empty or structure.empty:
        return pd.DataFrame(columns=cols)
    mode = mitigation.lower()
    if mode not in {"wick", "close", "average"}:
        raise ValueError("ob_mitigation must be Wick, Close, or Average")
    records = []
    for i, event in structure.iterrows():
        if event["Structure"] not in {"BOS", "CHoCH"} or event["Direction"] not in {"Bullish", "Bearish"}:
            continue
        start = max(0, int(i) - max(1, int(lookback)))
        candidates = []
        for j in range(start, int(i)):
            o, c = float(x["Open"].iloc[j]), float(x["Close"].iloc[j])
            if (event["Direction"] == "Bullish" and c < o) or (event["Direction"] == "Bearish" and c > o):
                candidates.append(j)
        if not candidates:
            continue
        j = candidates[-1]
        hi, lo = float(x["High"].iloc[j]), float(x["Low"].iloc[j])
        mitigation_date = None
        for k in range(int(i) + 1, len(x)):
            if mode == "wick":
                hit = (float(x["Low"].iloc[k]) <= hi if event["Direction"] == "Bullish"
                       else float(x["High"].iloc[k]) >= lo)
            elif mode == "close":
                hit = (float(x["Close"].iloc[k]) <= hi if event["Direction"] == "Bullish"
                       else float(x["Close"].iloc[k]) >= lo)
            else:
                mid = (hi + lo) / 2
                hit = (float(x["Low"].iloc[k]) <= mid if event["Direction"] == "Bullish"
                       else float(x["High"].iloc[k]) >= mid)
            if hit:
                mitigation_date = x["Date"].iloc[k]
                break
        records.append({
            "Stream": stream, "Side": "Bullish OB" if event["Direction"] == "Bullish" else "Bearish OB",
            "Break Type": event["Structure"], "Break Date": x["Date"].iloc[i],
            "Date": x["Date"].iloc[j], "High": hi, "Low": lo,
            "Midpoint": (hi + lo) / 2, "Mitigation Date": mitigation_date,
            "Status": "Mitigated" if mitigation_date is not None else "Unmitigated",
            "Source Index": j,
        })
    return pd.DataFrame(records, columns=cols)


def _fvg(x: pd.DataFrame, auto_threshold: bool, atr_fraction: float) -> pd.DataFrame:
    cols = ["Date", "Side", "Lower", "Upper", "Gap Size", "Threshold",
            "Start Candle", "Middle Candle", "End Candle", "Mitigation Date", "Status"]
    if len(x) < 3:
        return pd.DataFrame(columns=cols)
    atr = _atr(x)
    rows = []
    for i in range(2, len(x)):
        lower = upper = np.nan
        side = None
        if float(x["Low"].iloc[i]) > float(x["High"].iloc[i-2]):
            side = "Bullish"
            lower, upper = float(x["High"].iloc[i-2]), float(x["Low"].iloc[i])
        elif float(x["High"].iloc[i]) < float(x["Low"].iloc[i-2]):
            side = "Bearish"
            lower, upper = float(x["High"].iloc[i]), float(x["Low"].iloc[i-2])
        if side is None:
            continue
        gap = upper - lower
        threshold = float(atr.iloc[i]) * max(0.0, float(atr_fraction))
        if auto_threshold and gap < threshold:
            continue
        mitigation_date = None
        for k in range(i + 1, len(x)):
            filled = (float(x["Low"].iloc[k]) <= lower if side == "Bullish"
                      else float(x["High"].iloc[k]) >= upper)
            if filled:
                mitigation_date = x["Date"].iloc[k]
                break
        rows.append({
            "Date": x["Date"].iloc[i], "Side": side, "Lower": lower, "Upper": upper,
            "Gap Size": gap, "Threshold": threshold,
            "Start Candle": x["Date"].iloc[i-2], "Middle Candle": x["Date"].iloc[i-1],
            "End Candle": x["Date"].iloc[i], "Mitigation Date": mitigation_date,
            "Status": "Mitigated" if mitigation_date is not None else "Unmitigated",
        })
    return pd.DataFrame(rows, columns=cols)


def _equal_levels(x: pd.DataFrame, swing: pd.DataFrame, atr: pd.Series,
                  tolerance_atr: float, confirm_bars: int) -> pd.DataFrame:
    cols = ["Date", "Type", "Level", "First Pivot Date", "Second Pivot Date",
            "First Pivot", "Second Pivot", "Tolerance"]
    if swing.empty:
        return pd.DataFrame(columns=cols)
    pivots = swing.loc[swing["Pivot Type"].notna(), ["Date", "Pivot Date", "Pivot Type", "Pivot Price", "Confirmation Index"]]
    highs, lows = [], []
    rows = []
    for _, p in pivots.iterrows():
        bucket = highs if p["Pivot Type"] == "High" else lows
        price = float(p["Pivot Price"])
        match = None
        for old in reversed(bucket):
            tol = float(atr.iloc[int(p["Confirmation Index"])]) * max(0.0, tolerance_atr)
            if abs(price - old["price"]) <= tol:
                match = old
                break
        if match:
            idx = int(p["Confirmation Index"])
            # Confirmation is only emitted after the configured bars have elapsed.
            if idx >= int(match["confirm_index"]) + max(0, int(confirm_bars)):
                rows.append({
                    "Date": x["Date"].iloc[idx], "Type": "EQH" if p["Pivot Type"] == "High" else "EQL",
                    "Level": (price + match["price"]) / 2,
                    "First Pivot Date": match["pivot_date"], "Second Pivot Date": p["Pivot Date"],
                    "First Pivot": match["price"], "Second Pivot": price, "Tolerance": tol,
                })
        bucket.append({"price": price, "pivot_date": p["Pivot Date"],
                       "confirm_index": int(p["Confirmation Index"])})
    return pd.DataFrame(rows, columns=cols)



def _liquidity_sweeps(x: pd.DataFrame, swing: pd.DataFrame) -> pd.DataFrame:
    """Detect wick-through-and-close-back events at already confirmed swing levels."""
    cols = ["Date", "Type", "Level", "Reference Pivot Date", "Confirmation Index"]
    if x.empty or swing.empty:
        return pd.DataFrame(columns=cols)
    rows = []
    active_high = active_low = None
    for i in range(len(x)):
        ev = swing.iloc[i]
        # The pivot is known only on its confirmation candle.
        if ev["Pivot Type"] == "High" and pd.notna(ev["Pivot Price"]):
            active_high = {"level": float(ev["Pivot Price"]), "date": ev["Pivot Date"], "swept": False}
        elif ev["Pivot Type"] == "Low" and pd.notna(ev["Pivot Price"]):
            active_low = {"level": float(ev["Pivot Price"]), "date": ev["Pivot Date"], "swept": False}
        if active_low and not active_low["swept"]:
            if float(x["Low"].iloc[i]) < active_low["level"] and float(x["Close"].iloc[i]) > active_low["level"]:
                rows.append({"Date": x["Date"].iloc[i], "Type": "Bullish Liquidity Sweep",
                             "Level": active_low["level"], "Reference Pivot Date": active_low["date"],
                             "Confirmation Index": i})
                active_low["swept"] = True
        if active_high and not active_high["swept"]:
            if float(x["High"].iloc[i]) > active_high["level"] and float(x["Close"].iloc[i]) < active_high["level"]:
                rows.append({"Date": x["Date"].iloc[i], "Type": "Bearish Liquidity Sweep",
                             "Level": active_high["level"], "Reference Pivot Date": active_high["date"],
                             "Confirmation Index": i})
                active_high["swept"] = True
    return pd.DataFrame(rows, columns=cols)


def _previous_period_levels(x: pd.DataFrame) -> pd.DataFrame:
    cols = ["Date", "Period", "Previous High", "Previous Low", "Source Period"]
    if x.empty:
        return pd.DataFrame(columns=cols)
    z = x.set_index("Date")
    frames = []
    for period, rule in [("Daily", "D"), ("Weekly", "W-FRI"), ("Monthly", "ME")]:
        grouped = z.resample(rule).agg(High=("High", "max"), Low=("Low", "min"))
        prev = grouped.shift(1).dropna()
        if prev.empty:
            continue
        f = prev.rename(columns={"High": "Previous High", "Low": "Previous Low"}).reset_index()
        f["Period"] = period
        f["Source Period"] = f["Date"]
        f["Date"] = f["Date"] + pd.tseries.frequencies.to_offset(rule)
        frames.append(f[cols])
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=cols)


def _premium_discount(x: pd.DataFrame, swing: pd.DataFrame) -> dict:
    if x.empty or swing.empty:
        return {"Range High": None, "Range Low": None, "Equilibrium": None, "Location": "Insufficient Data"}
    highs = swing.loc[swing["Swing High"].notna(), "Swing High"]
    lows = swing.loc[swing["Swing Low"].notna(), "Swing Low"]
    if highs.empty or lows.empty:
        return {"Range High": None, "Range Low": None, "Equilibrium": None, "Location": "Insufficient Data"}
    high, low = float(highs.iloc[-1]), float(lows.iloc[-1])
    if high <= low:
        return {"Range High": high, "Range Low": low, "Equilibrium": None, "Location": "Invalid Range"}
    eq = (high + low) / 2
    close = float(x["Close"].iloc[-1])
    return {"Range High": high, "Range Low": low, "Equilibrium": eq,
            "Premium": (eq, high), "Discount": (low, eq),
            "Location": "Premium" if close > eq else ("Discount" if close < eq else "Equilibrium"),
            "As Of": x["Date"].iloc[-1]}


def run_luxalgo_smc_engine(data: pd.DataFrame, config: Optional[EngineConfig] = None) -> dict:
    """Run all independent SMC modules and return auditable tables."""
    cfg = config or EngineConfig()
    x, audit = prepare_ohlcv(data)
    if x.empty:
        empty = pd.DataFrame()
        return {"ohlcv": x, "data_audit": audit, "internal_structure": empty,
                "swing_structure": empty, "internal_order_blocks": empty,
                "swing_order_blocks": empty, "fvg": empty, "equal_levels": empty, "liquidity_sweeps": empty,
                "previous_period_levels": empty, "premium_discount": _premium_discount(x, empty),
                "status": "INSUFFICIENT_VALID_DATA"}
    internal = _structure_stream(x, cfg.internal_length, "Internal", cfg.confluence_filter) if cfg.show_internal else pd.DataFrame()
    swing = _structure_stream(x, cfg.swing_length, "Swing", False) if cfg.show_swing else pd.DataFrame()
    atr = _atr(x)
    return {
        "ohlcv": x,
        "data_audit": audit,
        "internal_structure": internal,
        "swing_structure": swing,
        "internal_order_blocks": _order_blocks(x, internal, "Internal", cfg.ob_lookback, cfg.ob_mitigation),
        "swing_order_blocks": _order_blocks(x, swing, "Swing", cfg.ob_lookback, cfg.ob_mitigation),
        "fvg": _fvg(x, cfg.fvg_auto_threshold, cfg.fvg_atr_fraction),
        "equal_levels": _equal_levels(x, swing, atr, cfg.equal_level_atr_tolerance,
                                      cfg.equal_level_confirmation_bars),
        "liquidity_sweeps": _liquidity_sweeps(x, swing),
        "previous_period_levels": _previous_period_levels(x),
        "premium_discount": _premium_discount(x, swing),
        "config": cfg,
        "status": "EXECUTED",
        "limitations": [
            "Independent approximation of documented LuxAlgo SMC concepts; not source-code parity.",
            "Confluence Filter is a transparent candle-body heuristic, not claimed to match proprietary internals.",
            "DSE daily OHLCV supports daily/weekly/monthly previous-period levels; intraday MTF requires intraday data.",
            "Liquidity sweeps are wick-through/close-back events at the latest confirmed swing level; strong/weak high-low display is not yet implemented as a chart layer.",
            "Custom Supply/Demand Rule Book and 7/7 Demand gate are deliberately separate.",
        ],
    }
