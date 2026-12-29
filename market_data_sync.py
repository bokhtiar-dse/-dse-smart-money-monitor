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


def _normalize_live_quote_row(row, symbol, source):
    """Normalize one source row into a quote without fabricating OHLC values."""
    if hasattr(row, "to_dict"):
        row = row.to_dict()
    row = {
        str(key).strip().lower().replace(" ", "_"): value
        for key, value in dict(row).items()
    }
    def pick(*names):
        for name in names:
            value = row.get(name) if hasattr(row, "get") else None
            try:
                number = float(str(value).replace(",", "").strip())
                if math.isfinite(number):
                    return number
            except (TypeError, ValueError):
                pass
        return None
    code = None
    for name in ("symbol", "code", "trading_code", "tradingcode", "instrument_code", "scrip", "st"):
        value = row.get(name) if hasattr(row, "get") else None
        if value is not None and str(value).strip():
            code = str(value).strip().upper()
            break
    if code != str(symbol).strip().upper():
        return None
    ltp = pick("ltp", "lastprice", "last_price", "last", "close", "closeprice")
    high = pick("high", "day_high")
    low = pick("low", "day_low")
    if ltp is None or ltp <= 0 or (high is not None and high < ltp) or (low is not None and low > ltp):
        return None
    if high is not None and low is not None and high < low:
        return None
    return {
        "symbol": str(symbol).strip().upper(), "ltp": float(ltp),
        "high": float(high) if high is not None else None,
        "low": float(low) if low is not None else None,
        "volume": pick("volume", "vol", "total_volume", "totaltradedvolume"),
        "trade_count": pick("trade", "trades", "totaltrades", "number_of_trades"),
        "traded_value": pick("value", "val", "total_value", "traded_value", "valuemn"),
        "source": source,
    }


def _quote_freshness_status(fetched_at):
    """Classify quote freshness and regular DSE trading-session state."""
    from zoneinfo import ZoneInfo
    now_utc = datetime.now(timezone.utc)
    if fetched_at is None:
        return "STALE", None, "Source timestamp unavailable"
    if fetched_at.tzinfo is None:
        fetched_at = fetched_at.replace(tzinfo=timezone.utc)
    age = max(0.0, (now_utc - fetched_at.astimezone(timezone.utc)).total_seconds())
    bd_now = now_utc.astimezone(ZoneInfo("Asia/Dhaka"))
    market_open = (
        bd_now.weekday() in (6, 0, 1, 2, 3)
        and (bd_now.hour, bd_now.minute) >= (10, 0)
        and (bd_now.hour, bd_now.minute) <= (14, 30)
    )
    if age > 60:
        return "STALE", age, "Quote older than 60 seconds"
    if not market_open:
        return "MARKET CLOSED", age, "Outside regular DSE trading hours"
    return "LIVE", age, "Fresh source response"


def get_live_quote(symbol):
    """Selected-symbol quote: DSE primary, AmarStock backup; read-only, never persisted."""
    import logging
    from zoneinfo import ZoneInfo
    symbol = str(symbol).strip().upper()
    if not symbol:
        return {"symbol": symbol, "status": "UNAVAILABLE", "reason": "Empty symbol"}
    errors = []
    try:
        from bdshare import get_current_trade_data, fetched_at
        frame = get_current_trade_data(symbol)
        if frame is not None and len(frame):
            quote_frame = frame.copy() if isinstance(frame, pd.DataFrame) else pd.DataFrame(frame)
            quote_frame.columns = [str(c).strip().lower().replace(" ", "_") for c in quote_frame.columns]
            code_col = next((c for c in ("symbol", "code", "trading_code", "tradingcode", "instrument_code") if c in quote_frame.columns), None)
            if code_col is None:
                quote_frame = quote_frame.reset_index()
                quote_frame.columns = [str(c).strip().lower().replace(" ", "_") for c in quote_frame.columns]
                code_col = next((c for c in ("symbol", "code", "trading_code", "tradingcode", "instrument_code") if c in quote_frame.columns), None)
            matched = quote_frame[quote_frame[code_col].astype(str).str.strip().str.upper().eq(symbol)] if code_col else pd.DataFrame()
            if not matched.empty:
                quote = _normalize_live_quote_row(matched.iloc[0], symbol, "DSE")
                stamp = fetched_at(frame)
                if quote:
                    status, age, reason = _quote_freshness_status(stamp)
                    if status != "STALE":
                        quote.update({"status": status, "age_seconds": age, "reason": reason,
                                      "fetched_at": stamp.isoformat() if stamp else None})
                        return quote
                    errors.append("DSE quote stale")
                else:
                    errors.append("DSE quote failed price validation")
            else:
                errors.append("DSE symbol missing from quote response")
        else:
            errors.append("DSE returned no quote")
    except Exception as exc:
        logging.warning("DSE live quote failed for %s: %s", symbol, exc)
        errors.append("DSE: " + str(exc)[:120])

    try:
        import requests
        from datetime import datetime
        response = requests.get(
            "https://www.amarstock.com/LatestPrice",
            headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json, text/plain, */*"},
            timeout=8,
        )
        response.raise_for_status()
        payload = response.json()
        items = payload if isinstance(payload, list) else payload.get("data", []) if isinstance(payload, dict) else []
        if isinstance(items, dict):
            items = items.get("data", items.get("items", []))
        match = next((item for item in items if isinstance(item, dict) and str(
            item.get("Code") or item.get("st") or item.get("trading_code") or item.get("Symbol") or item.get("symbol") or ""
        ).strip().upper() == symbol), None)
        if match:
            quote = _normalize_live_quote_row(match, symbol, "AmarStock")
            if quote:
                stamp = None
                try:
                    from email.utils import parsedate_to_datetime
                    if response.headers.get("Date"):
                        stamp = parsedate_to_datetime(response.headers["Date"])
                except Exception:
                    stamp = None
                if stamp is None:
                    stamp = datetime.now(timezone.utc)
                status, age, reason = _quote_freshness_status(stamp)
                quote.update({"status": status, "age_seconds": age, "reason": reason,
                              "fetched_at": stamp.isoformat()})
                return quote
        errors.append("AmarStock quote missing or invalid")
    except Exception as exc:
        logging.warning("AmarStock live quote failed for %s: %s", symbol, exc)
        errors.append("AmarStock: " + str(exc)[:120])
    return {"symbol": symbol, "status": "UNAVAILABLE",
            "reason": " | ".join(errors) or "No verified quote from either source",
            "source": None}
