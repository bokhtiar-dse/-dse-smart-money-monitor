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


def run_standard_smc_core(data, *, pivot_left=3, pivot_right=3,
                          liquidity_lookback=20, equal_level_tolerance_pct=0.15,
                          ob_lookback=12, dealing_range_lookback=50):
    x = prepare_ohlcv(data)
    structure = confirmed_structure(x, pivot_left, pivot_right)
    return {
        "ohlcv": x, "structure": structure, "fvg": fair_value_gaps(x),
        "liquidity": liquidity_pools(x, liquidity_lookback, equal_level_tolerance_pct),
        "order_blocks": order_blocks(x, structure, ob_lookback),
        "premium_discount": premium_discount(x, dealing_range_lookback),
        "core_status": "EXECUTED",
        "experimental_assumptions": {
            "equal_level_tolerance_pct": float(equal_level_tolerance_pct),
            "liquidity_lookback": int(liquidity_lookback),
            "note": "EQH/EQL tolerance and rolling dealing-range window are experimental diagnostics, not approved Rule Book thresholds.",
        },
    }
