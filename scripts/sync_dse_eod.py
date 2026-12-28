"""Daily DSE public-feed EOD OHLCV sync to Supabase.

This job runs repeatedly after the Bangladesh market close. It writes only
source-returned, structurally valid rows for today's date. Missing symbols are
reported as pending and cause a failed run so the next scheduled retry checks
again. Previous trading dates are never touched by this daily job.
"""
from datetime import datetime
from zoneinfo import ZoneInfo
import json
import sys
from pathlib import Path

# Direct execution sets scripts/ as sys.path[0]; add repository root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bdshare import get_current_trading_code, get_historical_data, get_market_status

from market_data_sync import normalize_dse_history, valid_ohlcv_mask
from storage import supabase_client


BD_TZ = ZoneInfo("Asia/Dhaka")
BATCH_SIZE = 500


def main():
    client = supabase_client()
    if client is None:
        raise RuntimeError("SUPABASE_URL / SUPABASE_KEY are not configured.")

    today = datetime.now(BD_TZ).date()
    status_text = str(get_market_status()).strip().lower()

    # Never finalize while DSE reports an open/ongoing session. A holiday is a
    # normal no-op, not a missing-data failure.
    if "holiday" in status_text:
        print(json.dumps({
            "status": "skipped",
            "reason": "DSE market calendar reports holiday",
            "trade_date": today.isoformat(),
            "market_status": status_text,
        }), flush=True)
        return 0
    if "closed" not in status_text:
        raise RuntimeError(
            f"DSE market is not confirmed closed (status={status_text!r}); "
            "no Supabase writes were made."
        )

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

    # Request only the current completed trading date. A missing response must
    # not cause yesterday's candle to be overwritten or re-labelled as today.
    raw = get_historical_data(today.isoformat(), today.isoformat())
    history = normalize_dse_history(raw)
    if history.empty:
        raise RuntimeError(
            f"DSE has not published usable OHLCV for {today}; "
            "nothing was written. The next scheduled run will retry."
        )

    history = history[
        history["Symbol"].isin(tradeable)
        & history["Date"].eq(today.isoformat())
    ].copy()
    if history.empty:
        raise RuntimeError(
            f"No tradeable-symbol OHLCV rows were returned for {today}; "
            "nothing was written. The next scheduled run will retry."
        )

    valid_mask = valid_ohlcv_mask(history)
    invalid_count = int((~valid_mask).sum())
    verified = history.loc[valid_mask].copy()
    if verified.empty:
        raise RuntimeError(
            f"All DSE rows for {today} failed OHLCV validation; "
            "nothing was written. The next scheduled run will retry."
        )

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

    # Idempotent key: symbol + trade_date. Only today's verified rows are
    # upserted; earlier final candles remain unchanged.
    for offset in range(0, len(records), BATCH_SIZE):
        client.table("daily_candles").upsert(
            records[offset:offset + BATCH_SIZE],
            on_conflict="symbol,trade_date",
        ).execute()

    received_symbols = {item["symbol"] for item in records}
    missing_symbols = sorted(tradeable - received_symbols)
    report = {
        "status": "complete" if not missing_symbols else "partial_retry_required",
        "source": "DSE public historical OHLCV",
        "market_status": status_text,
        "trade_date": today.isoformat(),
        "tradeable_symbols": len(tradeable),
        "symbols_with_verified_candles": len(received_symbols),
        "symbols_pending": len(missing_symbols),
        "pending_symbol_sample": missing_symbols[:40],
        "verified_candles_upserted": len(records),
        "invalid_rows_skipped": invalid_count,
        "previous_dates_modified": False,
        "note": "Only DSE-returned, validated rows for today's date were saved.",
    }
    print(json.dumps(report, ensure_ascii=False), flush=True)

    # A partial day remains visibly incomplete and the next scheduled run
    # retries. Valid rows already received are safe to upsert again.
    return 1 if missing_symbols else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"DSE EOD sync failed: {error}", file=sys.stderr, flush=True)
        raise
