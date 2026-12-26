"""Causal long-only SMC research backtest for DSE daily OHLCV.

All pivots are confirmed only after right_bars have elapsed. Signals are
evaluated at completed closes and entered at the following session open.
This is a simplified, explicitly rule-based SMC proxy, not discretionary SMC.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

COLS = ["Date", "Open", "High", "Low", "Close", "Volume"]

def _prepare(data):
    if data is None or data.empty or not set(COLS).issubset(data.columns):
        return pd.DataFrame(columns=COLS)
    x = data[COLS].copy()
    x["Date"] = pd.to_datetime(x["Date"], errors="coerce", utc=True)
    for c in COLS[1:]:
        x[c] = pd.to_numeric(x[c], errors="coerce")
    x = x.dropna(subset=COLS).sort_values("Date").drop_duplicates("Date", keep="last")
    good = ((x[["Open","High","Low","Close"]] > 0).all(axis=1) &
            (x.Volume >= 0) &
            (x.High >= x[["Open","Low","Close"]].max(axis=1)) &
            (x.Low <= x[["Open","High","Close"]].min(axis=1)))
    return x.loc[good].reset_index(drop=True)

def run_smc_backtest(data, pivot_left=3, pivot_right=3, ob_lookback=12,
                     sweep_window=10, displacement_multiple=1.25,
                     target_r=2.0, max_holding=30, fee_pct_per_side=0.40,
                     require_ob_retest=False, retest_max_bars=20, entry_allowed=None):
    """Backtest bullish sweep + bullish BOS + displacement + bullish OB retest.

    A pivot is usable only after pivot_right future bars have completed.
    Sweep is a low below the last confirmed swing low followed by a close
    back above it. BOS is a close above the last confirmed swing high.
    The OB is the latest bearish candle in the prior ob_lookback bars.
    Entry is next open; stop is below OB low. Long-only.
    """
    # Defensive normalization: a stale/mismatched caller must never pass a
    # callback into this numeric window parameter.
    if callable(sweep_window):
        raise TypeError(
            "sweep_window must be an integer number of sessions, not a function; "
            f"received {type(sweep_window).__name__}. Check caller keyword arguments."
        )
    sweep_window = int(sweep_window)
    x = _prepare(data)
    empty = {"trades": pd.DataFrame(), "equity": pd.DataFrame(),
             "summary": {"trade_count": 0, "warning": "Insufficient valid candles."},
             "signal_diagnostics": {"raw_setup_signals": 0, "filter_passed_signals": 0,
                                    "filter_rejected_signals": 0, "filter_evaluated": entry_allowed is not None}}
    l, r = max(1,int(pivot_left)), max(1,int(pivot_right))
    if len(x) < max(80, l+r+20):
        return empty
    n = len(x)
    swing_high = np.full(n, np.nan)
    swing_low = np.full(n, np.nan)
    last_hi = last_lo = np.nan
    trend = 0
    last_bull_sweep = -10**9
    signals = []
    raw_setup_signals = 0
    filter_passed_signals = 0
    filter_rejected_signals = 0
    for i in range(n):
        # Confirm pivot at p=i-r only with the full left/right window available.
        p = i-r
        if p >= l:
            hi_window = x.High.iloc[p-l:p+r+1]
            lo_window = x.Low.iloc[p-l:p+r+1]
            if x.High.iloc[p] == hi_window.max() and (hi_window == x.High.iloc[p]).sum() == 1:
                last_hi = float(x.High.iloc[p])
        if p >= l:
            if x.Low.iloc[p] == lo_window.min() and (lo_window == x.Low.iloc[p]).sum() == 1:
                last_lo = float(x.Low.iloc[p])
        swing_high[i], swing_low[i] = last_hi, last_lo
        row = x.iloc[i]
        sweep = np.isfinite(last_lo) and float(row.Low) < last_lo and float(row.Close) > last_lo
        if sweep:
            last_bull_sweep = i
        bos = np.isfinite(last_hi) and float(row.Close) > last_hi
        choch = bos and trend < 0
        if bos:
            trend = 1
        elif np.isfinite(last_lo) and float(row.Close) < last_lo:
            trend = -1
        candle_range = max(float(row.High-row.Low), 1e-9)
        body = abs(float(row.Close-row.Open))
        avg_range = x.High.sub(x.Low).rolling(20, min_periods=10).mean().iloc[i]
        displacement = (row.Close > row.Open and pd.notna(avg_range) and
                        candle_range >= float(displacement_multiple)*float(avg_range) and
                        body/candle_range >= 0.55)
        recent_sweep = i-last_bull_sweep <= int(sweep_window)
        # Find latest bearish candle strictly before signal candle.
        start = max(0, i-int(ob_lookback))
        bearish = [j for j in range(start, i) if x.Close.iloc[j] < x.Open.iloc[j]]
        ob_i = bearish[-1] if bearish else None
        raw_setup = bool(bos and recent_sweep and displacement and ob_i is not None and i < n-1)
        if raw_setup:
            raw_setup_signals += 1
            try:
                if entry_allowed is None:
                    filter_ok = True
                elif callable(entry_allowed):
                    # Use the exact OB index selected by this backtest candle.
                    filter_ok = bool(entry_allowed(i, ob_i, x))
                else:
                    filter_ok = i < len(entry_allowed) and bool(entry_allowed[i])
            except Exception as exc:
                signal_date = x["Date"].iloc[i] if 0 <= i < len(x) else "unknown"
                ob_date = x["Date"].iloc[ob_i] if ob_i is not None and 0 <= ob_i < len(x) else "None"
                raise RuntimeError(
                    "entry_allowed filter failed: "
                    f"signal_index={i}, signal_date={signal_date}, "
                    f"ob_index={ob_i}, ob_date={ob_date}, "
                    f"filter_type={type(entry_allowed).__name__}, "
                    f"cause={type(exc).__name__}: {exc}"
                ) from exc
            if filter_ok:
                filter_passed_signals += 1
                signals.append({"signal_i":i,"ob_i":ob_i,"choch":bool(choch),
                                "sweep_i":last_bull_sweep})
                # Consume the sweep only after an accepted signal.
                last_bull_sweep = -10**9
            else:
                filter_rejected_signals += 1
    trades, eq_rows = [], []
    equity, peak = 100.0, 100.0
    next_free = 0
    fee = max(0.0,float(fee_pct_per_side))*2.0/100.0
    for s in signals:
        si, oi = s["signal_i"], s["ob_i"]
        ob_low = float(x.Low.iloc[oi])
        ob_high = float(x.High.iloc[oi])
        retest_i = None
        if require_ob_retest:
            search_end = min(n - 1, si + max(1, int(retest_max_bars)))
            for k in range(si + 1, search_end + 1):
                bar = x.iloc[k]
                if float(bar.Close) < ob_low:
                    break
                touched = float(bar.Low) <= ob_high and float(bar.High) >= ob_low
                if touched and float(bar.Close) >= ob_low:
                    retest_i = k
                    break
            if retest_i is None or retest_i + 1 >= n:
                continue
            entry_i = retest_i + 1
        else:
            entry_i = si + 1
        if entry_i >= n or entry_i <= next_free:
            continue
        entry = float(x.Open.iloc[entry_i])
        stop = ob_low
        # Small buffer below OB; if OB low is not below entry, skip invalid setup.
        stop = stop * 0.998
        risk = entry-stop
        if not np.isfinite(entry) or risk <= 0:
            continue
        target = entry + float(target_r)*risk
        exit_i = None; exit_price = None; reason = None
        last_i = min(n-1, entry_i+int(max_holding)-1)
        for j in range(entry_i,last_i+1):
            bar=x.iloc[j]
            if float(bar.Open) <= stop:
                exit_i,exit_price,reason=j,float(bar.Open),"Gap below OB stop"; break
            if float(bar.Open) >= target:
                exit_i,exit_price,reason=j,target,"Target gap"; break
            hs=float(bar.Low)<=stop; ht=float(bar.High)>=target
            if hs and ht:
                exit_i,exit_price,reason=j,stop,"Stop and target same candle (stop-first)"; break
            if hs:
                exit_i,exit_price,reason=j,stop,"OB stop"; break
            if ht:
                exit_i,exit_price,reason=j,target,"2R target"; break
            # Exit if a confirmed bearish close breaks the most recent confirmed swing low.
            if j >= l+r and np.isfinite(swing_low[j]) and float(bar.Close)<swing_low[j]:
                exit_i,exit_price,reason=j,float(bar.Close),"Bearish structure break"; break
        if exit_i is None:
            exit_i,exit_price,reason=last_i,float(x.Close.iloc[last_i]),"Max holding / end of data"
        gross=exit_price/entry-1.0
        net=gross-fee
        r_mult=net/(risk/entry)
        equity *= (1.0 + 0.01*r_mult)
        peak=max(peak,equity)
        dd=(equity/peak-1.0)*100.0
        trades.append({"Entry Date":x.Date.iloc[entry_i],"Exit Date":x.Date.iloc[exit_i],
          "Entry":entry,"Exit":exit_price,"Stop":stop,"Target":target,
          "Gross Return %":gross*100,"Net Return %":net*100,"R Multiple":r_mult,
          "Exit Reason":reason,"Holding Candles":exit_i-entry_i+1,
          "Signal Date":x.Date.iloc[si],"OB Date":x.Date.iloc[oi],
          "Liquidity Sweep Date":x.Date.iloc[s["sweep_i"]],
          "OB Retest Date":x.Date.iloc[retest_i] if retest_i is not None else pd.NaT,
          "Entry Model":"OB Retest" if require_ob_retest else "Next-session",
          "Structure Event":"CHoCH" if s["choch"] else "BOS",
          "Equity After Trade":equity,"Drawdown %":dd})
        eq_rows.append({"Date":x.Date.iloc[exit_i],"Equity":equity,"Drawdown %":dd})
        next_free=exit_i
    td=pd.DataFrame(trades); ed=pd.DataFrame(eq_rows)
    if td.empty:
        summary={"trade_count":0,"warning":"No qualifying causal SMC setups in this sample. Do not loosen rules automatically."}
    else:
        win=td[td["Net Return %"]>0]["R Multiple"].sum()
        loss=abs(td[td["Net Return %"]<=0]["R Multiple"].sum())
        summary={"trade_count":int(len(td)),
          "win_rate_pct":float((td["Net Return %"]>0).mean()*100),
          "profit_factor":float(win/loss) if loss>0 else float("inf"),
          "net_equity_return_pct":float(equity-100),
          "max_drawdown_pct":float(td["Drawdown %"].min()),
          "average_r":float(td["R Multiple"].mean()),
          "average_holding_candles":float(td["Holding Candles"].mean()),
          "sample_start":x.Date.iloc[0].date().isoformat(),
          "sample_end":x.Date.iloc[-1].date().isoformat(),
          "fee_pct_per_side":float(fee_pct_per_side),
          "entry_model":"OB retest + displacement" if require_ob_retest else "Next-session baseline + displacement",
          "warning":"Rule-based causal SMC proxy; confirmed pivots wait for right bars. OB retest is a candle-overlap proxy, not intraday execution. OHLC-only fills; no circuit-lock/queue modelling. Fixed 1% equity risk per trade; not investment advice."}
    return {
        "trades": td,
        "equity": ed,
        "summary": summary,
        "signal_diagnostics": {
            "raw_setup_signals": int(raw_setup_signals),
            "filter_passed_signals": int(filter_passed_signals),
            "filter_rejected_signals": int(filter_rejected_signals),
            "filter_evaluated": entry_allowed is not None,
        },
    }


def run_smc_backtest_ob_retest(data, **kwargs):
    """Experimental variant: wait for a bullish OB revisit before entry."""
    kwargs.pop("require_ob_retest", None)
    return run_smc_backtest(data, require_ob_retest=True, **kwargs)



def resample_smc_timeframe(data, timeframe):
    """Aggregate daily DSE OHLCV into completed weekly/monthly candles only."""
    x = _prepare(data)
    if x.empty or timeframe == "Daily":
        return x
    x = x.copy()
    x["Date"] = pd.to_datetime(x["Date"], utc=True)
    x = x.set_index("Date")
    rule = {"Weekly": "W-THU", "Monthly": "ME"}.get(timeframe)
    if rule is None:
        raise ValueError("timeframe must be Daily, Weekly, or Monthly")
    grouped = x.resample(rule, label="right", closed="right").agg({
        "Open": "first", "High": "max", "Low": "min",
        "Close": "last", "Volume": "sum"
    }).dropna(subset=["Open", "High", "Low", "Close", "Volume"])
    last_date = x.index.max()
    # Keep only buckets whose calendar close has passed in the source data.
    grouped = grouped.loc[grouped.index <= last_date]
    if timeframe == "Weekly" and last_date.weekday() < 3:
        # DSE week ends Thursday; a week without Thursday's close is incomplete.
        grouped = grouped.iloc[:-1]
    if timeframe == "Monthly" and last_date.normalize() < (last_date + pd.offsets.MonthEnd(0)).normalize():
        grouped = grouped.iloc[:-1]
    grouped = grouped.reset_index()
    grouped["Date"] = pd.to_datetime(grouped["Date"], utc=True)
    return grouped[COLS].reset_index(drop=True)


def causal_smc_trend_series(data, pivot_left=3, pivot_right=3):
    """Return a causal bullish/bearish/neutral structure state for each completed candle."""
    x = _prepare(data)
    if x.empty:
        return pd.DataFrame(columns=["Date", "Trend"])
    l, r = max(1, int(pivot_left)), max(1, int(pivot_right))
    last_hi = last_lo = np.nan
    trend = 0
    states = []
    for i in range(len(x)):
        p = i - r
        if p >= l:
            hi_window = x.High.iloc[p-l:p+r+1]
            lo_window = x.Low.iloc[p-l:p+r+1]
            if x.High.iloc[p] == hi_window.max() and (hi_window == x.High.iloc[p]).sum() == 1:
                last_hi = float(x.High.iloc[p])
            if x.Low.iloc[p] == lo_window.min() and (lo_window == x.Low.iloc[p]).sum() == 1:
                last_lo = float(x.Low.iloc[p])
        close = float(x.Close.iloc[i])
        if np.isfinite(last_hi) and close > last_hi:
            trend = 1
        elif np.isfinite(last_lo) and close < last_lo:
            trend = -1
        states.append(trend)
    return pd.DataFrame({"Date": x.Date, "Trend": states})


def align_causal_trend(lower_data, higher_data):
    """Map the latest completed higher-timeframe structure state onto lower candles."""
    lower = _prepare(lower_data)
    higher_state = causal_smc_trend_series(higher_data)
    if lower.empty or higher_state.empty:
        return np.zeros(len(lower), dtype=bool)
    left = lower[["Date"]].copy().sort_values("Date")
    right = higher_state.sort_values("Date")
    merged = pd.merge_asof(left, right, on="Date", direction="backward")
    return merged["Trend"].fillna(0).to_numpy(dtype=int) == 1


def summarize_smc_trade_slice(trades):
    """Recalculate compounded 1%-risk metrics for a chronological trade slice."""
    if trades is None or trades.empty:
        return {"Trades": 0, "Win Rate %": None, "Profit Factor": None,
                "Net Return %": None, "Max Drawdown %": None, "Average R": None}
    t = trades.sort_values(["Entry Date", "Exit Date"]).copy()
    r = pd.to_numeric(t["R Multiple"], errors="coerce").dropna()
    if r.empty:
        return {"Trades": 0, "Win Rate %": None, "Profit Factor": None,
                "Net Return %": None, "Max Drawdown %": None, "Average R": None}
    equity = 100.0
    peak = 100.0
    drawdowns = []
    for value in r:
        equity *= (1.0 + 0.01 * float(value))
        peak = max(peak, equity)
        drawdowns.append((equity / peak - 1.0) * 100.0)
    wins = r[r > 0].sum()
    losses = abs(r[r <= 0].sum())
    return {
        "Trades": int(len(r)),
        "Win Rate %": float((r > 0).mean() * 100.0),
        "Profit Factor": float(wins / losses) if losses > 0 else (float("inf") if wins > 0 else 0.0),
        "Net Return %": float(equity - 100.0),
        "Max Drawdown %": float(min(drawdowns)) if drawdowns else 0.0,
        "Average R": float(r.mean()),
    }


def audit_ohlcv_integrity(data):
    """Report raw OHLCV issues before cleaning/deduplication; never alters input."""
    required = set(COLS)
    if data is None or data.empty:
        return {"Rows": 0, "Invalid Date": 0, "Duplicate Dates": 0,
                "Conflicting Duplicate Dates": 0, "Invalid OHLCV": 0,
                "Negative Volume": 0}
    missing = sorted(required - set(data.columns))
    if missing:
        return {"Rows": int(len(data)), "Missing Columns": ", ".join(missing),
                "Invalid Date": None, "Duplicate Dates": None,
                "Conflicting Duplicate Dates": None, "Invalid OHLCV": None,
                "Negative Volume": None}
    x = data[COLS].copy()
    x["Date"] = pd.to_datetime(x["Date"], errors="coerce", utc=True)
    for col in COLS[1:]:
        x[col] = pd.to_numeric(x[col], errors="coerce")
    valid_date = x["Date"].notna()
    duplicate_mask = valid_date & x["Date"].duplicated(keep=False)
    conflicting = 0
    if duplicate_mask.any():
        for _, group in x.loc[duplicate_mask].groupby("Date"):
            values = group[["Open", "High", "Low", "Close", "Volume"]].drop_duplicates()
            if len(values) > 1:
                conflicting += 1
    prices = x[["Open", "High", "Low", "Close"]]
    valid_ohlc = (prices.notna().all(axis=1) & (prices > 0).all(axis=1) &
                  x["Volume"].notna() & (x["Volume"] >= 0) &
                  (x["High"] >= prices[["Open", "Low", "Close"]].max(axis=1)) &
                  (x["Low"] <= prices[["Open", "High", "Close"]].min(axis=1)))
    return {"Rows": int(len(x)), "Invalid Date": int((~valid_date).sum()),
            "Duplicate Dates": int(x.loc[valid_date, "Date"].duplicated(keep="first").sum()),
            "Conflicting Duplicate Dates": int(conflicting),
            "Invalid OHLCV": int((~valid_ohlc).sum()),
            "Negative Volume": int((x["Volume"] < 0).sum())}


def audit_backtest_execution(data, trades):
    """Check mechanical trade chronology and fills against the exact OHLCV frame."""
    x = _prepare(data)
    checks = {"Trades Checked": 0, "Entry Timing Errors": 0,
              "Entry Price Errors": 0, "Invalid Risk Levels": 0,
              "Date Order Errors": 0, "Overlapping Trades": 0}
    if trades is None or trades.empty or x.empty:
        return checks
    checks["Trades Checked"] = int(len(trades))
    date_to_i = {pd.Timestamp(d): i for i, d in enumerate(x["Date"])}
    previous_exit_i = -1
    for _, trade in trades.sort_values(["Entry Date", "Exit Date"]).iterrows():
        signal = pd.to_datetime(trade.get("Signal Date"), errors="coerce", utc=True)
        entry_date = pd.to_datetime(trade.get("Entry Date"), errors="coerce", utc=True)
        exit_date = pd.to_datetime(trade.get("Exit Date"), errors="coerce", utc=True)
        si, ei, xi = date_to_i.get(signal), date_to_i.get(entry_date), date_to_i.get(exit_date)
        if si is None or ei is None or xi is None or not (si < ei <= xi):
            checks["Date Order Errors"] += 1
            continue
        if ei != si + 1:
            checks["Entry Timing Errors"] += 1
        if not np.isclose(float(trade["Entry"]), float(x["Open"].iloc[ei]), rtol=1e-7, atol=1e-8):
            checks["Entry Price Errors"] += 1
        if not (float(trade["Stop"]) < float(trade["Entry"]) < float(trade["Target"])):
            checks["Invalid Risk Levels"] += 1
        if ei <= previous_exit_i:
            checks["Overlapping Trades"] += 1
        previous_exit_i = xi
    checks["Integrity Status"] = "PASS" if not any(v for k, v in checks.items() if k != "Trades Checked" and isinstance(v, int)) else "REVIEW"
    return checks
