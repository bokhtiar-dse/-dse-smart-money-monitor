"""StockNow market data ingestion and Market Summary calculations.

StockNow is the upstream source for market/index/sector/fundamental data.
Snapshots and index/sector candles are persisted separately from Core SMC OHLCV.
"""
import hashlib
import json
import logging
import time
from datetime import datetime, timezone
from urllib.parse import quote

import pandas as pd
import requests

from storage import supabase_client

BASE_URL = "https://stocknow.com.bd/api/v1"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; DSESmartMoneyMonitor/1.0)",
    "Accept": "application/json,text/plain,*/*",
    "Origin": "https://stocknow.com.bd",
    "Referer": "https://stocknow.com.bd/",
}
LIVE_TTL = 60
FUNDAMENTALS_TTL = 6 * 3600
SECTORS_TTL = 24 * 3600
HISTORY_TTL = 24 * 3600


def _get_json(path, params=None):
    last_error = None
    for attempt in range(3):
        try:
            response = requests.get(
                f"{BASE_URL}/{path.lstrip('/')}",
                params=params,
                headers=HEADERS,
                timeout=25,
            )
            response.raise_for_status()
            return response.json()
        except Exception as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"StockNow API {path} failed: {last_error}")


def _cache_key(data_type, symbol="*"):
    return f"stocknow:{data_type}:{symbol}"


def _read_snapshot(client, data_type, symbol="*"):
    response = client.table("market_data_snapshots").select(
        "payload,fetched_at,source_updated_at,data_hash"
    ).eq("cache_key", _cache_key(data_type, symbol)).limit(1).execute()
    rows = response.data or []
    return rows[0] if rows else None


def _save_snapshot(client, data_type, payload, symbol="*", source_updated_at=None):
    packed = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str)
    record = {
        "cache_key": _cache_key(data_type, symbol),
        "data_type": data_type,
        "symbol": symbol,
        "payload": payload,
        "source_updated_at": source_updated_at,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "data_hash": hashlib.sha256(packed.encode("utf-8")).hexdigest(),
    }
    client.table("market_data_snapshots").upsert(
        record, on_conflict="cache_key"
    ).execute()


def _fetch_snapshot(client, data_type, path, ttl, symbol="*", params=None):
    cached = _read_snapshot(client, data_type, symbol)
    if cached:
        try:
            age = time.time() - pd.Timestamp(cached["fetched_at"]).timestamp()
        except Exception:
            age = ttl + 1
        if age <= ttl:
            return cached["payload"], "Supabase cache", age
    try:
        payload = _get_json(path, params=params)
        source_time = None
        if isinstance(payload, dict):
            source_time = (
                payload.get("updated_at") or payload.get("updatedAt")
                or payload.get("timestamp") or payload.get("as_of")
            )
        _save_snapshot(client, data_type, payload, symbol, source_time)
        return payload, "StockNow live API", 0
    except Exception:
        if cached:
            logging.exception("StockNow fetch failed; using persisted stale %s", data_type)
            try:
                age = time.time() - pd.Timestamp(cached["fetched_at"]).timestamp()
            except Exception:
                age = None
            return cached["payload"], "Supabase stale cache", age
        raise


def _unwrap_rows(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("data", "result", "items", "rows", "instruments", "sectors", "fundamentals"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
            if isinstance(value, dict):
                if value and all(isinstance(v, dict) for v in value.values()):
                    return [dict(v, symbol=k) for k, v in value.items()]
                return _unwrap_rows(value)
        if payload and all(isinstance(v, dict) for v in payload.values()):
            return [dict(v, symbol=k) for k, v in payload.items()]
    return []


def _pick(row, names):
    if not isinstance(row, dict):
        return None
    lowered = {str(k).lower().replace("_", "").replace(" ", ""): v for k, v in row.items()}
    for name in names:
        key = name.lower().replace("_", "").replace(" ", "")
        if key in lowered and lowered[key] not in (None, ""):
            return lowered[key]
    return None


def _symbol(row):
    value = _pick(row, ("symbol", "ticker", "trading_code", "tradingCode", "code", "instrument"))
    return str(value).strip().upper() if value is not None else ""


def _as_number(value):
    try:
        if value is None or value == "":
            return None
        result = float(str(value).replace(",", "").replace("%", "").strip())
        return result if pd.notna(result) else None
    except Exception:
        return None


def _to_date(value):
    if value is None:
        return None
    try:
        if isinstance(value, (int, float)):
            stamp = float(value)
            if stamp > 1e12:
                stamp /= 1000
            return pd.to_datetime(stamp, unit="s", utc=True).date().isoformat()
        return pd.to_datetime(value, utc=True, errors="raise").date().isoformat()
    except Exception:
        return None


def _fetch_fundamentals_snapshot(client):
    """Store fundamentals per ticker so the bulk JSON never exceeds API body limits."""
    cached_rows, offset = [], 0
    while True:
        response = client.table("market_data_snapshots").select(
            "symbol,payload,fetched_at"
        ).eq("data_type", "fundamentals").order("symbol").range(
            offset, offset + 999
        ).execute()
        batch = response.data or []
        cached_rows.extend(batch)
        if len(batch) < 1000:
            break
        offset += 1000
    if cached_rows:
        try:
            age = time.time() - max(
                pd.Timestamp(row["fetched_at"]).timestamp() for row in cached_rows
            )
        except Exception:
            age = FUNDAMENTALS_TTL + 1
        if age <= FUNDAMENTALS_TTL:
            return {row["symbol"]: row["payload"] for row in cached_rows}, "Supabase cache", age

    try:
        payload = _get_json("fundamentals")
        if isinstance(payload, dict) and isinstance(payload.get("data"), dict):
            payload = payload["data"]
        if isinstance(payload, dict):
            mapping = {
                str(symbol).strip().upper(): fields
                for symbol, fields in payload.items() if isinstance(fields, dict)
            }
        else:
            mapping = {
                _symbol(row): row for row in _unwrap_rows(payload)
                if isinstance(row, dict) and _symbol(row)
            }
        if not mapping:
            raise RuntimeError("StockNow fundamentals response had no ticker records.")
        fetched_at = datetime.now(timezone.utc).isoformat()
        records = [
            {
                "cache_key": _cache_key("fundamentals", symbol),
                "data_type": "fundamentals",
                "symbol": symbol,
                "payload": fields,
                "fetched_at": fetched_at,
                "data_hash": hashlib.sha256(
                    json.dumps(fields, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
                ).hexdigest(),
            }
            for symbol, fields in mapping.items()
        ]
        for start in range(0, len(records), 100):
            client.table("market_data_snapshots").upsert(
                records[start:start + 100], on_conflict="cache_key"
            ).execute()
        return mapping, "StockNow live API", 0
    except Exception:
        if cached_rows:
            logging.exception("StockNow fundamentals refresh failed; using persisted per-symbol cache")
            return {row["symbol"]: row["payload"] for row in cached_rows}, "Supabase stale cache", age
        raise


def _history_rows(payload):
    # StockNow daily history is six parallel arrays:
    # [opens, highs, lows, closes, volumes, unix_timestamps(seconds)].
    if isinstance(payload, list) and len(payload) >= 6 and all(
        isinstance(x, (list, tuple)) for x in payload[:6]
    ):
        opens, highs, lows, closes, volumes, times = payload[:6]
        n = min(len(opens), len(highs), len(lows), len(closes), len(volumes), len(times))
        return [
            {"time": times[i], "open": opens[i], "high": highs[i],
             "low": lows[i], "close": closes[i], "volume": volumes[i]}
            for i in range(n)
        ]
    if isinstance(payload, dict):
        root = payload.get("data", payload)
        if isinstance(root, list) and len(root) >= 6 and all(
            isinstance(x, (list, tuple)) for x in root[:6]
        ):
            opens, highs, lows, closes, volumes, times = root[:6]
            n = min(len(opens), len(highs), len(lows), len(closes), len(volumes), len(times))
            return [
                {"time": times[i], "open": opens[i], "high": highs[i],
                 "low": lows[i], "close": closes[i], "volume": volumes[i]}
                for i in range(n)
            ]
        if isinstance(root, dict) and all(k in root for k in ("t", "o", "h", "l", "c")):
            times = root.get("t") or []
            opens, highs = root.get("o") or [], root.get("h") or []
            lows, closes = root.get("l") or [], root.get("c") or []
            volumes = root.get("v") or [None] * len(times)
            return [
                {"time": times[i], "open": opens[i], "high": highs[i],
                 "low": lows[i], "close": closes[i],
                 "volume": volumes[i] if i < len(volumes) else None}
                for i in range(min(len(times), len(opens), len(highs), len(lows), len(closes)))
            ]
    rows = _unwrap_rows(payload)
    return [row for row in rows if isinstance(row, dict)]


def _normalise_history(payload):
    records = []
    for row in _history_rows(payload):
        date_value = _pick(row, ("date", "datetime", "time", "timestamp", "trade_date"))
        day = _to_date(date_value)
        open_ = _as_number(_pick(row, ("open", "o")))
        high = _as_number(_pick(row, ("high", "h")))
        low = _as_number(_pick(row, ("low", "l")))
        close = _as_number(_pick(row, ("close", "c", "ltp")))
        volume = _as_number(_pick(row, ("volume", "v")))
        if day and "2000-01-01" <= day <= "2035-12-31" and None not in (open_, high, low, close):
            # Reject malformed bars (e.g. epoch timestamps accidentally parsed as prices).
            if high < max(open_, low, close) or low > min(open_, high, close):
                continue
            if max(abs(open_), abs(high), abs(low), abs(close)) > 100000:
                continue
            records.append({
                "trade_date": day, "open": open_, "high": high,
                "low": low, "close": close, "volume": volume,
            })
    if not records:
        return []
    frame = pd.DataFrame(records).drop_duplicates("trade_date", keep="last")
    return frame.sort_values("trade_date").to_dict("records")


def _save_reference_history(client, symbol, instrument_type, payload, source="StockNow"):
    rows = _normalise_history(payload)
    if not rows:
        # Keep the raw source response for diagnosis; never persist malformed candles.
        _save_snapshot(client, "history_raw", payload, symbol)
        return 0
    records = [
        {
            "symbol": symbol,
            **row,
            "instrument_type": instrument_type,
            "source": source,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        }
        for row in rows
    ]
    for start in range(0, len(records), 500):
        client.table("market_reference_candles").upsert(
            records[start:start + 500], on_conflict="symbol,trade_date"
        ).execute()
    return len(records)


def _fetch_dsex_history_from_dse():
    """Fallback to DSE's historical archive through the installed bdshare client."""
    from bdshare import get_historical_data
    end_date = pd.Timestamp.now(tz="Asia/Dhaka").date().isoformat()
    frame = get_historical_data(
        start="2010-01-01", end=end_date, code="DSEX"
    )
    if frame is None or frame.empty:
        return []
    data = frame.reset_index()
    date_col = next((c for c in data.columns if str(c).lower() in ("date", "index")), data.columns[0])
    rename = {
        "open": "open", "high": "high", "low": "low", "close": "close",
        "volume": "volume", "trade_date": "date",
    }
    data = data.rename(columns=rename)
    if date_col not in data.columns:
        date_col = data.columns[0]
    records = []
    for _, row in data.iterrows():
        records.append({
            "date": row.get(date_col),
            "open": row.get("open"),
            "high": row.get("high"),
            "low": row.get("low"),
            "close": row.get("close"),
            "volume": row.get("volume"),
        })
    return records


def _load_reference_history(client, symbols):
    if not symbols:
        return {}
    result = {}
    for symbol in symbols:
        rows, offset = [], 0
        while True:
            response = client.table("market_reference_candles").select(
                "trade_date,open,high,low,close,volume,instrument_type"
            ).eq("symbol", symbol).order("trade_date").range(offset, offset + 999).execute()
            batch = response.data or []
            rows.extend(batch)
            if len(batch) < 1000:
                break
            offset += 1000
        if rows:
            frame = pd.DataFrame(rows)
            frame["trade_date"] = pd.to_datetime(frame["trade_date"], errors="coerce")
            frame = frame.dropna(subset=["trade_date", "close"]).sort_values("trade_date")
            result[symbol] = frame
    return result


def _period_frame(frame, timeframe):
    x = frame.set_index("trade_date").sort_index()
    if timeframe == "Weekly":
        x = x.resample("W-FRI").agg({
            "open": "first", "high": "max", "low": "min",
            "close": "last", "volume": "sum",
        }).dropna(subset=["close"])
    elif timeframe == "Monthly":
        x = x.resample("ME").agg({
            "open": "first", "high": "max", "low": "min",
            "close": "last", "volume": "sum",
        }).dropna(subset=["close"])
    return x


def _trend_and_rsi(frame, timeframe):
    x = _period_frame(frame, timeframe)
    close = pd.to_numeric(x["close"], errors="coerce").dropna()
    if len(close) < 16:
        return "Insufficient history", None, None
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    rs = gain / loss.replace(0, float("nan"))
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.where(loss != 0, 100.0)
    ema20 = close.ewm(span=20, adjust=False).mean()
    if close.iloc[-1] > ema20.iloc[-1] and ema20.iloc[-1] > ema20.iloc[-2]:
        trend = "Bullish"
    elif close.iloc[-1] < ema20.iloc[-1] and ema20.iloc[-1] < ema20.iloc[-2]:
        trend = "Bearish"
    else:
        trend = "Sideways"
    previous = close.iloc[-2]
    change = ((close.iloc[-1] / previous) - 1) * 100 if previous else None
    value = float(rsi.iloc[-1]) if pd.notna(rsi.iloc[-1]) else None
    return trend, value, change


def _instrument_maps(instruments_payload):
    rows = _unwrap_rows(instruments_payload)
    by_symbol = {}
    for row in rows:
        if isinstance(row, dict):
            symbol = _symbol(row)
            if symbol:
                by_symbol[symbol] = row
    return rows, by_symbol


def _fundamental_rows(payload):
    rows = _unwrap_rows(payload)
    if rows:
        return rows
    if isinstance(payload, dict):
        return [dict(value, symbol=key) for key, value in payload.items() if isinstance(value, dict)]
    return []


def _fundamental_value(row, names):
    value = _pick(row, names)
    if isinstance(value, list):
        if not value:
            return None
        latest = value[-1]
        if isinstance(latest, dict):
            return latest.get("meta_value", latest.get("value"))
        return latest
    if isinstance(value, dict):
        return value.get("meta_value", value.get("value"))
    return value


def _market_cap_and_earnings(fund_row, instrument_row):
    eps = _as_number(_fundamental_value(fund_row, (
        "earning_per_share", "annual_eps", "eps", "basic_eps"
    )))
    shares = _as_number(_fundamental_value(fund_row, (
        "total_no_securities", "total_securities", "total_shares",
        "number_of_shares", "shares_outstanding"
    )))
    price = _as_number(_pick(instrument_row, (
        "close", "ltp", "last_price", "last_traded_price", "price"
    )))
    market_cap = _as_number(_pick(fund_row, ("market_cap", "market_capitalization")))
    if market_cap is None and price is not None and price > 0 and shares is not None and shares > 0:
        market_cap = price * shares
    if (
        eps is None or shares is None or shares <= 0
        or market_cap is None or market_cap <= 0
    ):
        return None, None, eps
    return market_cap, eps * shares, eps


def _format_pe(rows):
    if not rows:
        return "Unavailable"
    total_cap = sum(x[0] for x in rows)
    total_earnings = sum(x[1] for x in rows)
    losses = sum(1 for x in rows if x[2] < 0)
    if total_earnings <= 0:
        return f"Unavailable (net earnings ≤ 0; loss-making: {losses})"
    return f"{total_cap / total_earnings:.2f}x (loss-making: {losses})"


def build_market_summary(client, sector_map, sectors_payload, instruments_payload, fundamentals_payload):
    # Prefer StockNow's current sector catalog and per-instrument sector_id;
    # keep the app's historical sector map only as a fallback for missing IDs.
    sector_by_symbol = {
        ticker: sector for sector, tickers in sector_map.items()
        for ticker in tickers.split()
    }
    sector_catalog_rows = _unwrap_rows(sectors_payload)
    sector_by_id = {
        str(_pick(row, ("id", "sector_id", "sectorId"))): str(_pick(row, ("name", "sector", "sector_name")))
        for row in sector_catalog_rows
        if _pick(row, ("id", "sector_id", "sectorId")) is not None
        and _pick(row, ("name", "sector", "sector_name"))
    }
    excluded_non_equity_sectors = {"Corporate Bond", "Debenture", "Treasury Bond"}
    sector_names = {
        name for name in sector_by_id.values()
        if name not in excluded_non_equity_sectors
    } or set(sector_map)
    instrument_rows, instrument_by_symbol = _instrument_maps(instruments_payload)
    for row in instrument_rows:
        ticker = _symbol(row)
        sector_id = _pick(row, ("sector_id", "sectorId"))
        sector_name = sector_by_id.get(str(sector_id)) if sector_id is not None else None
        if ticker and sector_name in sector_names:
            sector_by_symbol[ticker] = sector_name
    quote_updates = [
        str(_pick(row, ("updated_at", "updatedAt")))
        for row in instrument_rows
        if _pick(row, ("updated_at", "updatedAt"))
    ]
    latest_quote_update = max(quote_updates) if quote_updates else None
    fundamental_rows = _fundamental_rows(fundamentals_payload)
    fund_by_symbol = {_symbol(row): row for row in fundamental_rows if _symbol(row)}

    # Find DSEX and StockNow sector-index instruments from the live instrument universe.
    reference_symbols = {"DSEX"}
    sector_index_symbols = {}
    for row in instrument_rows:
        raw_symbol = str(row.get("symbol") or _pick(
            row, ("ticker", "trading_code", "tradingCode", "code", "instrument")
        ) or "").strip()
        symbol = raw_symbol.upper()
        name = str(_pick(row, ("name", "company_name", "instrument_name", "sector")) or raw_symbol).strip()
        kind = str(_pick(row, ("type", "instrument_type", "category", "market_type")) or "").lower()
        matched_sector = next((s for s in sector_names if symbol.casefold() == s.casefold()
                               or name.casefold() in {s.casefold(), f"{s} sector".casefold()}), None)
        if matched_sector or "sector" in kind:
            if raw_symbol:
                sector_index_symbols[matched_sector or name or symbol] = raw_symbol
                reference_symbols.add(raw_symbol)

    # Merge the latest StockNow OHLC snapshot for DSEX and sector indices.
    # This only writes real source OHLC values; it does not synthesize missing sessions.
    live_reference_symbols = {"DSEX": "DSEX"}
    live_reference_symbols.update(sector_index_symbols)
    live_records = []
    for sector_or_index, raw_symbol in live_reference_symbols.items():
        instrument = instrument_by_symbol.get(str(raw_symbol).upper(), {})
        updated_at = _pick(instrument, ("updated_at", "updatedAt"))
        day = _to_date(updated_at)
        open_ = _as_number(_pick(instrument, ("open", "openp")))
        high = _as_number(_pick(instrument, ("high",)))
        low = _as_number(_pick(instrument, ("low",)))
        close = _as_number(_pick(instrument, ("close", "closep")))
        volume = _as_number(_pick(instrument, ("volume",)))
        if day and close is not None:
            valid_ohlc = (
                None not in (open_, high, low)
                and high >= max(open_, low, close)
                and low <= min(open_, high, close)
            )
            live_records.append({
                "symbol": raw_symbol,
                "trade_date": day,
                "open": open_ if valid_ohlc else None,
                "high": high if valid_ohlc else None,
                "low": low if valid_ohlc else None,
                "close": close,
                "volume": volume,
                "instrument_type": "index" if str(raw_symbol).upper() == "DSEX" else "sector",
                "source": "StockNow live snapshot" if valid_ohlc else "StockNow live snapshot (close-only; OHLC inconsistent)",
                "fetched_at": datetime.now(timezone.utc).isoformat(),
            })
    for start in range(0, len(live_records), 500):
        client.table("market_reference_candles").upsert(
            live_records[start:start + 500], on_conflict="symbol,trade_date"
        ).execute()

    # Fetch historical DSEX and sector-index candles once per day; do not touch Core SMC candles.
    history_errors = []
    for symbol in sorted(reference_symbols):
        history_sync = _read_snapshot(client, "history_sync", symbol)
        stale = True
        if history_sync:
            try:
                sync_age = (
                    pd.Timestamp.now(tz="UTC")
                    - pd.Timestamp(history_sync["fetched_at"]).tz_convert("UTC")
                ).total_seconds()
                stale = sync_age > HISTORY_TTL
            except Exception:
                stale = True
        if not stale:
            continue
        try:
            payload = _get_json(
                f"instruments/{quote(symbol, safe='')}/history",
                params={"data2": "true", "resolution": "1D", "skip": 0},
            )
            saved = _save_reference_history(
                client, symbol,
                "sector" if symbol in sector_index_symbols.values() else "index",
                payload,
            )
            sync_source = "StockNow"
            if saved == 0 and symbol == "DSEX":
                try:
                    dsex_fallback = _fetch_dsex_history_from_dse()
                    saved = _save_reference_history(
                        client, symbol, "index", dsex_fallback,
                        source="DSE official archive via bdshare",
                    )
                    sync_source = "DSE official archive via bdshare"
                except Exception as fallback_error:
                    history_errors.append(f"DSEX fallback: {str(fallback_error)[:160]}")
            if saved > 0:
                _save_snapshot(
                    client, "history_sync",
                    {"rows_saved": saved, "source": sync_source},
                    symbol,
                )
            else:
                history_errors.append(f"{symbol}: StockNow returned no parseable daily candles")
        except Exception as exc:
            history_errors.append(f"{symbol}: {str(exc)[:160]}")

    history = _load_reference_history(client, sorted(reference_symbols))
    rows = []
    dsex = history.get("DSEX")
    for tf in ("Daily", "Weekly", "Monthly"):
        if dsex is not None:
            trend, rsi, _ = _trend_and_rsi(dsex, tf)
        else:
            trend, rsi = "Unavailable — DSEX history missing", None
        rows.append({
            "Level": "Market — DSEX Index", "Indicator": "Trend",
            "Daily": trend if tf == "Daily" else "—",
            "Weekly": trend if tf == "Weekly" else "—",
            "Monthly": trend if tf == "Monthly" else "—",
            "PE": "—",
        })
        rows.append({
            "Level": "Market — DSEX Index", "Indicator": "RSI (14)",
            "Daily": f"{rsi:.2f}" if tf == "Daily" and rsi is not None else ("Unavailable" if tf == "Daily" else "—"),
            "Weekly": f"{rsi:.2f}" if tf == "Weekly" and rsi is not None else ("Unavailable" if tf == "Weekly" else "—"),
            "Monthly": f"{rsi:.2f}" if tf == "Monthly" and rsi is not None else ("Unavailable" if tf == "Monthly" else "—"),
            "PE": "—",
        })

    market_pe_rows = []
    sector_pe_rows = {}
    for symbol, fund_row in fund_by_symbol.items():
        instrument = instrument_by_symbol.get(symbol, {})
        market_cap, earnings, eps = _market_cap_and_earnings(fund_row, instrument)
        if market_cap is None or earnings is None:
            continue
        item = (market_cap, earnings, eps or 0)
        market_pe_rows.append(item)
        sector = sector_by_symbol.get(symbol) or str(_pick(instrument, ("sector", "sector_name", "sectorName")) or "")
        if sector:
            sector_pe_rows.setdefault(sector, []).append(item)
    rows.append({
        "Level": "Market", "Indicator": "Aggregate PE",
        "Daily": "—", "Weekly": "—", "Monthly": "—",
        "PE": _format_pe(market_pe_rows),
    })

    for sector in sorted(sector_names):
        sector_symbol = sector_index_symbols.get(sector)
        sector_frame = history.get(sector_symbol) if sector_symbol else None
        trend_values, rsi_values, relative_values = {}, {}, {}
        for tf in ("Daily", "Weekly", "Monthly"):
            if sector_frame is not None:
                trend, rsi, sector_return = _trend_and_rsi(sector_frame, tf)
            else:
                trend, rsi, sector_return = "Unavailable — StockNow sector history missing", None, None
            trend_values[tf] = trend
            rsi_values[tf] = f"{rsi:.2f}" if rsi is not None else "Unavailable"
            if sector_return is not None and dsex is not None:
                _, _, dsex_return = _trend_and_rsi(dsex, tf)
                relative_values[tf] = (
                    f"{sector_return - dsex_return:+.2f} pp"
                    if dsex_return is not None else "Unavailable"
                )
            else:
                relative_values[tf] = "Unavailable"
        rows.extend([
            {"Level": sector, "Indicator": "Sector Trend",
             "Daily": trend_values["Daily"], "Weekly": trend_values["Weekly"],
             "Monthly": trend_values["Monthly"], "PE": "—"},
            {"Level": sector, "Indicator": "Sector RSI (14)",
             "Daily": rsi_values["Daily"], "Weekly": rsi_values["Weekly"],
             "Monthly": rsi_values["Monthly"], "PE": "—"},
            {"Level": sector, "Indicator": "Strength vs DSEX",
             "Daily": relative_values["Daily"], "Weekly": relative_values["Weekly"],
             "Monthly": relative_values["Monthly"], "PE": "—"},
            {"Level": sector, "Indicator": "Aggregate PE",
             "Daily": "—", "Weekly": "—", "Monthly": "—",
             "PE": _format_pe(sector_pe_rows.get(sector, []))},
        ])
    return pd.DataFrame(rows), {
        "instrument_count": len(instrument_rows),
        "fundamental_count": len(fundamental_rows),
        "index_symbols": sorted(reference_symbols),
        "sector_index_symbols": sector_index_symbols,
        "history_errors": history_errors,
        "pe_companies": len(market_pe_rows),
        "latest_stocknow_quote_update": latest_quote_update,
    }


def sync_stocknow_market_summary(sector_map):
    client = supabase_client()
    if client is None:
        raise RuntimeError("Supabase connection is unavailable.")
    sectors, sectors_source, _ = _fetch_snapshot(
        client, "sectors", "sectors", SECTORS_TTL
    )
    instruments, instruments_source, instruments_age = _fetch_snapshot(
        client, "instruments", "instruments", LIVE_TTL
    )
    fundamentals, fundamentals_source, fundamentals_age = _fetch_fundamentals_snapshot(client)
    frame, meta = build_market_summary(
        client, sector_map, sectors, instruments, fundamentals
    )
    meta.update({
        "sectors_source": sectors_source,
        "instruments_source": instruments_source,
        "fundamentals_source": fundamentals_source,
        "instruments_age_seconds": instruments_age,
        "fundamentals_age_seconds": fundamentals_age,
        "sector_catalog_count": len(_unwrap_rows(sectors)),
    })
    return frame, meta
