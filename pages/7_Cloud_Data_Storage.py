import streamlit as st
import pandas as pd
import numpy as np
import requests
from storage import (
    storage_status, load_supabase_history, load_r2_history,
    save_supabase_history, upsert_share_universe, get_share_universe,
    get_supabase_storage_stats, get_symbols_with_history
)

st.set_page_config(page_title="Cloud Data Storage", page_icon="☁️", layout="wide")
st.title("☁️ Cloud Data Storage")
st.caption("Permanent DSE Historical OHLCV storage, batch synchronization and completeness diagnostics.")

DEFAULT_SYMBOL = "SQURPHARMA"
STOCKNOW_BASE_URL = "https://stocknow.com.bd/api/v1/instruments"
REQUEST_TIMEOUT = 25

def normalize_symbol(symbol):
    return str(symbol).strip().upper()

def safe_float(value, default=np.nan):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default

def fetch_stocknow_raw_json(symbol=DEFAULT_SYMBOL, skip=0, limit=400):

    symbol = normalize_symbol(symbol)

    url = (
        f"{STOCKNOW_BASE_URL}/{symbol}/history"
    )

    params = {
        "data2": "true",
        "resolution": "1D",
        "skip": skip,
        "limit": limit
    }

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    return response.json()



def flatten_numeric_column(values):

    if values is None:
        return []

    if isinstance(values, np.ndarray):
        values = values.tolist()

    if not isinstance(values, list):
        values = [values]

    result = []

    for value in values:

        if isinstance(value, (list, tuple)):

            result.extend(
                flatten_numeric_column(value)
            )

        else:

            result.append(value)

    return result



def extract_stocknow_columns(raw):
    """
    Normalize StockNow historical response.

    Confirmed StockNow positional response layout:
    [0] Open, [1] High, [2] Low, [3] Close, [4] Volume, [5] Unix Time.
    Named OHLC fields are still preferred when the provider returns an object.
    """

    if isinstance(raw, dict):
        # Unwrap common response envelopes without discarding named fields.
        for wrapper in ("data", "result", "payload"):
            if wrapper in raw and isinstance(raw[wrapper], (dict, list)):
                raw = raw[wrapper]
                break

    if isinstance(raw, dict):
        lowered = {str(k).lower(): v for k, v in raw.items()}
        aliases = {
            "open": ("open", "o"),
            "high": ("high", "h"),
            "low": ("low", "l"),
            "close": ("close", "c"),
            "volume": ("volume", "vol", "v"),
            "time": ("time", "timestamp", "datetime", "date", "t")
        }
        named = {}
        for target, keys in aliases.items():
            for key in keys:
                if key in lowered:
                    named[target] = flatten_numeric_column(lowered[key])
                    break
        if all(k in named for k in ("open", "high", "low", "close", "volume", "time")):
            return named

    if isinstance(raw, list) and len(raw) >= 6:
        # StockNow's observed data2=true response is six parallel arrays.
        # Do not infer or permute these columns: their order is confirmed
        # from the provider's raw diagnostic response.
        arrays = [flatten_numeric_column(raw[i]) for i in range(6)]
        lengths = [len(column) for column in arrays]
        if any(length == 0 for length in lengths):
            raise ValueError(
                "StockNow returned an empty OHLCV/time array. "
                f"Column lengths: {lengths}"
            )
        if len(set(lengths)) != 1:
            raise ValueError(
                "StockNow OHLCV/time arrays have different lengths. "
                f"Column lengths: {lengths}"
            )

        return {
            "open": arrays[0],
            "high": arrays[1],
            "low": arrays[2],
            "close": arrays[3],
            "volume": arrays[4],
            "time": arrays[5]
        }

    raise ValueError("StockNow response format is not recognized.")



@st.cache_data(ttl=900, show_spinner=False)
def fetch_stocknow_history(
    symbol=DEFAULT_SYMBOL,
    batch_size=400,
    max_batches=50
):

    symbol = normalize_symbol(symbol)

    all_records = []

    for batch in range(max_batches):

        skip = batch * batch_size

        raw = fetch_stocknow_raw_json(
            symbol=symbol,
            skip=skip,
            limit=batch_size
        )

        columns = extract_stocknow_columns(raw)

        lengths = [
            len(columns[key])
            for key in [
                "open",
                "high",
                "low",
                "close",
                "volume",
                "time"
            ]
        ]

        if not lengths or min(lengths) == 0:
            break

        count = min(lengths)

        for index in range(count):

            try:

                timestamp = float(
                    columns["time"][index]
                )

                if timestamp > 10**12:
                    timestamp = timestamp / 1000

                candle_time = pd.to_datetime(
                    timestamp,
                    unit="s",
                    utc=True
                )

                record = {
                    "Date": candle_time,
                    "Open": safe_float(columns["open"][index]),
                    "High": safe_float(columns["high"][index]),
                    "Low": safe_float(columns["low"][index]),
                    "Close": safe_float(columns["close"][index]),
                    "Volume": safe_float(columns["volume"][index])
                }

                all_records.append(record)

            except (TypeError, ValueError, IndexError):
                continue

        if count < batch_size:
            break

    if not all_records:

        return pd.DataFrame(
            columns=[
                "Date",
                "Open",
                "High",
                "Low",
                "Close",
                "Volume"
            ]
        )

    df = pd.DataFrame(all_records)

    df = df.dropna(
        subset=[
            "Date",
            "Open",
            "High",
            "Low",
            "Close"
        ]
    )

    df = df.drop_duplicates(
        subset=["Date"],
        keep="last"
    )

    df = df.sort_values("Date")

    df = df.reset_index(drop=True)

    return df


# ============================================================
# OHLCV DATA VALIDATION
# ============================================================


def separate_invalid_ohlc_candles(df):
    """Keep source values unchanged and quarantine structurally invalid candles."""
    if df is None or df.empty:
        return pd.DataFrame(), pd.DataFrame(), "No historical data available."

    required = ["Date", "Open", "High", "Low", "Close", "Volume"]
    missing = [column for column in required if column not in df.columns]
    if missing:
        return pd.DataFrame(), pd.DataFrame(), f"Missing required columns: {missing}"

    data = df.copy()
    for column in ["Open", "High", "Low", "Close", "Volume"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    if data[required].isna().any().any():
        bad = data[data[required].isna().any(axis=1)].head(5)
        return pd.DataFrame(), pd.DataFrame(), (
            "Missing/non-numeric OHLCV values found:\\n" + bad[required].to_string(index=False)
        )
    if data["Date"].duplicated().any():
        return pd.DataFrame(), pd.DataFrame(), "Duplicate timestamps found."
    if not data["Date"].is_monotonic_increasing:
        return pd.DataFrame(), pd.DataFrame(), "Dates are not sorted."
    if (data["Volume"] < 0).any():
        return pd.DataFrame(), pd.DataFrame(), "Negative volume found."

    invalid_mask = (
        (data["High"] < data[["Open", "Low", "Close"]].max(axis=1))
        | (data["Low"] > data[["Open", "High", "Close"]].min(axis=1))
        | (data["High"] < data["Low"])
        | (data[["Open", "High", "Low", "Close"]] <= 0).any(axis=1)
    )
    invalid = data.loc[invalid_mask].copy().reset_index(drop=True)
    valid = data.loc[~invalid_mask].copy().reset_index(drop=True)
    return valid, invalid, None



def validate_ohlcv_data(df):
    if df is None or df.empty:
        return False, "No valid historical OHLCV candles available."

    required = ["Date", "Open", "High", "Low", "Close", "Volume"]
    missing = [column for column in required if column not in df.columns]
    if missing:
        return False, f"Missing required columns: {missing}"

    data = df.copy()
    for column in ["Open", "High", "Low", "Close", "Volume"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if data[required].isna().any().any():
        return False, "Missing/non-numeric OHLCV values found."
    if data["Date"].duplicated().any():
        return False, "Duplicate timestamps found."
    if not data["Date"].is_monotonic_increasing:
        return False, "Dates are not sorted."
    if (data["Volume"] < 0).any():
        return False, "Negative volume found."
    return True, "OHLCV validation successful."



_storage = storage_status()
_sc1, _sc2 = st.columns(2)
_sc1.metric("Backblaze B2 Archive", "Connected" if _storage.get("r2") else "Not configured")
_sc2.metric("Supabase Fast Store", "Connected" if _storage.get("supabase") else "Not configured")
if not (_storage.get("r2") and _storage.get("supabase")):
    st.warning("Cloud storage চালু করতে Supabase SQL schema এবং Streamlit Secrets configure করতে হবে।")

try:
    _all_storage_registry = get_share_universe()
except Exception as _registry_error:
    _all_storage_registry = []
    st.warning(f"Share Registry load failed: {str(_registry_error)[:250]}")

st.subheader("SQURPHARMA — First Storage Test")
_sq_test = st.button(
    "🧪 Test / Sync SQURPHARMA to Supabase",
    type="primary",
    disabled=not _storage.get("supabase", False)
)
if _sq_test:
    with st.spinner("Checking existing Supabase data and preparing SQURPHARMA candles..."):
        try:
            _sq_existing = load_supabase_history("SQURPHARMA")
            _sq_source = "Existing Supabase data"
            if _sq_existing.empty:
                _sq_archive = load_r2_history("SQURPHARMA") if _storage.get("r2") else pd.DataFrame()
                if not _sq_archive.empty:
                    _sq_source = "Backblaze B2 archive"
                    _sq_raw = _sq_archive
                else:
                    _sq_source = "StockNow full-history extraction"
                    _sq_raw = fetch_stocknow_history("SQURPHARMA")
            else:
                _sq_source = "Supabase + latest StockNow refresh"
                _sq_latest = fetch_stocknow_history("SQURPHARMA", max_batches=1)
                _sq_raw = pd.concat([_sq_existing, _sq_latest], ignore_index=True)
                _sq_raw = _sq_raw.drop_duplicates("Date", keep="last").sort_values("Date").reset_index(drop=True)

            _sq_valid, _sq_invalid, _sq_error = separate_invalid_ohlc_candles(_sq_raw)
            if _sq_error:
                st.error(f"SQURPHARMA validation failed: {_sq_error}")
            elif _sq_valid.empty:
                st.error("No valid SQURPHARMA candles available to store.")
            else:
                _sq_ok, _sq_message = validate_ohlcv_data(_sq_valid)
                if not _sq_ok:
                    st.error(_sq_message)
                else:
                    upsert_share_universe(["SQURPHARMA"], status="active", note="Initial storage validation symbol")
                    _sq_saved = save_supabase_history("SQURPHARMA", _sq_valid)
                    _sq_after = get_supabase_storage_stats()
                    st.success(
                        f"SQURPHARMA test complete. {_sq_saved:,} valid candles upserted from {_sq_source}. "
                        f"{len(_sq_invalid)} invalid source rows were excluded, not corrected."
                    )
                    st.info(
                        f"Database now contains {int(_sq_after.get('total_rows') or 0):,} candles "
                        f"across {int(_sq_after.get('total_symbols') or 0):,} symbols. "
                        f"Physical daily_candles table size: {_sq_after.get('total_size_pretty', 'N/A')}."
                    )
                    if not _sq_existing.empty:
                        st.caption("Existing Supabase candles were retained by symbol/date upsert; duplicate dates were not added.")
        except Exception as _sq_error:
            st.error(f"SQURPHARMA Supabase test failed: {str(_sq_error)[:400]}")

st.subheader("All-share Historical OHLCV Batch Sync")
st.caption(
    "প্রতি ক্লিকে সর্বোচ্চ ৫টি নতুন শেয়ারের সম্পূর্ণ পাওয়া যায় এমন ইতিহাস Supabase-এ সংরক্ষণ হবে। "
    "যে শেয়ারের candle আগে থেকেই আছে, সেটি আবার full download হবে না।"
)
_active_registry_symbols = sorted(
    str(row.get("symbol", "")).upper()
    for row in _all_storage_registry
    if row.get("status") == "active" and row.get("symbol")
)
if "historical_batch_failed_symbols" not in st.session_state:
    st.session_state.historical_batch_failed_symbols = set()
try:
    _symbols_with_history = set(get_symbols_with_history())
    _remaining_symbols = [
        symbol for symbol in _active_registry_symbols
        if symbol not in _symbols_with_history
    ]
    _failed_symbols = st.session_state.historical_batch_failed_symbols.intersection(_remaining_symbols)
    _pending_symbols = [symbol for symbol in _remaining_symbols if symbol not in _failed_symbols]
    _sync_m1, _sync_m2, _sync_m3, _sync_m4 = st.columns(4)
    _sync_m1.metric("Active Registry", f"{len(_active_registry_symbols):,}")
    _sync_m2.metric("Already Stored", f"{len(_symbols_with_history):,}")
    _sync_m3.metric("Remaining", f"{len(_pending_symbols):,}")
    _sync_m4.metric("Failed / Retry", f"{len(_failed_symbols):,}")
    _sync_button_col, _retry_button_col = st.columns(2)
    with _sync_button_col:
        _run_history_batch = st.button(
            "📥 Sync Next 5 Shares",
            disabled=(not _storage.get("supabase", False) or not _pending_symbols),
            help="Only the next five active symbols without stored candles will be processed."
        )
    with _retry_button_col:
        _retry_failed_batch = st.button(
            "🔁 Retry Failed Shares",
            disabled=(not _storage.get("supabase", False) or not _failed_symbols)
        )
    if _run_history_batch or _retry_failed_batch:
        _batch_symbols = (sorted(_failed_symbols) if _retry_failed_batch else _pending_symbols)[:5]
        _batch_success = []
        _batch_issues = []
        _batch_progress = st.progress(0, text="Starting historical data batch...")
        for _batch_index, _batch_symbol in enumerate(_batch_symbols):
            try:
                _batch_source = "Backblaze B2 archive"
                _batch_raw = load_r2_history(_batch_symbol) if _storage.get("r2") else pd.DataFrame()
                if _batch_raw.empty:
                    _batch_source = "StockNow full-history extraction"
                    _batch_raw = fetch_stocknow_history(_batch_symbol)
                _batch_valid, _batch_invalid, _batch_error = separate_invalid_ohlc_candles(_batch_raw)
                if _batch_error:
                    raise ValueError(_batch_error)
                if _batch_valid.empty:
                    raise ValueError("No valid historical candles returned.")
                _batch_ok, _batch_message = validate_ohlcv_data(_batch_valid)
                if not _batch_ok:
                    raise ValueError(_batch_message)
                _batch_saved = save_supabase_history(_batch_symbol, _batch_valid)
                if _batch_saved <= 0:
                    raise RuntimeError("Supabase did not confirm any candle upserts.")
                _batch_success.append({
                    "Symbol": _batch_symbol,
                    "Candles upserted": _batch_saved,
                    "Invalid rows excluded": len(_batch_invalid),
                    "Source": _batch_source
                })
                st.session_state.historical_batch_failed_symbols.discard(_batch_symbol)
            except Exception as _batch_error:
                st.session_state.historical_batch_failed_symbols.add(_batch_symbol)
                _batch_issues.append({
                    "Symbol": _batch_symbol,
                    "Reason": str(_batch_error)[:220]
                })
            _batch_progress.progress(
                (_batch_index + 1) / len(_batch_symbols),
                text=f"Batch {_batch_index + 1}/{len(_batch_symbols)}: {_batch_symbol}"
            )
        _batch_progress.empty()
        if _batch_success:
            st.success(
                f"এই Batch-এ {len(_batch_success)}টি শেয়ারের ডেটা Supabase-এ সংরক্ষিত হয়েছে। "
                f"মোট {sum(item['Candles upserted'] for item in _batch_success):,}টি candle upsert হয়েছে।"
            )
            st.dataframe(pd.DataFrame(_batch_success), use_container_width=True, hide_index=True)
        if _batch_issues:
            st.warning(
                f"{len(_batch_issues)}টি শেয়ারের ডেটা সংরক্ষণ হয়নি। এগুলো পরে আবার চেষ্টা করা যাবে।"
            )
            st.dataframe(pd.DataFrame(_batch_issues), use_container_width=True, hide_index=True)
        _batch_after = get_supabase_storage_stats()
        st.info(
            f"বর্তমান Database: {int(_batch_after.get('total_rows') or 0):,} candles, "
            f"{int(_batch_after.get('total_symbols') or 0):,} symbols, "
            f"size {_batch_after.get('total_size_pretty', 'N/A')}."
        )
except Exception as _batch_setup_error:
    st.error(
        "Batch Sync চালুর আগে Supabase SQL schema update প্রয়োজন হতে পারে। "
        f"Details: {str(_batch_setup_error)[:260]}"
    )


st.subheader("Historical Data Completeness Verification")
st.caption(
    "প্রতিটি stored symbol-এর candle count, first/last date এবং ৩ দিনের বেশি calendar gap পরীক্ষা করে। "
    "বাজার-ছুটি থাকতে পারে, তাই gap মানেই নিশ্চিত missing candle নয়।"
)
_verify_history = st.button(
    "🔎 Run Historical Completeness Check",
    disabled=not _storage.get("supabase", False)
)
if _verify_history:
    try:
        from storage import get_symbol_history_stats
        with st.spinner("Reading per-symbol history statistics..."):
            _coverage_rows = get_symbol_history_stats()
        _coverage_df = pd.DataFrame(_coverage_rows)
        if _coverage_df.empty:
            st.warning("Supabase থেকে কোনো per-symbol history statistics পাওয়া যায়নি।")
        else:
            _coverage_df["candle_count"] = pd.to_numeric(_coverage_df["candle_count"], errors="coerce").fillna(0).astype(int)
            _coverage_df["possible_gap_count"] = pd.to_numeric(_coverage_df["possible_gap_count"], errors="coerce").fillna(0).astype(int)
            _coverage_df["max_calendar_gap_days"] = pd.to_numeric(_coverage_df["max_calendar_gap_days"], errors="coerce").fillna(0).astype(int)
            _coverage_df["first_trade_date"] = pd.to_datetime(_coverage_df["first_trade_date"], errors="coerce")
            _coverage_df["last_trade_date"] = pd.to_datetime(_coverage_df["last_trade_date"], errors="coerce")
            _coverage_df["Review Status"] = np.where(
                _coverage_df["possible_gap_count"] > 0, "Review possible gaps", "No large gap detected"
            )
            _registered_active = {
                str(row.get("symbol", "")).upper()
                for row in _all_storage_registry
                if row.get("status") == "active" and row.get("symbol")
            }
            _stored_coverage_symbols = set(_coverage_df["symbol"].astype(str).str.upper())
            _not_stored = sorted(_registered_active - _stored_coverage_symbols)
            _gap_symbols = int((_coverage_df["possible_gap_count"] > 0).sum())
            _cv1, _cv2, _cv3, _cv4 = st.columns(4)
            _cv1.metric("Symbols with History", f"{len(_stored_coverage_symbols):,}")
            _cv2.metric("Active Symbols Without History", f"{len(_not_stored):,}")
            _cv3.metric("Symbols to Review", f"{_gap_symbols:,}")
            _cv4.metric("Total Candles", f"{int(_coverage_df['candle_count'].sum()):,}")
            if _not_stored:
                st.warning("Active Registry-তে আছে, কিন্তু কোনো stored candle পাওয়া যায়নি: " + ", ".join(_not_stored))
            _review_df = _coverage_df[_coverage_df["possible_gap_count"] > 0].copy()
            if _review_df.empty:
                st.success("৩ দিনের বেশি কোনো calendar gap শনাক্ত হয়নি। এটি complete-history certification নয়।")
            else:
                st.warning("নিচের শেয়ারগুলোর মধ্যে সম্ভাব্য বড় date gap আছে। ছুটি/সাসপেনশন যাচাই করতে হবে।")
                st.dataframe(
                    _review_df[["symbol", "candle_count", "first_trade_date", "last_trade_date", "possible_gap_count", "max_calendar_gap_days", "Review Status"]],
                    use_container_width=True, hide_index=True
                )
            st.subheader("Per-symbol Coverage Report")
            st.dataframe(
                _coverage_df[["symbol", "candle_count", "first_trade_date", "last_trade_date", "possible_gap_count", "max_calendar_gap_days", "Review Status"]],
                use_container_width=True, hide_index=True
            )
            st.caption(
                "এই রিপোর্ট stored data-এর internal date-gap diagnostics। "
                "এটি DSE-এর official trading calendar বা source-এর earliest available date-এর সঙ্গে তুলনা করে না; তাই সম্পূর্ণ ইতিহাসের নিশ্চয়তা দেয় না।"
            )
    except Exception as _verify_error:
        st.error(
            "Completeness verification চালাতে Supabase SQL schema update প্রয়োজন হতে পারে। "
            f"Details: {str(_verify_error)[:300]}"
        )

st.subheader("Share Universe Registry")
st.caption("Status change does not delete historical candles. Excluded or suspended shares can be reactivated later.")
if _all_storage_registry:
    _registry_df = pd.DataFrame(_all_storage_registry)
    st.dataframe(_registry_df, use_container_width=True, hide_index=True)
else:
    st.info("No symbols registered yet. SQURPHARMA test will register the first symbol.")
