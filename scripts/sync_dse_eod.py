"""Daily DSE OHLCV catch-up sync into Supabase.

Runs after the market closes. Re-fetches a rolling 45-calendar-day window so
missed EOD sessions are caught up automatically. Only DSE-returned, complete,
structurally valid candles are upserted. Today's candle is included only when
DSE explicitly reports the market closed. No candles are synthesized.
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bdshare import get_historical_data, get_market_status
from market_data_sync import normalize_dse_history, valid_ohlcv_mask
from storage import supabase_client

BD_TZ = ZoneInfo("Asia/Dhaka")
BATCH_SIZE = 500
LOOKBACK_DAYS = 45


def main():
    client = supabase_client()
    if client is None:
        raise RuntimeError("SUPABASE_URL / SUPABASE_KEY are not configured.")

    today = datetime.now(BD_TZ).date()
    status_text = str(get_market_status()).strip().lower()

    if "holiday" in status_text:
        # Still catch up earlier completed sessions on a holiday.
        end_date = today - timedelta(days=1)
    elif "closed" in status_text:
        end_date = today
    else:
        # Market is open or status is uncertain: exclude today's provisional
        # candle, but safely catch up prior completed dates.
        end_date = today - timedelta(days=1)

    start_date = end_date - timedelta(days=LOOKBACK_DAYS - 1)
    raw = get_historical_data(start_date.isoformat(), end_date.isoformat())
    history = normalize_dse_history(raw)
    if history.empty:
        raise RuntimeError(
            f"DSE returned no OHLCV rows for {start_date} through {end_date}; "
            "nothing was written."
        )

    history = history[
        history["Date"].between(start_date.isoformat(), end_date.isoformat())
    ].copy()
    if history.empty:
        raise RuntimeError("DSE returned no rows inside the requested completed-date window.")

    valid_mask = valid_ohlcv_mask(history)
    invalid_count = int((~valid_mask).sum())
    verified = history.loc[valid_mask].copy()
    if verified.empty:
        raise RuntimeError("All returned OHLCV rows failed validation; nothing was written.")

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
        for row in verified.itertuples(index=False)
    ]

    for offset in range(0, len(records), BATCH_SIZE):
        client.table("daily_candles").upsert(
            records[offset:offset + BATCH_SIZE],
            on_conflict="symbol,trade_date",
        ).execute()

    report = {
        "status": "success",
        "source": "DSE public historical OHLCV",
        "market_status": status_text,
        "requested_from": start_date.isoformat(),
        "requested_through": end_date.isoformat(),
        "latest_source_date": str(verified["Date"].max()),
        "symbols_synced": int(verified["Symbol"].nunique()),
        "verified_candles_upserted": len(records),
        "invalid_rows_skipped": invalid_count,
        "provisional_today_included": bool(end_date == today),
        "idempotent_key": "symbol,trade_date",
        "note": "Only source-returned validated OHLCV rows were saved; no synthetic candles.",
    }
    print(json.dumps(report, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"DSE EOD catch-up sync failed: {error}", file=sys.stderr, flush=True)
        raise
