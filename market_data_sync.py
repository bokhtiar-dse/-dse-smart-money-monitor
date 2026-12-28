"""DSE public-feed helpers for provisional chart candles and verified EOD sync.

The live helper is read-only: provisional data is never written to Supabase.
The scheduled EOD script is the only path that persists DSE-fetched candles.
"""
from datetime import datetime, timezone
import math

import pandas as pd


OHLCV_COLUMNS = ["Date", "Symbol", "Open", "High", "Low", "Close", "Volume"]


def normalize_dse_history(raw, default_symbol=None):
    """Normalize bdshare historical output without inventing missing fields."""
    if raw is None:
        return pd.DataFrame(columns=OHLCV_COLUMNS)
    frame = raw.copy() if isinstance(raw, pd.DataFrame) else pd.DataFrame(raw)
    if frame.empty:
        return pd.DataFrame(columns=OHLCV_COLUMNS)

    lowered = {str(column).strip().lower(): column for column in frame.columns}
    if not any(name in lowered for name in ("date", "trade_date", "datetime")):
        frame = frame.reset_index()
        lowered = {str(column).strip().lower(): column for column in frame.columns}

    aliases = {
        "Date": ("date", "trade_date", "datetime", "index"),
        "Symbol": ("symbol", "code", "trading_code"),
        "Open": ("open", "o"),
        "High": ("high", "h"),
        "Low": ("low", "l"),
        "Close": ("close", "c"),
        "Volume": ("volume", "vol", "v"),
    }
    result = pd.DataFrame(index=frame.index)
    for target, names in aliases.items():
        source = next((lowered[name] for name in names if name in lowered), None)
        if source is not None:
            result[target] = frame[source]
    if "Symbol" not in result.columns and default_symbol:
        result["Symbol"] = str(default_symbol).strip().upper()

    if not set(OHLCV_COLUMNS).issubset(result.columns):
        return pd.DataFrame(columns=OHLCV_COLUMNS)

    result["Date"] = pd.to_datetime(result["Date"], errors="coerce").dt.strftime("%Y-%m-%d")
    result["Symbol"] = result["Symbol"].astype(str).str.strip().str.upper()
    for column in ("Open", "High", "Low", "Close", "Volume"):
        result[column] = pd.to_numeric(result[column], errors="coerce")

    result = result.dropna(subset=OHLCV_COLUMNS)
    result = result[result["Symbol"].ne("") & result["Symbol"].ne("NAN")]
    return result[OHLCV_COLUMNS].drop_duplicates(["Symbol", "Date"], keep="last").reset_index(drop=True)


def valid_ohlcv_mask(frame):
    """Return a boolean mask for structurally valid, source-complete OHLCV rows."""
    if frame is None or frame.empty:
        return pd.Series(dtype=bool)
    required = ["Open", "High", "Low", "Close", "Volume"]
    if not set(required).issubset(frame.columns):
        return pd.Series(False, index=frame.index)
    numeric = frame[required].apply(pd.to_numeric, errors="coerce")
    finite = numeric.apply(
        lambda column: column.map(
            lambda value: bool(pd.notna(value) and math.isfinite(float(value)))
        )
    ).all(axis=1)
    return (
        finite
        & (numeric[["Open", "High", "Low", "Close"]] > 0).all(axis=1)
        & (numeric["Volume"] >= 0)
        & (numeric["High"] >= numeric[["Open", "Low", "Close"]].max(axis=1))
        & (numeric["Low"] <= numeric[["Open", "High", "Close"]].min(axis=1))
    )


def get_live_daily_candle(symbol):
    """Build an in-memory provisional daily candle from DSE's current quote + today's OHLC.

    It intentionally returns no candle unless DSE provides today's opening price
    and a fresh quote snapshot. This function never writes to persistent storage.
    """
    symbol = str(symbol).strip().upper()
    if not symbol:
        return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])

    from bdshare import get_current_trade_data, get_historical_data, fetched_at

    # bdshare exposes the current market snapshot as a no-argument call.
    # Filter the returned all-market table to the requested symbol below.
    quote_frame = get_current_trade_data()
    if quote_frame is None or len(quote_frame) == 0:
        return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])

    fetched = fetched_at(quote_frame)
    if fetched is None:
        return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
    if fetched.tzinfo is None:
        fetched = fetched.replace(tzinfo=timezone.utc)
    age_seconds = (datetime.now(timezone.utc) - fetched.astimezone(timezone.utc)).total_seconds()
    if age_seconds < -30 or age_seconds > 180:
        return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])

    today = datetime.now(timezone.utc).astimezone(
        __import__("zoneinfo").ZoneInfo("Asia/Dhaka")
    ).date()
    quote = quote_frame.copy() if isinstance(quote_frame, pd.DataFrame) else pd.DataFrame(quote_frame)
    quote.columns = [str(column).strip().lower() for column in quote.columns]
    symbol_column = next((name for name in ("symbol", "code", "trading_code") if name in quote.columns), None)
    if symbol_column is None:
        quote = quote.reset_index()
        quote.columns = [str(column).strip().lower() for column in quote.columns]
        symbol_column = next((name for name in ("symbol", "code", "trading_code") if name in quote.columns), None)
    if symbol_column is None:
        return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
    quote = quote[quote[symbol_column].astype(str).str.strip().str.upper().eq(symbol)]
    if quote.empty:
        return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
    q = quote.iloc[0]

    def number(*names):
        for name in names:
            try:
                value = float(q[name])
                if math.isfinite(value):
                    return value
            except (KeyError, TypeError, ValueError):
                continue
        return None

    ltp = number("ltp", "last_price", "last")
    high = number("high", "day_high")
    low = number("low", "day_low")
    volume = number("volume", "vol", "total_volume")
    opening = number("open", "day_open")

    # Some live quote payloads omit Open. In that case, use only the
    # exchange's same-day historical Open; never substitute YCP or infer it.
    if opening is None:
        history_raw = get_historical_data(today.isoformat(), today.isoformat(), symbol)
        history = normalize_dse_history(history_raw, default_symbol=symbol)
        history = history[history["Date"].eq(today.isoformat())]
        if history.empty:
            return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
        opening = float(history.iloc[-1]["Open"])

    if any(value is None for value in (opening, ltp, high, low, volume)):
        return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
    if opening <= 0 or ltp <= 0 or high < max(opening, ltp) or low > min(opening, ltp) or high < low or volume < 0:
        return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])

    return pd.DataFrame([{
        "Date": pd.Timestamp(today.isoformat(), tz="UTC"),
        "Open": opening,
        "High": high,
        "Low": low,
        "Close": ltp,
        "Volume": volume,
    }])
