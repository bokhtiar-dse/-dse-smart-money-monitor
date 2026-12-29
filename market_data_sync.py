"""DSE public-feed helpers for provisional chart candles and verified EOD sync.

The live helper is read-only: provisional data is never written to Supabase.
The scheduled EOD script is the only path that persists DSE-fetched candles.
"""
from datetime import datetime, timezone
from functools import lru_cache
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


@lru_cache(maxsize=512)
def _get_verified_same_day_open(symbol, trade_date):
    """Fetch the source-reported Open once per symbol and DSE trading date."""
    from bdshare import get_historical_data, BDShareError

    try:
        history_raw = get_historical_data(
            start=trade_date,
            end=trade_date,
            code=symbol,
        )
    except BDShareError as exc:
        # DSE's historical endpoint is a day-end archive and may not yet
        # contain today's row. Treat that as "Open not published yet" so
        # the separately verified live quote can still be displayed.
        raise LookupError(
            f"No verified same-day Open for {symbol} on {trade_date}: {exc}"
        ) from exc
    history = normalize_dse_history(history_raw, default_symbol=symbol)
    history = history[history["Date"].eq(trade_date)]
    if history.empty:
        # lru_cache does not retain exceptions, so a later poll can retry once
        # DSE publishes the same-day historical Open.
        raise LookupError(f"No verified same-day Open for {symbol} on {trade_date}")
    return float(history.iloc[-1]["Open"])


def get_live_daily_candle(symbol):
    """Build an in-memory provisional daily candle from a fresh DSE quote + verified same-day Open.

    DSE's live quote feed supplies LTP, High, Low and Volume, but not a dependable
    Open. The Open is therefore accepted only from DSE's same-day historical OHLCV
    response. If any required source value is absent, no candle is returned.
    This function never writes to persistent storage.
    """
    symbol = str(symbol).strip().upper()
    empty = pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
    if not symbol:
        return empty

    from bdshare import get_current_trade_data, get_historical_data, fetched_at

    quote_frame = get_current_trade_data(symbol)
    if quote_frame is None or len(quote_frame) == 0:
        return empty

    fetched = fetched_at(quote_frame)
    if fetched is None:
        return empty
    if fetched.tzinfo is None:
        fetched = fetched.replace(tzinfo=timezone.utc)
    age_seconds = (datetime.now(timezone.utc) - fetched.astimezone(timezone.utc)).total_seconds()
    # The selected-symbol fragment polls every 5 seconds. Reject old snapshots;
    # fetched_at is retrieval time, not the exchange's original tick time.
    if age_seconds < -15 or age_seconds > 60:
        return empty

    today = datetime.now(timezone.utc).astimezone(
        __import__("zoneinfo").ZoneInfo("Asia/Dhaka")
    ).date()

    quote = quote_frame.copy() if isinstance(quote_frame, pd.DataFrame) else pd.DataFrame(quote_frame)
    quote.columns = [str(column).strip().lower().replace(" ", "_") for column in quote.columns]
    symbol_aliases = ("symbol", "code", "trading_code", "tradingcode", "instrument_code")
    symbol_column = next((name for name in symbol_aliases if name in quote.columns), None)
    if symbol_column is None:
        quote = quote.reset_index()
        quote.columns = [str(column).strip().lower().replace(" ", "_") for column in quote.columns]
        symbol_column = next((name for name in symbol_aliases if name in quote.columns), None)
    if symbol_column is None:
        return empty

    quote = quote[
        quote[symbol_column].astype(str).str.strip().str.upper().eq(symbol)
    ]
    if quote.empty:
        return empty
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
    volume = number("volume", "vol", "total_volume", "total_traded_volume")
    trade_count = number("trade", "trades", "number_of_trades")
    traded_value = number("value", "total_value", "traded_value")

    # Prefer an explicitly published DSE live Open when present. Some quote
    # responses omit it; in that case accept Open only from DSE history for
    # this exact date and symbol. Never infer Open from LTP or yesterday's close.
    opening = number("open", "day_open", "opening_price")
    if opening is None:
        try:
            opening = _get_verified_same_day_open(symbol, today.isoformat())
        except LookupError:
            # The DSE live quote has no verified Open field. Preserve the
            # independently verified quote so the chart can show a live-price
            # line without fabricating an OHLC candle.
            quote_values_valid = (
                ltp is not None and high is not None and low is not None
                and ltp > 0 and high >= ltp and low <= ltp and high >= low
                and (volume is None or volume >= 0)
            )
            if quote_values_valid:
                empty.attrs["live_status"] = (
                    f"Live quote available for {today.isoformat()}, "
                    "but DSE has not published a verified same-day Open."
                )
                empty.attrs["live_quote"] = {
                    "symbol": symbol,
                    "date": today.isoformat(),
                    "ltp": float(ltp),
                    "high": float(high),
                    "low": float(low),
                    "volume": float(volume) if volume is not None else None,
                    "trade_count": int(trade_count) if trade_count is not None else None,
                    "traded_value": float(traded_value) if traded_value is not None else None,
                }
            else:
                empty.attrs["live_status"] = (
                    "Live quote is incomplete or failed OHLC/volume validation."
                )
            return empty

    if any(value is None for value in (opening, ltp, high, low, volume)):
        empty.attrs["live_status"] = "Live quote is missing a required OHLCV value."
        return empty
    if (
        opening <= 0 or ltp <= 0
        or high < max(opening, ltp)
        or low > min(opening, ltp)
        or high < low or volume < 0
    ):
        return empty

    return pd.DataFrame([{
        "Date": pd.Timestamp(today.isoformat(), tz="UTC"),
        "Open": opening,
        "High": high,
        "Low": low,
        "Close": ltp,
        "Volume": volume,
    }])
