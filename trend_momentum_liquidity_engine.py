"""Trend + Momentum + Liquidity candidate engine for DSE daily OHLCV.

Long-only, causal backtest:
- Trend: EMA(20) > EMA(50), close > EMA(20)
- Momentum: MACD(12, 26, 9) line > signal and histogram > 0
- Liquidity: volume > 20-session average AND turnover (close * volume)
  > 20-session average turnover
- Entry: first qualifying signal after a non-qualifying bar; next session open.
- Exit signal: close < EMA(20), or MACD line crosses below signal, or EMA20 < EMA50;
  execute at the following session open.
- Initial stop: entry open - 2 * ATR(14) measured on the signal candle.
- Stop is checked intraday; gap-through stop exits at the open.
- One position at a time; no shorting; maximum holding is a safety exit.

All indicator values used for a signal are from completed candles. No future data
is used to create entry/exit signals. This is an experimental candidate, not a
validated or recommended trading system.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

REQUIRED = ["Date", "Open", "High", "Low", "Close", "Volume"]


def _prepare(data: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    if data is None or data.empty or not set(REQUIRED).issubset(data.columns):
        return pd.DataFrame(columns=REQUIRED), {
            "input_rows": 0 if data is None else int(len(data)),
            "valid_rows": 0, "invalid_rows": 0, "duplicate_dates": 0,
        }
    x = data[REQUIRED].copy()
    x["Date"] = pd.to_datetime(x["Date"], utc=True, errors="coerce")
    for col in REQUIRED[1:]:
        x[col] = pd.to_numeric(x[col], errors="coerce")
    duplicate_dates = int(x["Date"].duplicated().sum())
    if duplicate_dates:
        raise ValueError(f"Duplicate dates found: {duplicate_dates}. Resolve the source-data issue before testing.")
    p = x[["Open", "High", "Low", "Close"]]
    valid = (
        x[REQUIRED].notna().all(axis=1)
        & p.gt(0).all(axis=1)
        & x["Volume"].ge(0)
        & x["High"].ge(p[["Open", "Low", "Close"]].max(axis=1))
        & x["Low"].le(p[["Open", "High", "Close"]].min(axis=1))
    )
    invalid_rows = int((~valid).sum())
    x = x.loc[valid].sort_values("Date").reset_index(drop=True)
    return x, {
        "input_rows": int(len(data)), "valid_rows": int(len(x)),
        "invalid_rows": invalid_rows, "duplicate_dates": duplicate_dates,
    }


def add_indicators(data: pd.DataFrame) -> pd.DataFrame:
    """Return causal EMA, MACD, ATR, volume and turnover indicators."""
    x, audit = _prepare(data)
    if x.empty:
        x.attrs["data_audit"] = audit
        return x
    x["EMA 20"] = x["Close"].ewm(span=20, adjust=False, min_periods=20).mean()
    x["EMA 50"] = x["Close"].ewm(span=50, adjust=False, min_periods=50).mean()
    ema12 = x["Close"].ewm(span=12, adjust=False, min_periods=12).mean()
    ema26 = x["Close"].ewm(span=26, adjust=False, min_periods=26).mean()
    x["MACD"] = ema12 - ema26
    x["MACD Signal"] = x["MACD"].ewm(span=9, adjust=False, min_periods=9).mean()
    x["MACD Histogram"] = x["MACD"] - x["MACD Signal"]

    prev_close = x["Close"].shift(1)
    tr = pd.concat([
        x["High"] - x["Low"],
        (x["High"] - prev_close).abs(),
        (x["Low"] - prev_close).abs(),
    ], axis=1).max(axis=1)
    x["ATR 14"] = tr.rolling(14, min_periods=14).mean()
    x["Average Volume 20"] = x["Volume"].rolling(20, min_periods=20).mean()
    x["Turnover"] = x["Close"] * x["Volume"]
    x["Average Turnover 20"] = x["Turnover"].rolling(20, min_periods=20).mean()

    x["Trend OK"] = (x["EMA 20"] > x["EMA 50"]) & (x["Close"] > x["EMA 20"])
    x["Momentum OK"] = (x["MACD"] > x["MACD Signal"]) & (x["MACD Histogram"] > 0)
    x["Liquidity OK"] = (
        (x["Volume"] > x["Average Volume 20"])
        & (x["Turnover"] > x["Average Turnover 20"])
    )
    x["Entry Setup"] = x["Trend OK"] & x["Momentum OK"] & x["Liquidity OK"]
    x["Entry Signal"] = x["Entry Setup"] & ~x["Entry Setup"].shift(1, fill_value=False)

    macd_bear_cross = (
        (x["MACD"] < x["MACD Signal"])
        & (x["MACD"].shift(1) >= x["MACD Signal"].shift(1))
    )
    x["Exit Signal"] = (x["Close"] < x["EMA 20"]) | macd_bear_cross | (x["EMA 20"] < x["EMA 50"])
    x.attrs["data_audit"] = audit
    return x


def _summary(trades: pd.DataFrame, equity: float, max_dd: float) -> dict:
    if trades.empty:
        return {
            "trade_count": 0, "win_rate_pct": None, "profit_factor": None,
            "net_equity_return_pct": 0.0, "max_drawdown_pct": 0.0,
            "average_r": None, "wins": 0, "losses": 0,
        }
    wins_mask = trades["Net Return %"] > 0
    gross_win_r = float(trades.loc[wins_mask, "R Multiple"].sum())
    gross_loss_r = abs(float(trades.loc[~wins_mask, "R Multiple"].sum()))
    pf = gross_win_r / gross_loss_r if gross_loss_r > 0 else (float("inf") if gross_win_r > 0 else 0.0)
    return {
        "trade_count": int(len(trades)),
        "wins": int(wins_mask.sum()),
        "losses": int((~wins_mask).sum()),
        "win_rate_pct": float(wins_mask.mean() * 100),
        "profit_factor": float(pf),
        "net_equity_return_pct": float(equity - 100.0),
        "max_drawdown_pct": float(max_dd),
        "average_r": float(trades["R Multiple"].mean()),
    }


def run_trend_momentum_liquidity(
    data: pd.DataFrame,
    *,
    max_holding: int = 30,
    fee_pct_per_side: float = 0.40,
    atr_stop_multiple: float = 2.0,
    risk_pct_per_trade: float = 1.0,
) -> dict:
    """Backtest the candidate and return indicators, trades, audit and summary."""
    x = add_indicators(data)
    audit = dict(x.attrs.get("data_audit", {}))
    if x.empty:
        return {"indicators": x, "trades": pd.DataFrame(), "summary": _summary(pd.DataFrame(), 100, 0),
                "data_audit": audit, "diagnostics": {"status": "NO_VALID_DATA"}}
    if max_holding < 1 or atr_stop_multiple <= 0 or risk_pct_per_trade <= 0:
        raise ValueError("Maximum holding, ATR stop multiple and risk per trade must be positive.")

    fee_fraction = max(0.0, float(fee_pct_per_side)) * 2.0 / 100.0
    equity, peak, max_dd = 100.0, 100.0, 0.0
    trades = []
    skipped_entry_no_next_bar = 0
    skipped_invalid_risk = 0
    position_free_after = -1

    # A signal is known only after its candle closes. Enter on the next candle open.
    signal_indices = x.index[x["Entry Signal"].fillna(False)].tolist()
    for signal_i in signal_indices:
        entry_i = signal_i + 1
        if entry_i >= len(x):
            skipped_entry_no_next_bar += 1
            continue
        if entry_i <= position_free_after:
            continue

        entry = float(x.at[entry_i, "Open"])
        atr_at_signal = float(x.at[signal_i, "ATR 14"])
        if not np.isfinite([entry, atr_at_signal]).all() or entry <= 0 or atr_at_signal <= 0:
            skipped_invalid_risk += 1
            continue
        stop = entry - float(atr_stop_multiple) * atr_at_signal
        risk_per_share = entry - stop
        if not np.isfinite(stop) or stop <= 0 or risk_per_share <= 0:
            skipped_invalid_risk += 1
            continue

        last_i = min(len(x) - 1, entry_i + int(max_holding) - 1)
        exit_i = None
        exit_price = None
        exit_reason = None

        for j in range(entry_i, last_i + 1):
            op, lo = float(x.at[j, "Open"]), float(x.at[j, "Low"])
            # Stop orders are active from the entry session.
            if op <= stop:
                exit_i, exit_price, exit_reason = j, op, "Gap below ATR stop"
                break
            if lo <= stop:
                exit_i, exit_price, exit_reason = j, stop, "ATR stop"
                break

            # Completed candle's exit signal is executed at the next session open.
            if bool(x.at[j, "Exit Signal"]) and j + 1 <= last_i:
                exit_i, exit_price, exit_reason = j + 1, float(x.at[j + 1, "Open"]), "Trend/Momentum Exit"
                break

        if exit_i is None:
            exit_i = last_i
            exit_price = float(x.at[last_i, "Close"])
            exit_reason = "Maximum Holding / End of Data"

        gross_return = exit_price / entry - 1.0
        net_return = gross_return - fee_fraction
        r_multiple = net_return / (risk_per_share / entry)
        equity *= 1.0 + (float(risk_pct_per_trade) / 100.0) * r_multiple
        peak = max(peak, equity)
        drawdown = (equity / peak - 1.0) * 100.0
        max_dd = min(max_dd, drawdown)

        trades.append({
            "Signal Date": x.at[signal_i, "Date"],
            "Entry Date": x.at[entry_i, "Date"],
            "Exit Date": x.at[exit_i, "Date"],
            "Direction": "Bullish",
            "Entry": entry, "Initial Stop": stop, "Exit": exit_price,
            "Gross Return %": gross_return * 100.0,
            "Net Return %": net_return * 100.0,
            "R Multiple": r_multiple,
            "Exit Reason": exit_reason,
            "Holding Sessions": int(exit_i - entry_i + 1),
            "Equity After Trade": equity,
            "Drawdown %": drawdown,
        })
        position_free_after = exit_i

    trade_df = pd.DataFrame(trades)
    summary = _summary(trade_df, equity, max_dd)
    diagnostics = {
        "status": "OK",
        "entry_signals": int(len(signal_indices)),
        "executed_trades": int(len(trade_df)),
        "skipped_entry_no_next_bar": int(skipped_entry_no_next_bar),
        "skipped_invalid_risk": int(skipped_invalid_risk),
        "entry_rules": "EMA20 > EMA50; Close > EMA20; MACD > Signal; Histogram > 0; Volume and Turnover > 20-session averages",
        "exit_rules": "Close < EMA20 OR bearish MACD cross OR EMA20 < EMA50; next-session open",
        "stop_rule": f"Entry - {float(atr_stop_multiple):g} x ATR14 at signal close",
    }
    return {"indicators": x, "trades": trade_df, "summary": summary,
            "data_audit": audit, "diagnostics": diagnostics}
