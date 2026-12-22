"""Causal, long-only daily backtest for DSE.

Research baseline inspired by trend-following, momentum breakouts and strict
risk control. Signals are calculated at a completed close; entries occur at
the next session open. This is a screening backtest, not execution simulation.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

REQUIRED = ["Date", "Open", "High", "Low", "Close", "Volume"]

def _prepare(data):
    if data is None or data.empty:
        return pd.DataFrame(columns=REQUIRED)
    x = data[REQUIRED].copy()
    x["Date"] = pd.to_datetime(x["Date"], errors="coerce", utc=True)
    for c in REQUIRED[1:]:
        x[c] = pd.to_numeric(x[c], errors="coerce")
    x = x.dropna(subset=REQUIRED).sort_values("Date").drop_duplicates("Date", keep="last")
    valid = ((x[["Open", "High", "Low", "Close"]] > 0).all(axis=1) &
             (x["Volume"] >= 0) &
             (x["High"] >= x[["Open", "Low", "Close"]].max(axis=1)) &
             (x["Low"] <= x[["Open", "High", "Close"]].min(axis=1)))
    return x.loc[valid].reset_index(drop=True)

def run_dse_backtest(data, breakout_lookback=20, volume_lookback=20,
                     volume_multiple=1.25, turnover_multiple=1.20, min_avg_turnover_tk=0.0, atr_period=14, stop_atr=2.0,
                     target_r=2.0, max_holding=30, risk_per_trade_pct=1.0,
                     fee_pct_per_side=0.0):
    """Run a walk-forward, long-only backtest with next-open entries.

    A buy candidate requires EMA20 > EMA50, close above the prior N-session
    high, and volume above the prior rolling median by the chosen multiple.
    Exits: intraday ATR stop/target (stop wins if both touched), close below
    EMA20, or maximum holding period. No short trades are simulated.
    """
    x = _prepare(data)
    empty = {"trades": pd.DataFrame(), "equity": pd.DataFrame(),
             "summary": {"trade_count": 0, "warning": "Insufficient valid candles."}}
    if len(x) < max(60, breakout_lookback + 5, volume_lookback + 5):
        return empty
    x["EMA20"] = x.Close.ewm(span=20, adjust=False).mean()
    x["EMA50"] = x.Close.ewm(span=50, adjust=False).mean()
    prev_close = x.Close.shift(1)
    tr = pd.concat([(x.High-x.Low), (x.High-prev_close).abs(),
                    (x.Low-prev_close).abs()], axis=1).max(axis=1)
    x["ATR"] = tr.ewm(alpha=1/max(1, atr_period), adjust=False).mean()
    x["PriorHigh"] = x.High.shift(1).rolling(breakout_lookback).max()
    x["TurnoverTk"] = x.Close * x.Volume
    x["PriorVolumeMedian"] = x.Volume.shift(1).rolling(volume_lookback).median()
    x["PriorTurnoverMedianTk"] = x.TurnoverTk.shift(1).rolling(volume_lookback).median()
    x["BuySignal"] = ((x.Close > x.PriorHigh) &
                      (x.Close > x.EMA20) & (x.EMA20 > x.EMA50) &
                      (x.Volume >= x.PriorVolumeMedian * float(volume_multiple)) &
                      (x.TurnoverTk >= x.PriorTurnoverMedianTk * float(turnover_multiple)) &
                      (x.PriorVolumeMedian > 0) &
                      (x.PriorTurnoverMedianTk >= float(min_avg_turnover_tk)) &
                      x.ATR.notna())

    trades = []
    equity_rows = []
    equity = 100.0
    peak = equity
    i = max(50, breakout_lookback + 1, volume_lookback + 1)
    fee_round_trip = max(0.0, float(fee_pct_per_side)) * 2.0 / 100.0
    risk_fraction = max(0.01, float(risk_per_trade_pct)) / 100.0

    while i < len(x) - 1:
        if not bool(x.iloc[i]["BuySignal"]):
            i += 1
            continue
        entry_i = i + 1
        entry_row = x.iloc[entry_i]
        entry = float(entry_row.Open)
        atr = float(x.iloc[i].ATR)
        stop = entry - float(stop_atr) * atr
        risk = entry - stop
        if not np.isfinite(entry) or not np.isfinite(risk) or risk <= 0:
            i += 1
            continue
        target = entry + float(target_r) * risk
        exit_i = None
        exit_price = None
        exit_reason = None
        last_i = min(len(x)-1, entry_i + int(max_holding) - 1)
        for j in range(entry_i, last_i + 1):
            bar = x.iloc[j]
            # Gap-aware stop/target fills. If both levels trade within a bar,
            # assume stop first: conservative OHLC-only treatment.
            if float(bar.Open) <= stop:
                exit_i, exit_price, exit_reason = j, float(bar.Open), "Gap below stop"
                break
            if float(bar.Open) >= target:
                exit_i, exit_price, exit_reason = j, target, "Target gap"
                break
            hit_stop = float(bar.Low) <= stop
            hit_target = float(bar.High) >= target
            if hit_stop and hit_target:
                exit_i, exit_price, exit_reason = j, stop, "Stop and target same candle (stop-first)"
                break
            if hit_stop:
                exit_i, exit_price, exit_reason = j, stop, "ATR stop"
                break
            if hit_target:
                exit_i, exit_price, exit_reason = j, target, "R-multiple target"
                break
            if float(bar.Close) < float(bar.EMA20):
                exit_i, exit_price, exit_reason = j, float(bar.Close), "Daily close below EMA20"
                break
        if exit_i is None:
            exit_i = last_i
            exit_price = float(x.iloc[last_i].Close)
            exit_reason = "Maximum holding period / end of data"
        gross_return = (exit_price / entry) - 1.0
        net_return = gross_return - fee_round_trip
        r_multiple = net_return / (risk / entry)
        equity *= (1.0 + risk_fraction * r_multiple)
        peak = max(peak, equity)
        drawdown = (equity / peak - 1.0) * 100.0
        trades.append({
            "Entry Date": x.iloc[entry_i].Date,
            "Exit Date": x.iloc[exit_i].Date,
            "Entry": entry, "Exit": exit_price, "Stop": stop, "Target": target,
            "Gross Return %": gross_return * 100.0,
            "Net Return %": net_return * 100.0,
            "R Multiple": r_multiple, "Exit Reason": exit_reason,
            "Holding Candles": exit_i-entry_i+1,
            "Equity After Trade": equity, "Drawdown %": drawdown
        })
        equity_rows.append({"Date": x.iloc[exit_i].Date, "Equity": equity,
                            "Drawdown %": drawdown})
        i = exit_i + 1

    trade_df = pd.DataFrame(trades)
    equity_df = pd.DataFrame(equity_rows)
    if trade_df.empty:
        summary = {"trade_count": 0, "warning": "No qualifying trades in this sample."}
    else:
        wins = trade_df[trade_df["Net Return %"] > 0]
        losses = trade_df[trade_df["Net Return %"] <= 0]
        gross_profit = wins["R Multiple"].sum()
        gross_loss = abs(losses["R Multiple"].sum())
        first_close, last_close = float(x.Close.iloc[0]), float(x.Close.iloc[-1])
        summary = {
            "trade_count": int(len(trade_df)),
            "win_rate_pct": float((trade_df["Net Return %"] > 0).mean()*100),
            "profit_factor": float(gross_profit/gross_loss) if gross_loss > 0 else (float("inf") if gross_profit > 0 else 0.0),
            "max_drawdown_pct": float(trade_df["Drawdown %"].min()),
            "net_equity_return_pct": float((equity/100.0-1.0)*100),
            "buy_hold_return_pct": float((last_close/first_close-1.0)*100),
            "average_r": float(trade_df["R Multiple"].mean()),
            "average_holding_candles": float(trade_df["Holding Candles"].mean()),
            "sample_start": x.Date.iloc[0].date().isoformat(),
            "sample_end": x.Date.iloc[-1].date().isoformat(),
            "risk_per_trade_pct": float(risk_per_trade_pct),
            "fee_pct_per_side": float(fee_pct_per_side),
            "warning": "OHLC-only simulation; stop-first when stop and target touch in one candle. Brokerage, slippage, circuit-lock fills and corporate-action quality must be reviewed."
        }
    return {"trades": trade_df, "equity": equity_df, "summary": summary}
