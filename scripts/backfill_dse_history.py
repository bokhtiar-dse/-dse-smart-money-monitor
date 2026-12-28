"""Idempotent historical DSE OHLCV backfill into Supabase.

Fetches one calendar year per request from 2010 onward. Only source-complete,
structurally valid OHLCV rows are upserted. Missing or invalid candles are never
constructed or corrected. A failed year stops the run rather than silently
claiming a complete backfill.
"""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import json
import sys
from pathlib import Path

# Running this file directly puts scripts/ (not the repository root) on sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
from bdshare import get_historical_data, get_market_status

from market_data_sync import normalize_dse_history, valid_ohlcv_mask
from storage import supabase_client


BD_TZ = ZoneInfo("Asia/Dhaka")
BACKFILL_START = date(2010, 1, 1)
BATCH_SIZE = 500


def confirmed_end_date(today: date) -> date:
    """Avoid today's possibly incomplete candle while market is open/unknown."""
    status = str(get_market_status()).strip().lower()
    if "closed" in status or "holiday" in status:
        return today
    return today - timedelta(days=1)


def fetch_year(start: date, end: date) -> tuple[pd.DataFrame, int]:
    raw = get_historical_data(start.isoformat(), end.isoformat())
    history = normalize_dse_history(raw)
    if history.empty:
        raise RuntimeError(
            f"DSE returned no historical rows for {start} through {end}; "
            "stopping without treating this range as complete."
        )

    history = history[
        history["Date"].between(start.isoformat(), end.isoformat())
    ].copy()
    if history.empty:
        raise RuntimeError(
            f"DSE response contained no in-range rows for {start} through {end}."
        )

    valid = valid_ohlcv_mask(history)
    invalid_count = int((~valid).sum())
    verified = history.loc[valid].copy()
    if verified.empty:
        raise RuntimeError(
            f"No valid OHLCV rows for {start} through {end}; nothing written for this range."
        )
    return verified, invalid_count


def upsert_year(client, history: pd.DataFrame) -> int:
    records = [
        {
            "symbol": str(row.Symbol).upper(),
            "trade_date": str(row.Date),
            "open": float(row.Open),
            "high": float(row.High),
            "low": float(row.Low),
            "close": float(row.Close),
            "volume": float(row.Volume),
        }
        for row in history.itertuples(index=False)
    ]
    for offset in range(0, len(records), BATCH_SIZE):
        client.table("daily_candles").upsert(
            records[offset:offset + BATCH_SIZE],
            on_conflict="symbol,trade_date",
        ).execute()
    return len(records)


def main() -> int:
    client = supabase_client()
    if client is None:
        raise RuntimeError("SUPABASE_URL / SUPABASE_KEY are not configured.")

    today = datetime.now(BD_TZ).date()
    end_date = confirmed_end_date(today)
    if end_date < BACKFILL_START:
        raise RuntimeError("Calculated end date is earlier than backfill start.")

    total_upserted = 0
    total_invalid = 0
    total_symbols = set()
    total_dates = []

    year = BACKFILL_START.year
    while year <= end_date.year:
        chunk_start = max(BACKFILL_START, date(year, 1, 1))
        chunk_end = min(end_date, date(year, 12, 31))
        history, invalid_count = fetch_year(chunk_start, chunk_end)

        # Write only after the complete yearly source response has been fetched
        # and validated. Re-running is safe because the key is symbol + trade_date.
        written = upsert_year(client, history)
        total_upserted += written
        total_invalid += invalid_count
        total_symbols.update(history["Symbol"].astype(str).str.upper().unique())
        total_dates.extend(history["Date"].tolist())

        print(json.dumps({
            "year": year,
            "date_from": history["Date"].min(),
            "date_to": history["Date"].max(),
            "symbols": int(history["Symbol"].nunique()),
            "valid_rows_upserted": written,
            "invalid_rows_skipped": invalid_count,
        }, ensure_ascii=False), flush=True)
        year += 1

    report = {
        "status": "success",
        "source": "DSE historical OHLCV",
        "requested_from": BACKFILL_START.isoformat(),
        "requested_through": end_date.isoformat(),
        "actual_data_from": min(total_dates),
        "actual_latest_trading_date": max(total_dates),
        "symbols_synced": len(total_symbols),
        "valid_rows_upserted": total_upserted,
        "invalid_rows_skipped": total_invalid,
        "note": "Only source-returned, validated OHLCV rows were saved; no synthetic candles.",
    }
    print(json.dumps(report, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"DSE historical backfill failed: {error}", file=sys.stderr, flush=True)
        raise
