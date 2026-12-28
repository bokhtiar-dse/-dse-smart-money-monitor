"""Scheduled DSE EOD OHLCV sync to Supabase.

Fetches a rolling 45-calendar-day window for all currently tradeable symbols.
Rows are persisted only when the exchange reports Closed/Holiday and the
source supplies complete, structurally valid OHLCV data.
"""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import json
import sys

import pandas as pd
from bdshare import get_current_trading_code, get_historical_data, get_market_status

from market_data_sync import normalize_dse_history, valid_ohlcv_mask
from storage import supabase_client


BD_TZ = ZoneInfo("Asia/Dhaka")


def main():
    client = supabase_client()
    if client is None:
        raise RuntimeError("SUPABASE_URL / SUPABASE_KEY are not configured.")

    today = datetime.now(BD_TZ).date()
    status = get_market_status()
    status_text = str(status).strip().lower()
    market_confirmed_closed = any(token in status_text for token in ("closed", "holiday"))
    end_date = today if market_confirmed_closed else today - timedelta(days=1)
    start_date = end_date - timedelta(days=45)

    codes_frame = get_current_trading_code()
    if codes_frame is None or len(codes_frame) == 0:
        raise RuntimeError("DSE returned no current trading-code list; refusing to sync.")
    code_columns = {str(column).strip().lower(): column for column in codes_frame.columns}
    symbol_column = code_columns.get("symbol")
    if symbol_column is None:
        raise RuntimeError("DSE trading-code response has no symbol column.")
    tradeable = {
        str(value).strip().upper()
        for value in codes_frame[symbol_column].dropna().tolist()
        if str(value).strip()
    }
    if not tradeable:
        raise RuntimeError("DSE trading-code list is empty after normalization.")

    raw = get_historical_data(start_date.isoformat(), end_date.isoformat())
    history = normalize_dse_history(raw)
    if history.empty:
        raise RuntimeError("DSE historical endpoint returned no complete OHLCV rows.")

    history = history[
        history["Symbol"].isin(tradeable)
        & history["Date"].between(start_date.isoformat(), end_date.isoformat())
    ].copy()
    valid_mask = valid_ohlcv_mask(history)
    invalid_count = int((~valid_mask).sum()) if len(valid_mask) else len(history)
    history = history.loc[valid_mask].copy()
    if history.empty:
        raise RuntimeError("No structurally valid OHLCV rows remain; Supabase was not changed.")

    records = []
    for row in history.itertuples(index=False):
        records.append({
            "symbol": str(row.Symbol).upper(),
            "trade_date": str(row.Date),
            "open": float(row.Open),
            "high": float(row.High),
            "low": float(row.Low),
            "close": float(row.Close),
            "volume": float(row.Volume),
        })

    for offset in range(0, len(records), 500):
        client.table("daily_candles").upsert(
            records[offset:offset + 500],
            on_conflict="symbol,trade_date"
        ).execute()

    report = {
        "status": "success",
        "market_status": status_text,
        "market_confirmed_closed": market_confirmed_closed,
        "date_from": min(item["trade_date"] for item in records),
        "date_to": max(item["trade_date"] for item in records),
        "tradeable_symbols": len(tradeable),
        "symbols_synced": len({item["symbol"] for item in records}),
        "candles_upserted": len(records),
        "invalid_rows_skipped": invalid_count,
    }
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"EOD sync failed: {error}", file=sys.stderr)
        raise
