
import streamlit as st
import pandas as pd
import numpy as np
import requests
import plotly.graph_objects as go

from plotly.subplots import make_subplots
from datetime import datetime, date, timedelta, timezone
from functools import lru_cache
import json
import time
import uuid

from storage import (storage_status, get_priority_symbols, set_priority_symbols, load_r2_history, save_r2_history, load_supabase_history, save_supabase_history, get_share_universe, upsert_share_universe, set_share_status, get_supabase_storage_stats, get_symbols_with_history)
from data_quality import prepare_analysis_data, audit_trading_gaps
from corporate_action_engine import adjust_ohlcv
from strategy_engine import evaluate_symbol, rank_opportunities
from trade_setup_engine import evaluate_trade_setup
from adaptive_smc_rules import get_lookbacks, filter_events_by_candles
from dse_backtest import run_dse_backtest
from smc_backtest import run_smc_backtest, audit_ohlcv_integrity, causal_smc_trend_series
from smc_scoring import score_smc_trades
from indicator_engines import run_indicator_engine_suite
from market_universe import extract_symbols, quote_lookup
from news_intelligence import get_symbol_news
from smc_luxalgo_engine import EngineConfig, run_luxalgo_smc_engine
from smc_core import identify_supply_demand_zones
from smc_bos_choch_head_to_head import run_bos_choch_head_to_head


# ============================================================
# DSE SMART MONEY MONITOR
# VERSION 6.7
# PART 1: APP SETUP + DSE DATA + STOCKNOW DATA ENGINE
# ============================================================

st.set_page_config(
    page_title="DSE Smart Money Monitor",
    page_icon="📈",
    layout="wide"
)

st.title("🇧🇩 DSE Smart Money Monitor")
st.caption("Advanced Smart Money Concepts & Market Structure Analysis | Version 6.7")

st.info(
    "Data Source: DSE market data and StockNow historical OHLCV. "
    "Data availability and publication delay depend on the source."
)


# ============================================================
# GLOBAL SETTINGS
# ============================================================

BANGLADESH_TZ = timezone(timedelta(hours=6))

DEFAULT_SYMBOL = "SQURPHARMA"

STOCKNOW_BASE_URL = "https://stocknow.com.bd/api/v1/instruments"

REQUEST_TIMEOUT = 25


# ============================================================
# SESSION STATE
# ============================================================

if "historical_data" not in st.session_state:
    st.session_state.historical_data = pd.DataFrame()

if "raw_historical_data" not in st.session_state:
    st.session_state.raw_historical_data = pd.DataFrame()

if "invalid_ohlc_data" not in st.session_state:
    st.session_state.invalid_ohlc_data = pd.DataFrame()

if "selected_symbol" not in st.session_state:
    st.session_state.selected_symbol = DEFAULT_SYMBOL

if "smc_events" not in st.session_state:
    st.session_state.smc_events = pd.DataFrame()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def current_bd_time():

    return datetime.now(BANGLADESH_TZ)


def safe_float(value, default=np.nan):

    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def normalize_symbol(symbol):

    return str(symbol).strip().upper()


def format_number(value):

    try:
        if pd.isna(value):
            return "N/A"

        return f"{float(value):,.2f}"

    except (TypeError, ValueError):
        return "N/A"


# ============================================================
# DSE DATA ENGINE
# ============================================================

@st.cache_data(ttl=60, show_spinner=False)
def get_current_trade_data():

    try:

        from bdshare import get_current_trade_data as dse_current_data

        data = dse_current_data()

        if data is None:
            return pd.DataFrame()

        if not isinstance(data, pd.DataFrame):
            data = pd.DataFrame(data)

        return data

    except Exception as error:

        return pd.DataFrame()


@st.cache_data(ttl=3600, show_spinner=False)
def get_dse_current_trading_codes():
    """Fetch the exchange's current tradeable instrument-code list."""
    try:
        from bdshare import get_current_trading_code
        data = get_current_trading_code()
        if data is None:
            return []
        if not isinstance(data, pd.DataFrame):
            data = pd.DataFrame(data)
        return extract_symbols(data)
    except Exception:
        return []


@st.cache_data(ttl=60, show_spinner=False)
def get_market_status():

    try:

        from bdshare import get_market_status as dse_market_status

        return dse_market_status()

    except Exception:

        return None


# ============================================================
# DSE MARKET OVERVIEW
# ============================================================

st.divider()
st.header("📊 DSE Market Overview")

market_data = get_current_trade_data()

if not market_data.empty:

    st.success(
        f"Market data loaded successfully. "
        f"Total securities: {len(market_data)}"
    )

    numeric_columns = market_data.select_dtypes(
        include=np.number
    ).columns.tolist()

    metric_columns = st.columns(4)

    metric_columns[0].metric(
        "Total Securities",
        len(market_data)
    )

    if "LTP" in market_data.columns:

        metric_columns[1].metric(
            "Average LTP",
            format_number(market_data["LTP"].mean())
        )

    if "VOLUME" in market_data.columns:

        metric_columns[2].metric(
            "Total Volume",
            format_number(market_data["VOLUME"].sum())
        )

    if "TRADE" in market_data.columns:

        metric_columns[3].metric(
            "Total Trades",
            format_number(market_data["TRADE"].sum())
        )

    st.dataframe(
        market_data,
        use_container_width=True,
        hide_index=True
    )

else:

    st.warning(
        "DSE market data পাওয়া যাচ্ছে না। "
        "Source availability অথবা connection পরীক্ষা করুন।"
    )


# ============================================================
# MARKET STATUS
# ============================================================

st.subheader("🕒 Market Status")

market_status = get_market_status()

if market_status is not None:

    st.write(market_status)

else:

    st.caption(
        "Market status information is currently unavailable."
    )


# ============================================================
# SHARE SEARCH
# ============================================================

st.divider()
st.header("🔎 Share Search")

search_col1, search_col2 = st.columns([3, 1])

with search_col1:

    search_symbol = st.text_input(
        "Enter DSE Trading Code",
        value=st.session_state.selected_symbol,
        placeholder="Example: SQURPHARMA"
    )

with search_col2:

    st.write("")
    st.write("")

    search_button = st.button(
        "Search Share",
        use_container_width=True
    )

if search_button:

    st.session_state.selected_symbol = normalize_symbol(
        search_symbol
    )

selected_symbol = normalize_symbol(
    st.session_state.selected_symbol
)

st.write(
    f"Selected Security: **{selected_symbol}**"
)


# ============================================================
# SELECTED SHARE INFORMATION
# ============================================================

if not market_data.empty:

    code_columns = [
        column for column in market_data.columns
        if column.upper() in [
            "TRADING CODE",
            "TRADING_CODE",
            "SYMBOL",
            "CODE"
        ]
    ]

    if code_columns:

        code_column = code_columns[0]

        selected_row = market_data[
            market_data[code_column].astype(str).str.upper()
            == selected_symbol
        ]

        if not selected_row.empty:

            st.subheader(
                f"📌 {selected_symbol} - Latest Market Information"
            )

            st.dataframe(
                selected_row,
                use_container_width=True,
                hide_index=True
            )


# ============================================================
# STOCKNOW HISTORICAL DATA FETCHER
# ============================================================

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


# ============================================================
# FLATTEN NUMERIC DATA
# ============================================================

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


# ============================================================
# STOCKNOW RESPONSE EXTRACTION
# ============================================================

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


# ============================================================
# STOCKNOW HISTORICAL OHLCV
# ============================================================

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


def build_missing_session_report(df):
    """Flag possible missing Bangladesh market weekdays; not a verified holiday calendar."""
    columns = ["Missing Date", "Previous Candle", "Next Candle", "Gap Calendar Days"]
    if df is None or df.empty or "Date" not in df.columns:
        return pd.DataFrame(columns=columns)
    dates = pd.to_datetime(df["Date"], errors="coerce").dropna()
    if getattr(dates.dt, "tz", None) is not None:
        dates = dates.dt.tz_localize(None)
    dates = dates.dt.normalize().drop_duplicates().sort_values().reset_index(drop=True)
    rows = []
    for i in range(1, len(dates)):
        prev_date, next_date = dates.iloc[i - 1], dates.iloc[i]
        if (next_date - prev_date).days <= 1:
            continue
        candidates = pd.date_range(prev_date + pd.Timedelta(days=1),
                                   next_date - pd.Timedelta(days=1), freq="D")
        for missing_date in candidates:
            # Bangladesh exchange regular weekdays: Sunday through Thursday.
            if missing_date.weekday() in (6, 0, 1, 2, 3):
                rows.append({
                    "Missing Date": missing_date,
                    "Previous Candle": prev_date,
                    "Next Candle": next_date,
                    "Gap Calendar Days": (next_date - prev_date).days
                })
    return pd.DataFrame(rows, columns=columns)


def apply_verified_data_rules(df, symbol):
    """Apply verified corporate actions to an analysis copy; raw archive is immutable."""
    try:
        # Apply suspension exclusions only here. Face-value and dividend/bonus
        # adjustments are handled by the dedicated non-destructive engine below.
        analysis_df, audit = prepare_analysis_data(
            df,
            symbol,
            corporate_actions=None,
            suspensions="data/suspensions.csv",
            date_col="Date"
        )
        adjusted_df, event_audit = adjust_ohlcv(
            analysis_df,
            symbol,
            events="data/corporate_action_events.csv",
            date_col="Date",
            close_col="Close"
        )
        audit["corporate_actions_total"] = int(len(event_audit))
        audit["corporate_actions_applied"] = int(
            event_audit["applied"].sum()
        ) if not event_audit.empty else 0
        audit["corporate_action_audit"] = event_audit.to_dict("records")
        return adjusted_df, audit, None
    except FileNotFoundError as error:
        return df.copy(), {}, f"Metadata file unavailable: {error}"
    except Exception as error:
        return df.copy(), {}, f"Corporate-action adjustment skipped safely: {error}"




# CLOUD STORAGE + PRIORITY SHARES
# ============================================================

st.divider()
st.header("☁️ Cloud Data Storage")
_storage = storage_status()
_sc1, _sc2 = st.columns(2)
_sc1.metric("Backblaze B2 Archive", "Connected" if _storage["r2"] else "Not configured")
_sc2.metric("Supabase Fast Store", "Connected" if _storage["supabase"] else "Not configured")
if not (_storage["r2"] and _storage["supabase"]):
    st.warning("Cloud storage চালু করতে Supabase SQL schema এবং Streamlit Secrets configure করতে হবে।")

st.subheader("⭐ Priority Shares (সর্বোচ্চ ২০টি)")
try:
    _saved_priority = get_priority_symbols() if _storage["supabase"] else []
except Exception as _err:
    _saved_priority = []
    st.error(f"Priority list load error: {_err}")
if not _saved_priority:
    _saved_priority = [DEFAULT_SYMBOL]
_priority_options = sorted(set([DEFAULT_SYMBOL, selected_symbol] +
    (market_data[code_columns[0]].dropna().astype(str).str.upper().tolist()
     if not market_data.empty and 'code_columns' in globals() and code_columns else [])))
_priority_selection = st.multiselect(
    "দ্রুত Load করার জন্য শেয়ার নির্বাচন",
    _priority_options,
    default=[x for x in _saved_priority if x in _priority_options][:20],
    max_selections=20
)
if st.button("Save Priority Shares"):
    try:
        if not _storage["supabase"]:
            st.error("Supabase credentials configure করা হয়নি।")
        else:
            set_priority_symbols(_priority_selection)
            st.success(f"{len(_priority_selection)}টি Priority Share সংরক্ষিত হয়েছে।")
    except Exception as _err:
        st.error(f"Save failed: {_err}")

# LOAD HISTORICAL DATA
# ============================================================

st.divider()
st.header("📥 Historical Market Data")

data_col1, data_col2 = st.columns([2, 1])

with data_col1:

    history_symbol = st.text_input(
        "Historical Data Trading Code",
        value=selected_symbol,
        key="history_symbol"
    )

with data_col2:

    st.write("")
    st.write("")

    load_history = st.button(
        "Load Historical Data",
        use_container_width=True
    )

if load_history:

    history_symbol = normalize_symbol(history_symbol)

    with st.spinner(f"Loading {history_symbol} historical data..."):
        try:
            history_df = pd.DataFrame()
            _is_priority = history_symbol in _priority_selection
            _loaded_from_supabase = False
            _loaded_from_b2 = False

            # Fast path: priority shares load from Supabase first.
            # Do not read Backblaze when the complete Supabase copy exists.
            if _is_priority and _storage["supabase"]:
                history_df = load_supabase_history(history_symbol)
                _loaded_from_supabase = not history_df.empty

            # Cold-start fallback only: consult B2 when Supabase has no copy.
            if history_df.empty and _storage["r2"]:
                _archive_df = load_r2_history(history_symbol)
                if not _archive_df.empty:
                    history_df = _archive_df.copy()
                    _loaded_from_b2 = True

            # If neither cloud has history, bootstrap once from StockNow.
            if history_df.empty:
                st.info(
                    f"{history_symbol}: cloud storage-এ Historical Data নেই; "
                    "প্রথমবার সম্পূর্ণ ইতিহাস সংগ্রহ হচ্ছে।"
                )
                history_df = fetch_stocknow_history(symbol=history_symbol)
                if not history_df.empty:
                    if _storage["r2"]:
                        save_r2_history(history_symbol, history_df)
                    if _is_priority and _storage["supabase"]:
                        save_supabase_history(history_symbol, history_df)

            else:
                # Refresh only the latest 400 daily candles.
                _latest = fetch_stocknow_history(symbol=history_symbol, max_batches=1)
                if not _latest.empty:
                    history_df = pd.concat(
                        [history_df, _latest], ignore_index=True
                    )
                    history_df = (
                        history_df.drop_duplicates(subset=["Date"], keep="last")
                        .sort_values("Date")
                        .reset_index(drop=True)
                    )
                    # Keep the fast copy current. Routine refresh does NOT read or
                    # write B2; archive maintenance is deliberately separate.
                    if _is_priority and _storage["supabase"]:
                        save_supabase_history(history_symbol, _latest)

                # A one-time B2 restore can seed the missing Supabase fast copy.
                if (
                    _loaded_from_b2
                    and _is_priority
                    and _storage["supabase"]
                    and not history_df.empty
                ):
                    save_supabase_history(history_symbol, history_df)

            st.session_state.raw_historical_data = history_df.copy()

            clean_history_df, invalid_candles, separation_error = (
                separate_invalid_ohlc_candles(history_df)
            )
            data_rule_audit = {}
            if not separation_error:
                clean_history_df, data_rule_audit, data_rule_warning = apply_verified_data_rules(
                    clean_history_df, history_symbol
                )
                if data_rule_warning:
                    st.warning(data_rule_warning)

            if separation_error:
                st.error(separation_error)
            else:
                valid, message = validate_ohlcv_data(clean_history_df)
                if valid:
                    st.session_state.historical_data = clean_history_df
                    st.session_state.invalid_ohlc_data = invalid_candles
                    st.session_state.selected_symbol = history_symbol
                    st.success(
                        f"{history_symbol}: {len(clean_history_df)} valid candles loaded "
                        "for chart and SMC analysis."
                    )
                    st.info(message)
                    if not invalid_candles.empty:
                        st.warning(
                            f"Data Quality Warning: {len(invalid_candles)} invalid source candle(s) "
                            "auto-correct করা হয়নি; chart ও SMC calculation থেকে বাদ রাখা হয়েছে।"
                        )
                        with st.expander("View excluded source candles", expanded=False):
                            st.dataframe(
                                invalid_candles,
                                use_container_width=True,
                                hide_index=True
                            )
                            st.download_button(
                                "Download excluded candles CSV",
                                data=invalid_candles.to_csv(index=False).encode("utf-8"),
                                file_name=f"{history_symbol}_invalid_source_candles.csv",
                                mime="text/csv"
                            )
                else:
                    st.error(message)

        except Exception as error:
            st.error(f"Historical data loading failed: {error}")

            if "positional OHLC layout" in str(error) or "timestamp column" in str(error):
                with st.expander("🔎 StockNow API response diagnostic (first 5 candles)", expanded=True):
                    try:
                        raw_preview = fetch_stocknow_raw_json(
                            symbol=history_symbol,
                            skip=0,
                            limit=5
                        )
                        st.caption(
                            "এই JSON-টি StockNow API থেকে সরাসরি এসেছে। "
                            "এটি দেখে Open/High/Low/Close/Volume/Time-এর সঠিক ক্রম নির্ধারণ করা যাবে।"
                        )
                        st.json(raw_preview)
                    except Exception as diagnostic_error:
                        st.warning(f"Diagnostic request failed: {diagnostic_error}")

# Restore directly from Backblaze B2, bypassing the Supabase fast cache.
restore_b2 = st.button(
    "♻️ Restore from Backblaze B2",
    use_container_width=True,
    disabled=not _storage["r2"]
)

if restore_b2:
    restore_symbol = normalize_symbol(
        st.session_state.get("history_symbol", selected_symbol)
    )
    with st.spinner(f"Restoring {restore_symbol} directly from Backblaze B2..."):
        try:
            if not _storage["r2"]:
                st.error("Backblaze B2 is not connected.")
            else:
                restored_df = load_r2_history(restore_symbol)
                if restored_df.empty:
                    st.warning(
                        f"Backblaze B2 archive-এ {restore_symbol}-এর কোনো Historical Data পাওয়া যায়নি।"
                    )
                else:
                    clean_restore_df, invalid_restore_df, restore_error = (
                        separate_invalid_ohlc_candles(restored_df)
                    )
                    restore_rule_audit = {}
                    if not restore_error:
                        clean_restore_df, restore_rule_audit, restore_rule_warning = apply_verified_data_rules(
                            clean_restore_df, restore_symbol
                        )
                        if restore_rule_warning:
                            st.warning(restore_rule_warning)
                    if restore_error:
                        st.error(restore_error)
                    else:
                        restore_valid, restore_message = validate_ohlcv_data(
                            clean_restore_df
                        )
                        if restore_valid:
                            st.session_state.raw_historical_data = restored_df.copy()
                            st.session_state.historical_data = clean_restore_df
                            st.session_state.invalid_ohlc_data = invalid_restore_df
                            st.session_state.selected_symbol = restore_symbol
                            st.success(
                                f"Restored {len(clean_restore_df)} valid candles for "
                                f"{restore_symbol} directly from Backblaze B2."
                            )
                            st.info(
                                f"Archive rows: {len(restored_df)} | "
                                f"Invalid rows excluded: {len(invalid_restore_df)}. "
                                "No StockNow refresh or Supabase read was used."
                            )
                            st.info(restore_message)
                        else:
                            st.error(restore_message)
        except Exception as restore_error:
            st.error(f"Backblaze B2 restore failed: {restore_error}")


# ============================================================
# DISPLAY HISTORICAL DATA
# ============================================================

historical_df = st.session_state.historical_data

if not historical_df.empty:

    st.subheader(
        f"📅 {st.session_state.selected_symbol} Historical OHLCV"
    )

    st.caption(
        f"Total candles: {len(historical_df)}"
    )

    # Candidate missing-session audit; holidays need official DSE calendar verification.
    gap_report = audit_trading_gaps(
        historical_df,
        holidays="data/dse_holidays.csv",
        suspensions="data/suspensions.csv",
        symbol=st.session_state.selected_symbol,
        date_col="Date"
    )
    if not gap_report.empty:
        _gap_counts = gap_report["classification"].value_counts().to_dict()
        st.warning(
            f"Trading calendar audit: {len(gap_report)}টি non-weekend gap পাওয়া গেছে। "
            f"Verified holiday: {_gap_counts.get('verified_exchange_holiday', 0)}, "
            f"Verified share suspension: {_gap_counts.get('verified_symbol_suspension', 0)}, "
            f"Candidate missing candle: {_gap_counts.get('candidate_missing_candle', 0)}."
        )
        with st.expander("📅 Missing / Gap Date Report", expanded=False):
            st.caption(
                "শুক্র ও শনিবার বাদ। শুধু CSV-তে source_url-সহ Verified করা DSE holiday বা "
                "share-specific suspension-ই আলাদা শ্রেণিতে দেখানো হবে; বাকি তারিখ Candidate Missing Candle।"
            )
            st.dataframe(gap_report, use_container_width=True, hide_index=True)
            st.download_button(
                "Download Gap Report CSV",
                data=gap_report.to_csv(index=False).encode("utf-8"),
                file_name=f"{st.session_state.selected_symbol}_candidate_missing_sessions.csv",
                mime="text/csv"
            )
    else:
        st.success("Observed candle dates-এর মধ্যে কোনো সম্ভাব্য Sunday-Thursday gap পাওয়া যায়নি।")

    # On-demand source backfill: fetch the provider's complete available history,
    # append only dates absent from the existing raw archive, and never fabricate candles.
    st.markdown("**🛠️ Missing Candle Recovery**")
    st.caption(
        "StockNow-এর সম্পূর্ণ উপলভ্য Daily OHLCV আবার পরীক্ষা করে শুধু অনুপস্থিত তারিখ যোগ করা হবে। "
        "যে তারিখ StockNow-তেও নেই, তার candle তৈরি করা হবে না।"
    )
    if st.button(
        "🔄 Recover Missing Candles from StockNow",
        key="recover_missing_candles",
        use_container_width=True
    ):
        _repair_symbol = st.session_state.selected_symbol
        with st.spinner(
            f"{_repair_symbol}: StockNow থেকে সম্পূর্ণ available history যাচাই হচ্ছে..."
        ):
            try:
                # Bypass the 15-minute cache so this is a genuine source re-check.
                fetch_stocknow_history.clear()
                _source_full = fetch_stocknow_history(
                    symbol=_repair_symbol,
                    batch_size=400,
                    max_batches=50
                )
                _existing_raw = st.session_state.raw_historical_data.copy()
                if _existing_raw.empty:
                    _existing_raw = historical_df.copy()

                if _source_full.empty:
                    st.warning("StockNow থেকে কোনো historical candle পাওয়া যায়নি; existing data অপরিবর্তিত আছে।")
                else:
                    _existing_dates = set(
                        pd.to_datetime(_existing_raw["Date"], errors="coerce").dropna()
                    )
                    _source_full = _source_full.copy()
                    _source_full["Date"] = pd.to_datetime(
                        _source_full["Date"], errors="coerce", utc=True
                    )
                    _missing_rows = _source_full[
                        ~_source_full["Date"].isin(_existing_dates)
                    ].copy()
                    _merged_raw = pd.concat(
                        [_existing_raw, _missing_rows], ignore_index=True
                    )
                    _merged_raw["Date"] = pd.to_datetime(
                        _merged_raw["Date"], errors="coerce", utc=True
                    )
                    _merged_raw = (
                        _merged_raw.dropna(subset=["Date"])
                        .drop_duplicates(subset=["Date"], keep="first")
                        .sort_values("Date")
                        .reset_index(drop=True)
                    )

                    _repair_clean, _repair_invalid, _repair_error = (
                        separate_invalid_ohlc_candles(_merged_raw)
                    )
                    if _repair_error:
                        st.error(f"Recovery validation failed: {_repair_error}")
                    else:
                        _repair_clean, _repair_audit, _repair_warning = (
                            apply_verified_data_rules(_repair_clean, _repair_symbol)
                        )
                        _repair_valid, _repair_message = validate_ohlcv_data(_repair_clean)
                        if not _repair_valid:
                            st.error(f"Recovered data validation failed: {_repair_message}")
                        else:
                            st.session_state.raw_historical_data = _merged_raw
                            st.session_state.historical_data = _repair_clean
                            st.session_state.invalid_ohlc_data = _repair_invalid
                            _added_count = len(_missing_rows)
                            st.success(
                                f"Recovery complete: StockNow-তে পাওয়া {_added_count}টি নতুন date যোগ হয়েছে। "
                                f"Analysis-ready candles: {len(_repair_clean)}."
                            )
                            st.info(
                                "Existing archive candles অপরিবর্তিত রাখা হয়েছে; কেবল নতুন date যোগ হয়েছে। "
                                "StockNow-তেও অনুপস্থিত date স্বয়ংক্রিয়ভাবে পূরণ করা হয়নি।"
                            )
                            if _repair_warning:
                                st.warning(_repair_warning)
                            if (
                                _added_count > 0
                                and _repair_symbol in _priority_selection
                                and _storage["supabase"]
                            ):
                                try:
                                    save_supabase_history(_repair_symbol, _merged_raw)
                                    st.success("Updated history Supabase fast copy-তে সংরক্ষিত হয়েছে।")
                                except Exception as _save_error:
                                    st.warning(
                                        f"Supabase persistence হয়নি; recovered data এই session-এ আছে। কারণ: {_save_error}"
                                    )
                            st.caption(_repair_message)
            except Exception as _repair_exception:
                st.error(f"Missing-candle recovery failed: {_repair_exception}")

    st.dataframe(
        historical_df.tail(100),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Historical Data CSV",
        data=historical_df.to_csv(index=False).encode("utf-8"),
        file_name=(
            f"{st.session_state.selected_symbol}_OHLCV.csv"
        ),
        mime="text/csv"
    )

else:

    st.info(
        "Historical data এখনো Load করা হয়নি।"
    )


# ============================================================
# END OF PART 1
# PART 2 WILL ADD COMPLETE MARKET STRUCTURE ENGINE
# ============================================================

# ============================================================
# PART 2: COMPLETE SMC MARKET STRUCTURE ENGINE
# ============================================================

# ------------------------------------------------------------
# STRUCTURE CONFIGURATION
# ------------------------------------------------------------

SMC_DEFAULT_SETTINGS = {
    "external_left": 5,
    "external_right": 5,
    "internal_left": 2,
    "internal_right": 2,
    "break_method": "Close",
    "enable_mss_displacement": True,
    "displacement_multiplier": 1.5,
    "atr_period": 14
}


# ------------------------------------------------------------
# ATR CALCULATION
# ------------------------------------------------------------

def calculate_atr(df, period=14):

    data = df.copy()

    previous_close = data["Close"].shift(1)

    tr1 = data["High"] - data["Low"]

    tr2 = (
        data["High"] - previous_close
    ).abs()

    tr3 = (
        data["Low"] - previous_close
    ).abs()

    true_range = pd.concat(
        [tr1, tr2, tr3],
        axis=1
    ).max(axis=1)

    return true_range.rolling(
        period,
        min_periods=1
    ).mean()


# ------------------------------------------------------------
# SWING HIGH / LOW DETECTION
# ------------------------------------------------------------

def detect_swing_points(
    df,
    left=5,
    right=5,
    structure_type="External"
):

    data = df.copy().reset_index(drop=True)

    data["ATR"] = calculate_atr(data)

    swings = []

    if len(data) < left + right + 1:
        return pd.DataFrame()

    for i in range(left, len(data) - right):

        current_high = data.loc[i, "High"]
        current_low = data.loc[i, "Low"]

        left_highs = data.loc[
            i-left:i-1,
            "High"
        ]

        right_highs = data.loc[
            i+1:i+right,
            "High"
        ]

        left_lows = data.loc[
            i-left:i-1,
            "Low"
        ]

        right_lows = data.loc[
            i+1:i+right,
            "Low"
        ]

        is_swing_high = (
            current_high > left_highs.max()
            and current_high >= right_highs.max()
        )

        is_swing_low = (
            current_low < left_lows.min()
            and current_low <= right_lows.min()
        )

        confirmation_index = i + right

        confirmation_time = data.loc[
            confirmation_index,
            "Date"
        ]

        if is_swing_high:

            swings.append({
                "Index": i,
                "Date": data.loc[i, "Date"],
                "Confirmation Date": confirmation_time,
                "Price": current_high,
                "Type": "Swing High",
                "Structure": structure_type,
                "Status": "Confirmed"
            })

        if is_swing_low:

            swings.append({
                "Index": i,
                "Date": data.loc[i, "Date"],
                "Confirmation Date": confirmation_time,
                "Price": current_low,
                "Type": "Swing Low",
                "Structure": structure_type,
                "Status": "Confirmed"
            })

    return pd.DataFrame(swings)


# ------------------------------------------------------------
# PROVISIONAL SWING DETECTION
# ------------------------------------------------------------

def detect_provisional_swings(
    df,
    left=5,
    structure_type="External"
):

    data = df.copy().reset_index(drop=True)

    provisional = []

    if len(data) < left + 1:
        return pd.DataFrame()

    i = len(data) - 1

    previous = data.iloc[i-left:i]

    current = data.iloc[i]

    if current["High"] > previous["High"].max():

        provisional.append({
            "Index": i,
            "Date": current["Date"],
            "Confirmation Date": None,
            "Price": current["High"],
            "Type": "Swing High",
            "Structure": structure_type,
            "Status": "Provisional"
        })

    if current["Low"] < previous["Low"].min():

        provisional.append({
            "Index": i,
            "Date": current["Date"],
            "Confirmation Date": None,
            "Price": current["Low"],
            "Type": "Swing Low",
            "Structure": structure_type,
            "Status": "Provisional"
        })

    return pd.DataFrame(provisional)


# ------------------------------------------------------------
# CLASSIFY HIGHER HIGH / LOWER HIGH
# ------------------------------------------------------------

def classify_swing_points(swings):

    if swings is None or swings.empty:

        return pd.DataFrame()

    data = swings.copy()

    data = data.sort_values(
        "Index"
    ).reset_index(drop=True)

    data["Classification"] = ""

    previous_high = None
    previous_low = None

    for i, row in data.iterrows():

        if row["Type"] == "Swing High":

            if previous_high is None:

                classification = "Initial High"

            elif row["Price"] > previous_high:

                classification = "HH"

            else:

                classification = "LH"

            previous_high = row["Price"]

            data.loc[
                i,
                "Classification"
            ] = classification

        elif row["Type"] == "Swing Low":

            if previous_low is None:

                classification = "Initial Low"

            elif row["Price"] > previous_low:

                classification = "HL"

            else:

                classification = "LL"

            previous_low = row["Price"]

            data.loc[
                i,
                "Classification"
            ] = classification

    return data


# ------------------------------------------------------------
# DISPLACEMENT DETECTION
# ------------------------------------------------------------

def detect_displacement(
    df,
    index,
    multiplier=1.5,
    atr_period=14
):

    if index < 0 or index >= len(df):
        return False

    atr = calculate_atr(
        df,
        period=atr_period
    )

    candle = df.iloc[index]

    candle_body = abs(
        candle["Close"] - candle["Open"]
    )

    candle_range = (
        candle["High"] - candle["Low"]
    )

    if pd.isna(atr.iloc[index]):
        return False

    if atr.iloc[index] <= 0:
        return False

    body_displacement = (
        candle_body >= atr.iloc[index] * multiplier
    )

    range_displacement = (
        candle_range >= atr.iloc[index] * multiplier
    )

    return bool(
        body_displacement and range_displacement
    )


# ------------------------------------------------------------
# STRUCTURE BREAK ENGINE
# ------------------------------------------------------------

def detect_structure_breaks(
    df,
    swings,
    break_method="Close",
    structure_type="External",
    displacement_multiplier=1.5,
    require_displacement=False
):

    data = df.copy().reset_index(drop=True)

    events = []

    if swings is None or swings.empty:
        return pd.DataFrame()

    swing_data = swings.copy()

    if "Confirmation Date" not in swing_data.columns:
        return pd.DataFrame()

    swing_data = swing_data.sort_values(
        "Index"
    ).reset_index(drop=True)

    broken_highs = set()
    broken_lows = set()

    trend = "Neutral"

    protected_high = None
    protected_low = None

    for i in range(len(data)):

        candle = data.iloc[i]

        available_swings = swing_data[
            swing_data["Confirmation Date"] < candle["Date"]
        ]

        available_highs = available_swings[
            available_swings["Type"] == "Swing High"
        ]

        available_lows = available_swings[
            available_swings["Type"] == "Swing Low"
        ]

        current_high = None
        current_low = None

        if not available_highs.empty:

            current_high = available_highs.iloc[-1]

        if not available_lows.empty:

            current_low = available_lows.iloc[-1]

        bullish_break = False
        bearish_break = False

        break_price = None
        break_start_date = None
        break_start_index = None

        if current_high is not None:

            high_index = int(current_high["Index"])

            if high_index not in broken_highs:

                if break_method == "Close":

                    bullish_break = (
                        candle["Close"] > current_high["Price"]
                    )

                else:

                    bullish_break = (
                        candle["High"] > current_high["Price"]
                    )

                if bullish_break:

                    break_price = current_high["Price"]
                    break_start_date = current_high["Date"]
                    break_start_index = high_index

        if current_low is not None:

            low_index = int(current_low["Index"])

            if low_index not in broken_lows:

                if break_method == "Close":

                    bearish_break = (
                        candle["Close"] < current_low["Price"]
                    )

                else:

                    bearish_break = (
                        candle["Low"] < current_low["Price"]
                    )

                if bearish_break:

                    break_price = current_low["Price"]
                    break_start_date = current_low["Date"]
                    break_start_index = low_index

        if not bullish_break and not bearish_break:
            continue

        if bullish_break and bearish_break:

            continue

        direction = (
            "Bullish"
            if bullish_break
            else "Bearish"
        )

        index = i

        displacement = detect_displacement(
            data,
            index,
            multiplier=displacement_multiplier
        )

        if require_displacement and not displacement:
            continue

        # Mark a level as broken only after the event is accepted. If one
        # candle crosses both sides, keep both levels eligible for later bars.
        if bullish_break and current_high is not None:
            broken_highs.add(int(current_high["Index"]))
        if bearish_break and current_low is not None:
            broken_lows.add(int(current_low["Index"]))

        previous_trend = trend

        if previous_trend == "Neutral":

            event_type = "BOS"

        elif previous_trend == direction:

            event_type = "BOS"

        else:

            event_type = "CHoCH"

        if event_type == "CHoCH" and displacement:

            event_type = "MSS"

        if direction == "Bullish":

            protected_low = (
                current_low["Price"]
                if current_low is not None
                else protected_low
            )

            protected_high = None

            trend = "Bullish"

        else:

            protected_high = (
                current_high["Price"]
                if current_high is not None
                else protected_high
            )

            protected_low = None

            trend = "Bearish"

        events.append({

            "Event ID": str(uuid.uuid4())[:8],

            "Date": candle["Date"],

            "Index": index,

            "Event Type": event_type,

            "Direction": direction,

            "Structure": structure_type,

            "Break Level": break_price,

            "Break Start Date": break_start_date,

            "Break Start Index": break_start_index,

            "Break Price": (
                candle["Close"]
                if break_method == "Close"
                else (
                    candle["High"]
                    if direction == "Bullish"
                    else candle["Low"]
                )
            ),

            "Previous Trend": previous_trend,

            "New Trend": trend,

            "Displacement": displacement,

            "Protected High": protected_high,

            "Protected Low": protected_low,

            "Confirmation Status": "Confirmed",

            "Break Method": break_method

        })

    return pd.DataFrame(events)


# ------------------------------------------------------------
# INTERNAL + EXTERNAL STRUCTURE
# ------------------------------------------------------------

@st.cache_data(show_spinner=False)
def run_market_structure_engine(
    df,
    external_left=5,
    external_right=5,
    internal_left=2,
    internal_right=2,
    break_method="Close",
    displacement_multiplier=1.5
):

    result = {}

    if df is None or df.empty:

        return result

    data = df.copy()

    data = data.sort_values(
        "Date"
    ).reset_index(drop=True)

    # EXTERNAL STRUCTURE

    external_swings = detect_swing_points(
        data,
        left=external_left,
        right=external_right,
        structure_type="External"
    )

    external_swings = classify_swing_points(
        external_swings
    )

    external_events = detect_structure_breaks(
        data,
        external_swings,
        break_method=break_method,
        structure_type="External",
        displacement_multiplier=displacement_multiplier
    )

    # INTERNAL STRUCTURE

    internal_swings = detect_swing_points(
        data,
        left=internal_left,
        right=internal_right,
        structure_type="Internal"
    )

    internal_swings = classify_swing_points(
        internal_swings
    )

    internal_events = detect_structure_breaks(
        data,
        internal_swings,
        break_method=break_method,
        structure_type="Internal",
        displacement_multiplier=displacement_multiplier
    )

    # PROVISIONAL SWINGS

    provisional_external = detect_provisional_swings(
        data,
        left=external_left,
        structure_type="External"
    )

    provisional_internal = detect_provisional_swings(
        data,
        left=internal_left,
        structure_type="Internal"
    )

    result["external_swings"] = external_swings

    result["external_events"] = external_events

    result["internal_swings"] = internal_swings

    result["internal_events"] = internal_events

    result["provisional_external"] = provisional_external

    result["provisional_internal"] = provisional_internal

    return result


# ------------------------------------------------------------
# PROTECTED HIGH / LOW SUMMARY
# ------------------------------------------------------------

def get_protected_levels(events):

    if events is None or events.empty:

        return {
            "Protected High": None,
            "Protected Low": None,
            "Trend": "Neutral"
        }

    latest = events.iloc[-1]

    return {

        "Protected High": latest.get(
            "Protected High",
            None
        ),

        "Protected Low": latest.get(
            "Protected Low",
            None
        ),

        "Trend": latest.get(
            "New Trend",
            "Neutral"
        )

    }


# ------------------------------------------------------------
# STRUCTURE ENGINE DISPLAY
# ------------------------------------------------------------

def display_structure_analysis(df):

    st.divider()

    st.header(
        "🏗️ Smart Money Market Structure"
    )

    if df is None or df.empty:

        st.warning(
            "Structure analysis-এর জন্য Historical OHLCV data প্রয়োজন।"
        )

        return {}

    settings_col1, settings_col2, settings_col3 = st.columns(3)

    with settings_col1:

        external_sensitivity = st.number_input(
            "External Swing Sensitivity",
            min_value=2,
            max_value=20,
            value=5
        )

    with settings_col2:

        internal_sensitivity = st.number_input(
            "Internal Swing Sensitivity",
            min_value=1,
            max_value=10,
            value=2
        )

    with settings_col3:

        break_method = st.selectbox(
            "Structure Break Method",
            ["Close", "Wick"]
        )

    with st.expander("Advanced Structure Settings"):

        displacement_multiplier = st.slider(
            "Displacement Multiplier",
            min_value=1.0,
            max_value=4.0,
            value=1.5,
            step=0.1
        )

    result = run_market_structure_engine(

        df,

        external_left=external_sensitivity,

        external_right=external_sensitivity,

        internal_left=internal_sensitivity,

        internal_right=internal_sensitivity,

        break_method=break_method,

        displacement_multiplier=displacement_multiplier

    )

    if not result:

        st.warning(
            "Structure calculation could not be completed."
        )

        return {}

    external_events = result["external_events"]

    internal_events = result["internal_events"]

    external_swings = result["external_swings"]

    internal_swings = result["internal_swings"]

    # MARKET DIRECTION

    protected = get_protected_levels(
        external_events
    )

    st.subheader(
        "📌 External Market Structure"
    )

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Market Trend",
        protected["Trend"]
    )

    metric2.metric(
        "Protected High",
        format_number(protected["Protected High"])
    )

    metric3.metric(
        "Protected Low",
        format_number(protected["Protected Low"])
    )

    # EXTERNAL EVENTS

    st.subheader(
        "External BOS / CHoCH / MSS"
    )

    if external_events.empty:

        st.info(
            "No confirmed external structure break detected."
        )

    else:

        st.dataframe(
            external_events.sort_values(
                "Date",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

    # INTERNAL EVENTS

    st.subheader(
        "Internal Structure Events"
    )

    if internal_events.empty:

        st.info(
            "No confirmed internal structure break detected."
        )

    else:

        st.dataframe(
            internal_events.sort_values(
                "Date",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

    # SWING POINTS

    with st.expander(
        "External Swing High / Low"
    ):

        st.dataframe(
            external_swings.sort_values(
                "Index",
                ascending=False
            ) if not external_swings.empty else external_swings,
            use_container_width=True,
            hide_index=True
        )

    with st.expander(
        "Internal Swing High / Low"
    ):

        st.dataframe(
            internal_swings.sort_values(
                "Index",
                ascending=False
            ) if not internal_swings.empty else internal_swings,
            use_container_width=True,
            hide_index=True
        )

    # PROVISIONAL SWINGS

    with st.expander(
        "Unconfirmed / Provisional Swing Points"
    ):

        st.write(
            "এই পয়েন্টগুলো এখনো right-side confirmation পায়নি। "
            "তাই এগুলো confirmed historical signal নয়।"
        )

        st.write(
            "External Provisional Swings"
        )

        st.dataframe(
            result["provisional_external"],
            use_container_width=True,
            hide_index=True
        )

        st.write(
            "Internal Provisional Swings"
        )

        st.dataframe(
            result["provisional_internal"],
            use_container_width=True,
            hide_index=True
        )

    return result


# ============================================================
# END OF PART 2
# ============================================================

# ============================================================
# PART 3: ADVANCED SMART MONEY CONCEPTS ENGINE
# ============================================================


# ------------------------------------------------------------
# 1. ORDER BLOCK DETECTION
# ------------------------------------------------------------

def detect_order_blocks(
    df,
    structure_events,
    lookback=10,
    zone_method="Full Candle"
):

    data = df.copy().reset_index(drop=True)

    order_blocks = []

    if data.empty or structure_events is None:
        return pd.DataFrame()

    if structure_events.empty:
        return pd.DataFrame()

    for _, event in structure_events.iterrows():

        event_index = int(event["Index"])

        direction = event["Direction"]

        search_start = max(
            0,
            event_index - lookback
        )

        candidates = []

        for j in range(search_start, event_index):

            candle = data.iloc[j]

            if direction == "Bullish":

                if candle["Close"] < candle["Open"]:
                    candidates.append(j)

            elif direction == "Bearish":

                if candle["Close"] > candle["Open"]:
                    candidates.append(j)

        if not candidates:
            continue

        ob_index = candidates[-1]

        ob_candle = data.iloc[ob_index]

        if zone_method == "Body Only":

            zone_high = max(
                ob_candle["Open"],
                ob_candle["Close"]
            )

            zone_low = min(
                ob_candle["Open"],
                ob_candle["Close"]
            )

        else:

            zone_high = ob_candle["High"]

            zone_low = ob_candle["Low"]

        if zone_high <= zone_low:
            continue

        order_blocks.append({

            "OB ID": str(uuid.uuid4())[:8],

            "Date": ob_candle["Date"],

            "Index": ob_index,

            "Direction": direction,

            "Zone High": zone_high,

            "Zone Low": zone_low,

            "Midpoint": (
                zone_high + zone_low
            ) / 2,

            "Related Event": event["Event Type"],

            "Structure": event["Structure"],

            "Break Date": event["Date"],

            "Break Index": event_index,

            "Displacement Confirmed": bool(event.get("Displacement", False)),

            "Status": "Fresh"

        })

    return pd.DataFrame(order_blocks)


# ------------------------------------------------------------
# ORDER BLOCK STATUS
# ------------------------------------------------------------

def update_order_block_status(
    df,
    order_blocks
):

    if order_blocks is None or order_blocks.empty:
        return pd.DataFrame()

    data = df.copy().reset_index(drop=True)

    result = order_blocks.copy()

    for idx, ob in result.iterrows():

        # An Order Block becomes actionable only after its structure break.
        # Pre-break retests must not mark a not-yet-confirmed block mitigated.
        start_index = int(ob.get("Break Index", ob["Index"])) + 1

        direction = ob["Direction"]

        zone_high = float(ob["Zone High"])

        zone_low = float(ob["Zone Low"])

        status = "Fresh"
        end_date = pd.NaT

        for i in range(start_index, len(data)):

            candle = data.iloc[i]

            if direction == "Bullish":

                if candle["Close"] < zone_low:
                    status = "Invalidated"
                    end_date = candle["Date"]
                    break

                if candle["Low"] <= zone_high:
                    status = "Mitigated"
                    end_date = candle["Date"]
                    break

            else:

                if candle["Close"] > zone_high:
                    status = "Invalidated"
                    end_date = candle["Date"]
                    break

                if candle["High"] >= zone_low:
                    status = "Mitigated"
                    end_date = candle["Date"]
                    break

        result.loc[idx, "Status"] = status
        result.loc[idx, "End Date"] = end_date

    return result




# ------------------------------------------------------------
# USER TECHNICAL ZONE POINT SCORE (MAX 13)
# ------------------------------------------------------------

def score_zone_technical_points(df, order_blocks, mtf_results=None):
    """Calculate the user's separate 0-12 zone score.
    Sector support is deliberately 0/unavailable until verified sector data exists.
    """
    if df is None or df.empty or order_blocks is None or order_blocks.empty:
        return order_blocks

    data = df.copy().reset_index(drop=True)
    result = order_blocks.copy()
    close = pd.to_numeric(data["Close"], errors="coerce")
    open_ = pd.to_numeric(data["Open"], errors="coerce")
    high = pd.to_numeric(data["High"], errors="coerce")
    low = pd.to_numeric(data["Low"], errors="coerce")
    ema20 = close.ewm(span=20, adjust=False, min_periods=20).mean()
    delta = close.diff()
    gains = delta.clip(lower=0).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    losses = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    rs = gains / losses.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.fillna(50)

    atr = calculate_atr(data)
    atr = pd.to_numeric(atr, errors="coerce")
    _trend_frame = causal_smc_trend_series(data)
    _latest_trend = int(_trend_frame["Trend"].iloc[-1]) if not _trend_frame.empty else 0
    points_rows = []

    for _, ob in result.iterrows():
        direction = str(ob.get("Direction", ""))
        origin = max(0, min(len(data) - 1, int(ob.get("Index", 0))))
        break_idx = max(origin, min(len(data) - 1, int(ob.get("Break Index", origin))))
        segment_start = min(origin + 1, break_idx)
        segment = data.iloc[segment_start:break_idx + 1]

        # Strength: count directional impulse candles (body >= 1.0 ATR).
        exciting = []
        for k in range(segment_start, break_idx + 1):
            body = abs(float(close.iloc[k]) - float(open_.iloc[k]))
            atr_k = float(atr.iloc[k]) if pd.notna(atr.iloc[k]) else 0.0
            directional = (close.iloc[k] > open_.iloc[k]) if direction == "Bullish" else (close.iloc[k] < open_.iloc[k])
            if directional and atr_k > 0 and body >= atr_k:
                exciting.append(k)

        gap_confirmed = False
        for k in exciting:
            if k <= 0:
                continue
            if direction == "Bullish" and float(low.iloc[k]) > float(high.iloc[k - 1]):
                gap_confirmed = True
            elif direction == "Bearish" and float(high.iloc[k]) < float(low.iloc[k - 1]):
                gap_confirmed = True

        strength_pts = 2 if len(exciting) >= 2 or (len(exciting) >= 1 and gap_confirmed) else (1 if len(exciting) == 1 else 0)

        # Base candles: small-body candles before the first qualifying impulse.
        first_impulse = exciting[0] if exciting else break_idx
        base_count = 0
        for k in range(origin + 1, first_impulse):
            body = abs(float(close.iloc[k]) - float(open_.iloc[k]))
            atr_k = float(atr.iloc[k]) if pd.notna(atr.iloc[k]) else 0.0
            if atr_k > 0 and body <= 0.5 * atr_k:
                base_count += 1
        base_pts = 2 if 1 <= base_count <= 3 else (1 if 4 <= base_count <= 5 else 0)

        # Count actual post-break zone revisits; invalidated zones are not active candidates.
        zone_high = float(ob["Zone High"])
        zone_low = float(ob["Zone Low"])
        touches = 0
        scan_start = min(len(data), break_idx + 1)
        was_inside = False
        for k in range(scan_start, len(data)):
            inside = float(high.iloc[k]) >= zone_low and float(low.iloc[k]) <= zone_high
            if inside and not was_inside:
                touches += 1
            was_inside = inside
        freshness_pts = 3 if touches == 0 else (1.5 if touches == 1 else 0)

        # MTF: full point only when every available higher timeframe agrees.
        higher_trends = []
        if mtf_results:
            for tf in ("Weekly", "Monthly"):
                tf_result = mtf_results.get(tf, {})
                trend = tf_result.get("Trend", "Unavailable")
                if tf_result.get("Status") == "Available" and trend in ("Bullish", "Bearish"):
                    higher_trends.append(trend)
        mtf_pts = 1 if higher_trends and all(t == direction for t in higher_trends) else 0

        latest_close = float(close.iloc[-1])
        latest_ema = float(ema20.iloc[-1]) if pd.notna(ema20.iloc[-1]) else np.nan
        ema_pts = 1 if np.isfinite(latest_ema) and ((direction == "Bullish" and latest_close > latest_ema) or (direction == "Bearish" and latest_close < latest_ema)) else 0

        latest_rsi = float(rsi.iloc[-1])
        rsi_pts = 1 if ((direction == "Bullish" and latest_rsi >= 50) or (direction == "Bearish" and latest_rsi <= 50)) else 0

        # No verified sector-strength feed is currently connected: do not invent this point.
        sector_pts = 0

        # A detected OB linked to a confirmed structure event is a valid origin.
        origin_pts = 1 if str(ob.get("Related Event", "")) in ("BOS", "CHoCH", "MSS") else 0
        trend_pts = 1 if ((_latest_trend == 1 and direction == "Bullish") or (_latest_trend == -1 and direction == "Bearish")) else 0

        total = strength_pts + base_pts + freshness_pts + mtf_pts + ema_pts + rsi_pts + sector_pts + origin_pts + trend_pts
        points_rows.append({
            "Technical Points": round(total, 1),
            "Technical Max": 13,
            "Technical Grade": "Exceptional" if total >= 11.7 else "Very Strong" if total >= 10.4 else "Strong" if total >= 9.1 else "Moderate" if total >= 7.8 else "Weak",
            "Strength Pts": strength_pts,
            "Base Candle Pts": base_pts,
            "Freshness Pts": freshness_pts,
            "MTF Pts": mtf_pts,
            "EMA20 Pts": ema_pts,
            "RSI Pts": rsi_pts,
            "Sector Pts": sector_pts,
            "Sector Data": "Unavailable",
            "Origin Pts": origin_pts,
            "Trend Pts": trend_pts,
            "Retest Count": touches,
            "Exciting Candles": len(exciting),
            "Base Candle Count": base_count,
        })

    return pd.concat([result, pd.DataFrame(points_rows, index=result.index)], axis=1)


# ------------------------------------------------------------
# ORDER BLOCK QUALITY SCORE (0-100)
# ------------------------------------------------------------

def score_order_blocks(df, order_blocks):
    """Rank OB quality using confirmed structure, displacement, freshness,
    recency, zone width and current-price proximity. This is not a probability.
    """
    if df is None or df.empty or order_blocks is None or order_blocks.empty:
        return pd.DataFrame() if order_blocks is None else order_blocks

    data = df.copy().reset_index(drop=True)
    result = order_blocks.copy()
    atr_series = calculate_atr(data)
    current_price = float(data.iloc[-1]["Close"])
    current_atr = float(atr_series.iloc[-1]) if len(atr_series) else 0.0
    current_atr = current_atr if np.isfinite(current_atr) and current_atr > 0 else max(abs(current_price) * 0.01, 0.01)
    last_index = len(data) - 1

    scores = []
    for _, ob in result.iterrows():
        score = 0
        reasons = []

        if bool(ob.get("Displacement Confirmed", False)):
            score += 25
            reasons.append("Displacement")

        event_type = str(ob.get("Related Event", ""))
        if event_type == "MSS":
            score += 20
            reasons.append("MSS")
        elif event_type == "CHoCH":
            score += 15
            reasons.append("CHoCH")
        elif event_type == "BOS":
            score += 10
            reasons.append("BOS")

        status = str(ob.get("Status", ""))
        if status == "Fresh":
            score += 20
            reasons.append("Fresh")
        elif status == "Mitigated":
            score += 8
            reasons.append("Mitigated")

        ob_index = int(ob.get("Index", 0))
        bars_ago = max(0, last_index - ob_index)
        recency_points = max(0, int(round(15 * (1 - min(bars_ago, 120) / 120))))
        score += recency_points
        if recency_points:
            reasons.append("Recent")

        zone_width = abs(float(ob["Zone High"]) - float(ob["Zone Low"]))
        width_atr = zone_width / current_atr
        if width_atr <= 1.5:
            score += 10
            reasons.append("Compact zone")
        elif width_atr <= 2.5:
            score += 5

        if current_price >= float(ob["Zone Low"]) and current_price <= float(ob["Zone High"]):
            proximity_points = 10
        else:
            distance = min(
                abs(current_price - float(ob["Zone High"])),
                abs(current_price - float(ob["Zone Low"]))
            )
            proximity_points = 5 if distance <= 2 * current_atr else 0
        score += proximity_points
        if proximity_points:
            reasons.append("Near price")

        scores.append({
            "Zone Score": min(100, score),
            "Score Grade": "A+" if score >= 85 else "A" if score >= 75 else "B" if score >= 60 else "C" if score >= 45 else "Weak",
            "Score Factors": ", ".join(reasons) if reasons else "Limited confirmation",
            "Bars Since OB": bars_ago,
            "Zone Width (ATR)": round(width_atr, 2)
        })

    score_df = pd.DataFrame(scores, index=result.index)
    return pd.concat([result, score_df], axis=1)



# ------------------------------------------------------------
# 2. FAIR VALUE GAP DETECTION
# ------------------------------------------------------------

def detect_fair_value_gaps(
    df,
    minimum_gap_percent=0.0
):

    data = df.copy().reset_index(drop=True)

    gaps = []

    if len(data) < 3:
        return pd.DataFrame()

    for i in range(2, len(data)):

        first = data.iloc[i - 2]

        middle = data.iloc[i - 1]

        third = data.iloc[i]

        # BULLISH FVG

        if first["High"] < third["Low"]:

            gap_low = first["High"]

            gap_high = third["Low"]

            gap_size = gap_high - gap_low

            reference_price = abs(
                middle["Close"]
            )

            gap_percent = (
                gap_size / reference_price * 100
                if reference_price > 0
                else 0
            )

            if gap_percent >= minimum_gap_percent:

                gaps.append({

                    "FVG ID": str(uuid.uuid4())[:8],

                    "Date": third["Date"],

                    "Index": i,

                    "Direction": "Bullish",

                    "Zone High": gap_high,

                    "Zone Low": gap_low,

                    "Gap Size": gap_size,

                    "Gap Percent": gap_percent,

                    "Middle Candle Date": middle["Date"],

                    "Status": "Fresh"

                })

        # BEARISH FVG

        if first["Low"] > third["High"]:

            gap_high = first["Low"]

            gap_low = third["High"]

            gap_size = gap_high - gap_low

            reference_price = abs(
                middle["Close"]
            )

            gap_percent = (
                gap_size / reference_price * 100
                if reference_price > 0
                else 0
            )

            if gap_percent >= minimum_gap_percent:

                gaps.append({

                    "FVG ID": str(uuid.uuid4())[:8],

                    "Date": third["Date"],

                    "Index": i,

                    "Direction": "Bearish",

                    "Zone High": gap_high,

                    "Zone Low": gap_low,

                    "Gap Size": gap_size,

                    "Gap Percent": gap_percent,

                    "Middle Candle Date": middle["Date"],

                    "Status": "Fresh"

                })

    return pd.DataFrame(gaps)


# ------------------------------------------------------------
# FVG MITIGATION AND INVALIDATION
# ------------------------------------------------------------

def update_fvg_status(
    df,
    fvgs
):

    if fvgs is None or fvgs.empty:
        return pd.DataFrame()

    data = df.copy().reset_index(drop=True)

    result = fvgs.copy()

    for idx, fvg in result.iterrows():

        start_index = int(fvg["Index"]) + 1

        direction = fvg["Direction"]

        zone_high = float(fvg["Zone High"])

        zone_low = float(fvg["Zone Low"])

        status = "Fresh"
        end_date = pd.NaT

        for i in range(start_index, len(data)):

            candle = data.iloc[i]

            if direction == "Bullish":

                if candle["Close"] < zone_low:
                    status = "Invalidated"
                    end_date = candle["Date"]
                    break

                if candle["Low"] <= zone_low:
                    status = "Fully Mitigated"
                    end_date = candle["Date"]
                    break

                if candle["Low"] <= zone_high:
                    status = "Partially Mitigated"

            else:

                if candle["Close"] > zone_high:
                    status = "Invalidated"
                    end_date = candle["Date"]
                    break

                if candle["High"] >= zone_high:
                    status = "Fully Mitigated"
                    end_date = candle["Date"]
                    break

                if candle["High"] >= zone_low:
                    status = "Partially Mitigated"

        result.loc[idx, "Status"] = status
        result.loc[idx, "End Date"] = end_date

    return result


# ------------------------------------------------------------
# 3. EQUAL HIGH / EQUAL LOW DETECTION
# ------------------------------------------------------------

def detect_equal_highs_lows(
    swings,
    tolerance_percent=0.15
):

    if swings is None or swings.empty:
        return pd.DataFrame()

    data = swings.copy()

    results = []

    highs = data[
        data["Type"] == "Swing High"
    ].sort_values("Index")

    lows = data[
        data["Type"] == "Swing Low"
    ].sort_values("Index")

    # EQUAL HIGHS

    high_records = highs.to_dict("records")

    for i in range(len(high_records)):

        first = high_records[i]

        for j in range(i + 1, len(high_records)):

            second = high_records[j]

            base = abs(first["Price"])

            if base == 0:
                continue

            difference = abs(
                first["Price"] - second["Price"]
            )

            tolerance = (
                base * tolerance_percent / 100
            )

            if difference <= tolerance:

                results.append({

                    "Type": "Equal High",

                    "Direction": "BSL",

                    "First Date": first["Date"],

                    "Second Date": second["Date"],

                    "Confirmation Date": max(
                        pd.to_datetime(first.get("Confirmation Date", first["Date"])),
                        pd.to_datetime(second.get("Confirmation Date", second["Date"]))
                    ),

                    "First Price": first["Price"],

                    "Second Price": second["Price"],

                    "Level": (
                        first["Price"] + second["Price"]
                    ) / 2,

                    "Tolerance %": tolerance_percent

                })

                break

    # EQUAL LOWS

    low_records = lows.to_dict("records")

    for i in range(len(low_records)):

        first = low_records[i]

        for j in range(i + 1, len(low_records)):

            second = low_records[j]

            base = abs(first["Price"])

            if base == 0:
                continue

            difference = abs(
                first["Price"] - second["Price"]
            )

            tolerance = (
                base * tolerance_percent / 100
            )

            if difference <= tolerance:

                results.append({

                    "Type": "Equal Low",

                    "Direction": "SSL",

                    "First Date": first["Date"],

                    "Second Date": second["Date"],

                    "Confirmation Date": max(
                        pd.to_datetime(first.get("Confirmation Date", first["Date"])),
                        pd.to_datetime(second.get("Confirmation Date", second["Date"]))
                    ),

                    "First Price": first["Price"],

                    "Second Price": second["Price"],

                    "Level": (
                        first["Price"] + second["Price"]
                    ) / 2,

                    "Tolerance %": tolerance_percent

                })

                break

    return pd.DataFrame(results)


# ------------------------------------------------------------
# 4. LIQUIDITY POOLS
# ------------------------------------------------------------

def detect_liquidity_pools(
    swings,
    tolerance_percent=0.15
):

    if swings is None or swings.empty:
        return pd.DataFrame()

    equal_levels = detect_equal_highs_lows(
        swings,
        tolerance_percent
    )

    pools = []

    if not equal_levels.empty:

        for _, row in equal_levels.iterrows():

            pools.append({

                "Pool ID": str(uuid.uuid4())[:8],

                "Date": row["Second Date"],

                "Confirmation Date": row.get("Confirmation Date", row["Second Date"]),

                "Liquidity Type": row["Direction"],

                "Pool Type": row["Type"],

                "Level": row["Level"],

                "Status": "Potential Liquidity",

                "Source": "Equal High / Equal Low"

            })

    # INDIVIDUAL SWING LIQUIDITY

    for _, swing in swings.iterrows():

        if swing["Type"] == "Swing High":

            liquidity_type = "BSL"

        else:

            liquidity_type = "SSL"

        pools.append({

            "Pool ID": str(uuid.uuid4())[:8],

            "Date": swing["Date"],

            "Confirmation Date": swing.get("Confirmation Date", swing["Date"]),

            "Liquidity Type": liquidity_type,

            "Pool Type": swing["Type"],

            "Level": swing["Price"],

            "Status": "Potential Liquidity",

            "Source": "Confirmed Swing"

        })

    return pd.DataFrame(pools)


# ------------------------------------------------------------
# 5. LIQUIDITY SWEEP DETECTION
# ------------------------------------------------------------

def detect_liquidity_sweeps(
    df,
    liquidity_pools
):

    if (
        df is None
        or df.empty
        or liquidity_pools is None
        or liquidity_pools.empty
    ):

        return pd.DataFrame()

    data = df.copy().reset_index(drop=True)

    sweeps = []

    for _, pool in liquidity_pools.iterrows():

        level = float(pool["Level"])

        liquidity_type = pool["Liquidity Type"]

        pool_date = pool.get("Confirmation Date", pool["Date"])

        for i in range(len(data)):

            candle = data.iloc[i]

            if candle["Date"] <= pool_date:
                continue

            if liquidity_type == "BSL":

                swept = (
                    candle["High"] > level
                    and candle["Close"] < level
                )

                if swept:

                    sweeps.append({

                        "Date": candle["Date"],

                        "Index": i,

                        "Liquidity Type": "BSL",

                        "Direction": "Bearish",

                        "Swept Level": level,

                        "Sweep Price": candle["High"],

                        "Close Price": candle["Close"],

                        "Confirmation": "Wick Sweep + Close Back"

                    })

                    break

            elif liquidity_type == "SSL":

                swept = (
                    candle["Low"] < level
                    and candle["Close"] > level
                )

                if swept:

                    sweeps.append({

                        "Date": candle["Date"],

                        "Index": i,

                        "Liquidity Type": "SSL",

                        "Direction": "Bullish",

                        "Swept Level": level,

                        "Sweep Price": candle["Low"],

                        "Close Price": candle["Close"],

                        "Confirmation": "Wick Sweep + Close Back"

                    })

                    break

    if not sweeps:
        return pd.DataFrame()

    # Keep chronological order so downstream "recent sweeps" means recent in time.
    return pd.DataFrame(sweeps).sort_values("Date").reset_index(drop=True)


# ------------------------------------------------------------
# 6. PREMIUM / DISCOUNT / EQUILIBRIUM
# ------------------------------------------------------------

def calculate_premium_discount(
    df,
    swings
):
    """Use the latest confirmed opposing swing pair as one coherent dealing range."""

    if df is None or df.empty or swings is None or swings.empty:
        return {}

    data = swings.copy()
    if "Confirmation Date" in data.columns:
        latest_date = pd.to_datetime(df.iloc[-1]["Date"])
        data["Confirmation Date"] = pd.to_datetime(data["Confirmation Date"])
        data = data[data["Confirmation Date"] <= latest_date]

    data = data.sort_values(["Index", "Date"]).reset_index(drop=True)
    if len(data) < 2:
        return {}

    # Find the most recent consecutive opposing swing pair. Do not combine
    # an unrelated latest high and latest low from different market legs.
    pair = None
    for i in range(len(data) - 1, 0, -1):
        newer = data.iloc[i]
        older = data.iloc[i - 1]
        if newer["Type"] != older["Type"]:
            pair = (older, newer)
            break

    if pair is None:
        return {}

    first, second = pair
    high_row = first if first["Type"] == "Swing High" else second
    low_row = first if first["Type"] == "Swing Low" else second

    range_high = float(high_row["Price"])
    range_low = float(low_row["Price"])
    if not np.isfinite(range_high) or not np.isfinite(range_low) or range_high <= range_low:
        return {}

    equilibrium = (range_high + range_low) / 2
    current_price = float(df.iloc[-1]["Close"])
    zone = "Premium" if current_price > equilibrium else (
        "Discount" if current_price < equilibrium else "Equilibrium"
    )

    return {
        "Range High": range_high,
        "Range Low": range_low,
        "Equilibrium": equilibrium,
        "Current Price": current_price,
        "Current Zone": zone,
        "Range Size": range_high - range_low,
        "Range High Date": high_row["Date"],
        "Range Low Date": low_row["Date"],
        "Range Method": "Latest confirmed opposing swing pair"
    }


# ------------------------------------------------------------
# 7. DISPLACEMENT HISTORY
# ------------------------------------------------------------

def build_displacement_history(
    df,
    multiplier=1.5,
    atr_period=14
):

    if df is None or df.empty:
        return pd.DataFrame()

    data = df.copy().reset_index(drop=True)

    atr = calculate_atr(
        data,
        period=atr_period
    )

    records = []

    for i in range(len(data)):

        candle = data.iloc[i]

        body = abs(
            candle["Close"] - candle["Open"]
        )

        candle_range = (
            candle["High"] - candle["Low"]
        )

        current_atr = atr.iloc[i]

        if pd.isna(current_atr) or current_atr <= 0:
            continue

        if (
            body >= current_atr * multiplier
            and candle_range >= current_atr * multiplier
        ):

            if candle["Close"] > candle["Open"]:

                direction = "Bullish"

            elif candle["Close"] < candle["Open"]:

                direction = "Bearish"

            else:

                direction = "Neutral"

            records.append({

                "Date": candle["Date"],

                "Index": i,

                "Direction": direction,

                "Open": candle["Open"],

                "High": candle["High"],

                "Low": candle["Low"],

                "Close": candle["Close"],

                "Body Size": body,

                "Candle Range": candle_range,

                "ATR": current_atr,

                "Displacement Ratio": (
                    body / current_atr
                )

            })

    return pd.DataFrame(records)


# ------------------------------------------------------------
# 8. ADVANCED SMC ENGINE INTEGRATION
# ------------------------------------------------------------

@st.cache_data(show_spinner=False)
def run_advanced_smc_engine(
    df,
    structure_result,
    ob_lookback=10,
    ob_zone_method="Full Candle",
    fvg_minimum_percent=0.0,
    equal_tolerance=0.15,
    displacement_multiplier=1.5
):

    result = {}

    if df is None or df.empty:
        return result

    if not structure_result:
        return result

    external_swings = structure_result.get(
        "external_swings",
        pd.DataFrame()
    )

    external_events = structure_result.get(
        "external_events",
        pd.DataFrame()
    )

    # ORDER BLOCKS

    obs = detect_order_blocks(
        df,
        external_events,
        lookback=ob_lookback,
        zone_method=ob_zone_method
    )

    obs = update_order_block_status(
        df,
        obs
    )

    obs = score_order_blocks(
        df,
        obs
    )

    # FAIR VALUE GAPS

    fvgs = detect_fair_value_gaps(
        df,
        minimum_gap_percent=fvg_minimum_percent
    )

    fvgs = update_fvg_status(
        df,
        fvgs
    )

    # EQUAL HIGHS / LOWS

    equal_levels = detect_equal_highs_lows(
        external_swings,
        tolerance_percent=equal_tolerance
    )

    # LIQUIDITY POOLS

    liquidity = detect_liquidity_pools(
        external_swings,
        tolerance_percent=equal_tolerance
    )

    # LIQUIDITY SWEEPS

    sweeps = detect_liquidity_sweeps(
        df,
        liquidity
    )

    # PREMIUM / DISCOUNT

    premium_discount = calculate_premium_discount(
        df,
        external_swings
    )

    # DISPLACEMENT

    displacement = build_displacement_history(
        df,
        multiplier=displacement_multiplier
    )

    result["order_blocks"] = obs

    result["fvgs"] = fvgs

    result["equal_levels"] = equal_levels

    result["liquidity"] = liquidity

    result["sweeps"] = sweeps

    result["premium_discount"] = premium_discount

    result["displacement"] = displacement

    return result


# ============================================================
# END OF PART 3
# ============================================================

# ============================================================
# PART 4: MTF + CONFLUENCE + CHART + EVENT HISTORY
# ============================================================


# ------------------------------------------------------------
# 1. MULTI-TIMEFRAME DATA
# ------------------------------------------------------------

def resample_ohlcv(df, timeframe="Weekly"):

    if df is None or df.empty:
        return pd.DataFrame()

    data = df.copy()

    data["Date"] = pd.to_datetime(data["Date"])

    data = data.set_index("Date").sort_index()

    if timeframe == "Weekly":
        rule = "W-FRI"

    elif timeframe == "Monthly":
        rule = "ME"

    elif timeframe == "Quarterly":
        rule = "QE-DEC"

    else:
        return data.reset_index()

    try:

        result = data.resample(rule).agg({

            "Open": "first",
            "High": "max",
            "Low": "min",
            "Close": "last",
            "Volume": "sum"

        })

    except ValueError:

        if timeframe == "Monthly":

            result = data.resample("M").agg({

                "Open": "first",
                "High": "max",
                "Low": "min",
                "Close": "last",
                "Volume": "sum"

            })

        elif timeframe == "Quarterly":
            result = data.resample("Q-DEC").agg({
                "Open": "first",
                "High": "max",
                "Low": "min",
                "Close": "last",
                "Volume": "sum"
            })

        else:
            raise

    result = result.dropna(
        subset=["Open", "High", "Low", "Close"]
    )

    result = result.reset_index()

    return result


# ------------------------------------------------------------
# 2. MULTI-TIMEFRAME STRUCTURE ANALYSIS
# ------------------------------------------------------------

@st.cache_data(ttl=3600, show_spinner=False)
def run_multi_timeframe_analysis(df):

    results = {}

    if df is None or df.empty:
        return results

    timeframe_data = {

        "Daily": df.copy(),

        "Weekly": resample_ohlcv(
            df,
            "Weekly"
        ),

        "Monthly": resample_ohlcv(
            df,
            "Monthly"
        )

    }

    for timeframe, timeframe_df in timeframe_data.items():

        if timeframe_df is None or len(timeframe_df) < 15:

            results[timeframe] = {

                "Status": "Insufficient Data",

                "Trend": "Unavailable",

                "Events": pd.DataFrame(),

                "Candles": len(timeframe_df)

            }

            continue

        structure = run_market_structure_engine(

            timeframe_df,

            external_left=5,

            external_right=5,

            internal_left=2,

            internal_right=2,

            break_method="Close"

        )

        external_events = structure.get(
            "external_events",
            pd.DataFrame()
        )

        protected = get_protected_levels(
            external_events
        )

        results[timeframe] = {

            "Status": "Available",

            "Trend": protected["Trend"],

            "Events": external_events,

            "Structure": structure,

            "Candles": len(timeframe_df)

        }

    return results


# ------------------------------------------------------------
# 2A. WEEKLY / MONTHLY INDEPENDENT DEMAND & SUPPLY ZONES
# ------------------------------------------------------------

@st.cache_data(ttl=3600, show_spinner=False)
def run_higher_timeframe_zone_analysis(df, ob_lookback=10, ob_zone_method="Full Candle"): 
    """Build independent confirmed Weekly and Monthly OB zones.
    The currently forming calendar period is excluded to avoid repainting.
    """
    output = {}
    if df is None or df.empty:
        return output

    today = pd.Timestamp(current_bd_time().date())

    for timeframe in ("Weekly", "Monthly"):
        tf_df = resample_ohlcv(df, timeframe)
        if tf_df is None or tf_df.empty:
            output[timeframe] = pd.DataFrame()
            continue

        period_end = pd.to_datetime(tf_df["Date"], errors="coerce")
        # W-FRI and month-end labels identify the end of each resampled period.
        if period_end.dt.tz is not None:
            period_end = period_end.dt.tz_localize(None)
        tf_df = tf_df.loc[period_end <= today].copy()
        tf_df = tf_df.reset_index(drop=True)

        if len(tf_df) < 15:
            output[timeframe] = pd.DataFrame()
            continue

        structure = run_market_structure_engine(
            tf_df,
            external_left=5,
            external_right=5,
            internal_left=2,
            internal_right=2,
            break_method="Close"
        )
        events = structure.get("external_events", pd.DataFrame())
        zones = detect_order_blocks(
            tf_df,
            events,
            lookback=ob_lookback,
            zone_method=ob_zone_method
        )
        zones = update_order_block_status(tf_df, zones)

        if zones is None or zones.empty:
            output[timeframe] = pd.DataFrame()
            continue

        zones = zones[zones["Status"].isin(["Fresh", "Mitigated"])].copy()
        if zones.empty:
            output[timeframe] = pd.DataFrame()
            continue

        zones["Timeframe"] = timeframe
        zones["Zone Label"] = timeframe + " " + zones["Direction"].map(
            {"Bullish": "Demand", "Bearish": "Supply"}
        )
        output[timeframe] = zones.sort_values("Date").reset_index(drop=True)

    return output


def combine_higher_timeframe_zones(htf_zone_results):
    frames = [
        frame for frame in (htf_zone_results or {}).values()
        if isinstance(frame, pd.DataFrame) and not frame.empty
    ]
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


# ------------------------------------------------------------
# 3. SMC CONFLUENCE SCORE
# ------------------------------------------------------------

def calculate_smc_confluence(
    structure_result,
    advanced_result,
    current_price,
    mtf_results=None,
    data=None
):

    bullish_score = 0
    bearish_score = 0

    bullish_reasons = []
    bearish_reasons = []

    if not structure_result or not advanced_result:

        return {

            "Bullish Score": 0,
            "Bearish Score": 0,
            "Bias": "Insufficient Data",
            "Bullish Reasons": [],
            "Bearish Reasons": []

        }

    external_events = structure_result.get(
        "external_events",
        pd.DataFrame()
    )

    order_blocks = advanced_result.get(
        "order_blocks",
        pd.DataFrame()
    )

    fvgs = advanced_result.get(
        "fvgs",
        pd.DataFrame()
    )

    sweeps = advanced_result.get(
        "sweeps",
        pd.DataFrame()
    )

    premium_discount = advanced_result.get(
        "premium_discount",
        {}
    )

    # EXTERNAL STRUCTURE

    if not external_events.empty:

        latest_event = external_events.iloc[-1]

        if latest_event["Direction"] == "Bullish":

            bullish_score += 25

            bullish_reasons.append(
                "Latest external structure is bullish."
            )

        elif latest_event["Direction"] == "Bearish":

            bearish_score += 25

            bearish_reasons.append(
                "Latest external structure is bearish."
            )

    # ORDER BLOCKS

    if not order_blocks.empty:

        active_obs = order_blocks[
            order_blocks["Status"].isin(
                ["Fresh", "Mitigated"]
            )
        ]

        if not active_obs.empty:

            nearby_bullish = active_obs[
                (active_obs["Direction"] == "Bullish")
                & (current_price >= active_obs["Zone Low"])
                & (current_price <= active_obs["Zone High"])
            ]

            nearby_bearish = active_obs[
                (active_obs["Direction"] == "Bearish")
                & (current_price >= active_obs["Zone Low"])
                & (current_price <= active_obs["Zone High"])
            ]

            if not nearby_bullish.empty:

                bullish_score += 20

                bullish_reasons.append(
                    "Price is inside a bullish Order Block."
                )

            if not nearby_bearish.empty:

                bearish_score += 20

                bearish_reasons.append(
                    "Price is inside a bearish Order Block."
                )

    # FAIR VALUE GAP

    if not fvgs.empty:

        active_fvgs = fvgs[
            fvgs["Status"].isin(
                ["Fresh", "Partially Mitigated"]
            )
        ]

        bullish_fvgs = active_fvgs[
            (active_fvgs["Direction"] == "Bullish")
            & (current_price >= active_fvgs["Zone Low"])
            & (current_price <= active_fvgs["Zone High"])
        ]

        bearish_fvgs = active_fvgs[
            (active_fvgs["Direction"] == "Bearish")
            & (current_price >= active_fvgs["Zone Low"])
            & (current_price <= active_fvgs["Zone High"])
        ]

        if not bullish_fvgs.empty:

            bullish_score += 15

            bullish_reasons.append(
                "Price is inside a bullish FVG."
            )

        if not bearish_fvgs.empty:

            bearish_score += 15

            bearish_reasons.append(
                "Price is inside a bearish FVG."
            )

    # LIQUIDITY SWEEPS

    if not sweeps.empty:

        recent_sweeps = filter_events_by_candles(
            sweeps, data, get_lookbacks("Daily")["sweep"]
        ) if data is not None else sweeps.tail(15)

        if (
            recent_sweeps["Direction"] == "Bullish"
        ).any():

            bullish_score += 20

            bullish_reasons.append(
                "Recent bullish liquidity sweep detected."
            )

        if (
            recent_sweeps["Direction"] == "Bearish"
        ).any():

            bearish_score += 20

            bearish_reasons.append(
                "Recent bearish liquidity sweep detected."
            )

    # MULTI-TIMEFRAME ALIGNMENT (context confirmation, not a prediction)
    if mtf_results:
        for timeframe, weight in (("Weekly", 7), ("Monthly", 8)):
            tf_result = mtf_results.get(timeframe, {})
            tf_trend = tf_result.get("Trend", "Neutral")
            if tf_result.get("Status") != "Available":
                continue
            if tf_trend == "Bullish":
                bullish_score += weight
                bullish_reasons.append(f"{timeframe} structure confirms bullish direction.")
            elif tf_trend == "Bearish":
                bearish_score += weight
                bearish_reasons.append(f"{timeframe} structure confirms bearish direction.")

    # PREMIUM / DISCOUNT

    if premium_discount:

        current_zone = premium_discount.get(
            "Current Zone"
        )

        if current_zone == "Discount":

            bullish_score += 10

            bullish_reasons.append(
                "Price is in the calculated Discount zone."
            )

        elif current_zone == "Premium":

            bearish_score += 10

            bearish_reasons.append(
                "Price is in the calculated Premium zone."
            )

    bullish_score = min(
        bullish_score,
        100
    )

    bearish_score = min(
        bearish_score,
        100
    )

    if bullish_score > bearish_score:

        bias = "Bullish"

    elif bearish_score > bullish_score:

        bias = "Bearish"

    else:

        bias = "Neutral / Conflicting"

    return {

        "Bullish Score": bullish_score,

        "Bearish Score": bearish_score,

        "Bias": bias,

        "Bullish Reasons": bullish_reasons,

        "Bearish Reasons": bearish_reasons

    }


# ------------------------------------------------------------
# 4. SMC EVENT HISTORY
# ------------------------------------------------------------

def build_smc_event_history(
    symbol,
    structure_result,
    advanced_result
):

    records = []

    if structure_result:

        for structure_name in [
            "external_events",
            "internal_events"
        ]:

            events = structure_result.get(
                structure_name,
                pd.DataFrame()
            )

            if events is not None and not events.empty:

                for _, event in events.iterrows():

                    records.append({

                        "Event ID": event.get(
                            "Event ID",
                            str(uuid.uuid4())[:8]
                        ),

                        "Symbol": symbol,

                        "Timeframe": "Daily",

                        "Event Type": event.get(
                            "Event Type",
                            "Structure Event"
                        ),

                        "Direction": event.get(
                            "Direction",
                            "Unknown"
                        ),

                        "Date": event.get(
                            "Date",
                            None
                        ),

                        "Price": event.get(
                            "Break Price",
                            None
                        ),

                        "Zone High": None,

                        "Zone Low": None,

                        "Confirmation": event.get(
                            "Confirmation Status",
                            "Confirmed"
                        ),

                        "Status": "Historical",

                        "Structure": event.get(
                            "Structure",
                            "Unknown"
                        )

                    })

    if advanced_result:

        # ORDER BLOCK EVENTS

        obs = advanced_result.get(
            "order_blocks",
            pd.DataFrame()
        )

        if obs is not None and not obs.empty:

            for _, ob in obs.iterrows():

                records.append({

                    "Event ID": ob.get(
                        "OB ID",
                        str(uuid.uuid4())[:8]
                    ),

                    "Symbol": symbol,

                    "Timeframe": "Daily",

                    "Event Type": "Order Block",

                    "Direction": ob["Direction"],

                    "Date": ob["Date"],

                    "Price": ob["Midpoint"],

                    "Zone High": ob["Zone High"],

                    "Zone Low": ob["Zone Low"],

                    "Confirmation": "Confirmed",

                    "Status": ob["Status"],

                    "Structure": ob["Structure"]

                })

        # FVG EVENTS

        fvgs = advanced_result.get(
            "fvgs",
            pd.DataFrame()
        )

        if fvgs is not None and not fvgs.empty:

            for _, fvg in fvgs.iterrows():

                records.append({

                    "Event ID": fvg.get(
                        "FVG ID",
                        str(uuid.uuid4())[:8]
                    ),

                    "Symbol": symbol,

                    "Timeframe": "Daily",

                    "Event Type": "FVG",

                    "Direction": fvg["Direction"],

                    "Date": fvg["Date"],

                    "Price": (
                        fvg["Zone High"] + fvg["Zone Low"]
                    ) / 2,

                    "Zone High": fvg["Zone High"],

                    "Zone Low": fvg["Zone Low"],

                    "Confirmation": "Confirmed",

                    "Status": fvg["Status"],

                    "Structure": "Price Imbalance"

                })

        # LIQUIDITY SWEEPS

        sweeps = advanced_result.get(
            "sweeps",
            pd.DataFrame()
        )

        if sweeps is not None and not sweeps.empty:

            for _, sweep in sweeps.iterrows():

                records.append({

                    "Event ID": str(uuid.uuid4())[:8],

                    "Symbol": symbol,

                    "Timeframe": "Daily",

                    "Event Type": "Liquidity Sweep",

                    "Direction": sweep["Direction"],

                    "Date": sweep["Date"],

                    "Price": sweep["Sweep Price"],

                    "Zone High": None,

                    "Zone Low": None,

                    "Confirmation": "Confirmed",

                    "Status": "Historical",

                    "Structure": sweep["Liquidity Type"]

                })

    if not records:
        return pd.DataFrame()

    result = pd.DataFrame(records)

    result = result.sort_values(
        "Date",
        ascending=False
    )

    return result.reset_index(drop=True)


# ------------------------------------------------------------
# 5. ADVANCED SMC CHART
# ------------------------------------------------------------

def create_smc_chart(
    df,
    symbol,
    structure_result,
    advanced_result,
    show_swings=True,
    show_structure=True,
    show_bos=True,
    show_choch_mss=True,
    show_order_blocks=True,
    show_fvg=True,
    show_liquidity=True,
    show_volume=True,
    htf_zones=None,
    show_weekly_zones=False,
    show_monthly_zones=False,
    mtf_results=None,
    show_weekly_structure=False,
    show_monthly_structure=False,
    chart_timeframe="Daily",
    chart_bars=None
):
    """Render a readable chart; calculations still use the full history."""
    if df is None or df.empty:
        return None

    full_data = df.copy().sort_values("Date").reset_index(drop=True)
    data = full_data.tail(int(chart_bars)).copy() if chart_bars else full_data.copy()
    start_date = data["Date"].iloc[0]
    end_date = data["Date"].iloc[-1]

    rows = 2 if show_volume else 1
    fig = make_subplots(
        rows=rows,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.035,
        row_heights=[0.78, 0.22] if show_volume else [1.0]
    )

    fig.add_trace(
        go.Candlestick(
            x=data["Date"], open=data["Open"], high=data["High"],
            low=data["Low"], close=data["Close"], name="Price",
            increasing_line_color="#008F68",
            decreasing_line_color="#C62828",
            increasing_fillcolor="#00A878",
            decreasing_fillcolor="#D32F2F",
            whiskerwidth=0
        ),
        row=1, col=1
    )

    if show_volume:
        volume_colors = [
            "#00B386" if c >= o else "#EF5350"
            for o, c in zip(data["Open"], data["Close"])
        ]
        fig.add_trace(
            go.Bar(
                x=data["Date"], y=data["Volume"], name="Volume",
                marker_color=volume_colors, opacity=0.55,
                showlegend=True
            ),
            row=2, col=1
        )

    if show_swings and structure_result:
        swings = structure_result.get("external_swings", pd.DataFrame())
        if not swings.empty:
            visible = swings[swings["Date"].between(start_date, end_date)]
            highs = visible[visible["Type"] == "Swing High"]
            lows = visible[visible["Type"] == "Swing Low"]
            if not highs.empty:
                fig.add_trace(go.Scatter(
                    x=highs["Date"], y=highs["Price"], mode="markers",
                    name="Swing High", showlegend=True,
                    marker=dict(symbol="triangle-down", size=7, color="#FF7043"),
                    hovertemplate="Swing High<br>%{x|%d %b %Y}<br>Price: %{y:.2f}<extra></extra>"
                ), row=1, col=1)
            if not lows.empty:
                fig.add_trace(go.Scatter(
                    x=lows["Date"], y=lows["Price"], mode="markers",
                    name="Swing Low", showlegend=True,
                    marker=dict(symbol="triangle-up", size=7, color="#29B6F6"),
                    hovertemplate="Swing Low<br>%{x|%d %b %Y}<br>Price: %{y:.2f}<extra></extra>"
                ), row=1, col=1)

    if show_structure and structure_result:
        events = structure_result.get("external_events", pd.DataFrame())
        if not events.empty:
            # Draw from the event's stored swing date to its actual break date.
            # Normalize all dates consistently; do not require exact date-map matches.
            def _chart_naive_date(value):
                parsed = pd.to_datetime(value, errors="coerce")
                if pd.isna(parsed):
                    return pd.NaT
                if getattr(parsed, "tzinfo", None) is not None:
                    parsed = parsed.tz_localize(None)
                return pd.Timestamp(parsed)

            chart_start = _chart_naive_date(start_date)
            chart_end = _chart_naive_date(end_date)

            for _, event in events.iterrows():
                event_type = str(event.get("Event Type", "")).upper()
                is_choch = ("CHOCH" in event_type) or ("MSS" in event_type)
                is_bos = ("BOS" in event_type) and not is_choch
                if not (is_bos or is_choch):
                    continue
                if (is_bos and not show_bos) or (is_choch and not show_choch_mss):
                    continue

                level = pd.to_numeric(
                    pd.Series([event.get("Break Level", event.get("Break Price"))]),
                    errors="coerce"
                ).iloc[0]
                swing_date = _chart_naive_date(event.get("Break Start Date"))
                break_date = _chart_naive_date(event.get("Date"))
                if pd.isna(level) or pd.isna(swing_date) or pd.isna(break_date):
                    continue
                if break_date <= swing_date:
                    continue
                if break_date < chart_start or swing_date > chart_end:
                    continue

                visible_start = max(swing_date, chart_start)
                visible_end = min(break_date, chart_end)
                if visible_end <= visible_start:
                    continue

                event_label = "CHoCH" if is_choch else "BOS"
                line_color = "#F59E0B" if is_choch else "#38BDF8"
                line_dash = "dash" if is_choch else "solid"

                # Use a scatter trace on the chart's date axis; this is robust
                # across Plotly subplot axis references.
                fig.add_trace(
                    go.Scatter(
                        x=[visible_start, visible_end],
                        y=[float(level), float(level)],
                        mode="lines",
                        line=dict(color=line_color, width=3, dash=line_dash),
                        name=event_label,
                        showlegend=False,
                        connectgaps=False,
                        hovertemplate=(
                            event_label + "<br>Level: %{y:.2f}<extra></extra>"
                        )
                    ),
                    row=1,
                    col=1
                )
                fig.add_annotation(
                    x=visible_end,
                    y=float(level),
                    text=event_label,
                    showarrow=False,
                    xanchor="left",
                    yanchor="bottom",
                    font=dict(color=line_color, size=10),
                    row=1,
                    col=1
                )

            st.caption(
                f"Structure events found: {len(events)} | "
                f"BOS: {(events['Event Type'].astype(str).str.upper().str.contains('BOS')).sum()} | "
                f"CHoCH: {(events['Event Type'].astype(str).str.upper().str.contains('CHOCH|MSS', regex=True)).sum()}"
            )

    # Optional higher-timeframe structure overlays (their own confirmed TF events).
    for timeframe, enabled in (("Weekly", show_weekly_structure), ("Monthly", show_monthly_structure)):
        if not enabled or not mtf_results:
            continue
        tf_events = mtf_results.get(timeframe, {}).get("Events", pd.DataFrame())
        if tf_events is None or tf_events.empty:
            continue
        for _, event in tf_events.iterrows():
            event_type = str(event.get("Event Type", "")).upper()
            is_choch = ("CHOCH" in event_type) or ("MSS" in event_type)
            is_bos = ("BOS" in event_type) and not is_choch
            if not (is_bos or is_choch):
                continue
            if (is_bos and not show_bos) or (is_choch and not show_choch_mss):
                continue
            level = pd.to_numeric(pd.Series([event.get("Break Level", event.get("Break Price"))]), errors="coerce").iloc[0]
            event_date = pd.to_datetime(event.get("Date"), errors="coerce")
            if pd.isna(level) or pd.isna(event_date):
                continue
            if getattr(event_date, "tzinfo", None) is not None:
                event_date = event_date.tz_localize(None)
            if event_date < pd.to_datetime(start_date) or event_date > pd.to_datetime(end_date):
                continue
            color = "#60A5FA" if timeframe == "Weekly" else "#C084FC"
            label = f"{timeframe} {'CHoCH' if is_choch else 'BOS'}"
            fig.add_trace(go.Scatter(
                x=[event_date], y=[float(level)], mode="markers+text",
                text=[label], textposition="top center",
                marker=dict(symbol="diamond", size=9, color=color),
                name=label, showlegend=False,
                hovertemplate=label + "<br>Level: %{y:.2f}<extra></extra>"
            ), row=1, col=1)

    if show_order_blocks and advanced_result:
        obs = advanced_result.get("order_blocks", pd.DataFrame())
        if not obs.empty:
            visible_obs = obs[
                obs["Date"].between(start_date, end_date)
                & (obs["Status"] != "Invalidated")
            ].tail(12)
            for _, ob in visible_obs.iterrows():
                bullish = ob["Direction"] == "Bullish"
                zone_color = "#22C55E" if bullish else "#EF4444"
                zone_fill = "rgba(34,197,94,0.16)" if bullish else "rgba(239,68,68,0.16)"
                zone_end = ob.get("End Date")
                if pd.isna(zone_end):
                    zone_end = end_date
                zone_end = min(pd.to_datetime(zone_end), pd.to_datetime(end_date))
                fig.add_shape(
                    type="rect", x0=ob["Date"], x1=zone_end,
                    y0=ob["Zone Low"], y1=ob["Zone High"],
                    fillcolor=zone_fill,
                    line=dict(color=zone_color, width=1.5),
                    layer="below", row=1, col=1
                )
                fig.add_annotation(
                    x=ob["Date"], y=(float(ob["Zone High"]) + float(ob["Zone Low"])) / 2,
                    text="DEMAND" if bullish else "SUPPLY",
                    showarrow=False, xanchor="left", yanchor="middle",
                    font=dict(color=zone_color, size=9),
                    bgcolor="rgba(15,23,42,0.82)",
                    bordercolor=zone_color, borderwidth=1, borderpad=2,
                    row=1, col=1
                )

    # Independent Weekly / Monthly zones are overlaid on the Daily chart.
    if htf_zones is not None and not htf_zones.empty:
        visible_htf = htf_zones[htf_zones["Status"].isin(["Fresh", "Mitigated"])]
        visible_htf = visible_htf[
            ((visible_htf["Timeframe"] == "Weekly") & bool(show_weekly_zones))
            | ((visible_htf["Timeframe"] == "Monthly") & bool(show_monthly_zones))
        ]
        for _, zone in visible_htf.iterrows():
            bullish = zone["Direction"] == "Bullish"
            timeframe = str(zone.get("Timeframe", "HTF"))
            zone_color = (
                "#60A5FA" if timeframe == "Weekly" and bullish else
                "#F472B6" if timeframe == "Weekly" else
                "#A78BFA" if bullish else "#FB923C"
            )
            zone_fill = (
                "rgba(96,165,250,0.10)" if timeframe == "Weekly" and bullish else
                "rgba(244,114,182,0.10)" if timeframe == "Weekly" else
                "rgba(167,139,250,0.10)" if bullish else "rgba(251,146,60,0.10)"
            )
            zone_start = pd.to_datetime(zone["Date"])
            zone_end = end_date
            fig.add_shape(
                type="rect", x0=max(zone_start, pd.to_datetime(start_date)), x1=zone_end,
                y0=float(zone["Zone Low"]), y1=float(zone["Zone High"]),
                fillcolor=zone_fill,
                line=dict(color=zone_color, width=1.8, dash="dash"),
                layer="below", row=1, col=1
            )
            fig.add_annotation(
                x=max(zone_start, pd.to_datetime(start_date)),
                y=(float(zone["Zone High"]) + float(zone["Zone Low"])) / 2,
                text=f"{timeframe} {'DEMAND' if bullish else 'SUPPLY'}",
                showarrow=False, xanchor="left", yanchor="middle",
                font=dict(color=zone_color, size=9),
                bgcolor="rgba(15,23,42,0.88)",
                bordercolor=zone_color, borderwidth=1, borderpad=2,
                row=1, col=1
            )

    if show_fvg and advanced_result:
        fvgs = advanced_result.get("fvgs", pd.DataFrame())
        if not fvgs.empty:
            visible_fvgs = fvgs[
                fvgs["Date"].between(start_date, end_date)
                & (fvgs["Status"] != "Invalidated")
            ].tail(12)
            for _, fvg in visible_fvgs.iterrows():
                bullish = fvg["Direction"] == "Bullish"
                zone_end = fvg.get("End Date")
                if pd.isna(zone_end):
                    zone_end = end_date
                zone_end = min(pd.to_datetime(zone_end), pd.to_datetime(end_date))
                fig.add_shape(
                    type="rect", x0=fvg["Date"], x1=zone_end,
                    y0=fvg["Zone Low"], y1=fvg["Zone High"],
                    fillcolor="rgba(41,182,246,0.13)" if bullish else "rgba(255,167,38,0.13)",
                    line=dict(color="rgba(41,182,246,0.65)" if bullish else "rgba(255,167,38,0.65)", width=1),
                    layer="below", row=1, col=1
                )

    # One combined trace prevents hundreds of repeated legend entries and text labels.
    if show_liquidity and advanced_result:
        sweeps = advanced_result.get("sweeps", pd.DataFrame())
        if not sweeps.empty:
            visible_sweeps = sweeps[sweeps["Date"].between(start_date, end_date)]
            if not visible_sweeps.empty:
                sweep_colors = [
                    "#00B386" if direction == "Bullish" else "#EF5350"
                    for direction in visible_sweeps["Direction"]
                ]
                fig.add_trace(go.Scatter(
                    x=visible_sweeps["Date"],
                    y=visible_sweeps["Sweep Price"],
                    mode="markers",
                    name="Liquidity Sweep",
                    showlegend=True,
                    marker=dict(symbol="diamond", size=8, color=sweep_colors,
                                line=dict(width=0.6, color="#FFFFFF")),
                    customdata=visible_sweeps["Direction"],
                    hovertemplate="Liquidity Sweep<br>%{x|%d %b %Y}<br>Price: %{y:.2f}<br>Direction: %{customdata}<extra></extra>"
                ), row=1, col=1)

    fig.update_layout(
        title=f"{symbol} — {chart_timeframe} Smart Money Concepts",
        template="plotly_dark",
        height=600,
        dragmode="zoom",
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
        showlegend=True,
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02,
            xanchor="left", x=0, groupclick="togglegroup"
        ),
        margin=dict(l=55, r=30, t=95, b=45),
        uirevision=f"{symbol}-smc-chart"
    )
    # Fit the initial visible price action tightly; avoid large empty space.
    price_values = pd.concat(
        [data["High"], data["Low"]], ignore_index=True
    ).dropna()
    if not price_values.empty:
        price_min = float(price_values.min())
        price_max = float(price_values.max())
        price_span = max(price_max - price_min, abs(price_max) * 0.005, 0.01)
        price_padding = price_span * 0.045
        price_range = [price_min - price_padding, price_max + price_padding]
    else:
        price_range = None

    fig.update_yaxes(
        title_text="Price",
        row=1, col=1,
        automargin=True,
        autorange=True,
        rangemode="normal",
        fixedrange=False,
        zeroline=False
    )
    if price_range is not None:
        fig.update_yaxes(range=price_range, row=1, col=1)
    if show_volume:
        fig.update_yaxes(title_text="Volume", row=2, col=1, automargin=True, rangemode="tozero")
    # Compress every date without an actual candle so available candles sit
    # next to each other on the time axis. OHLC values are never fabricated.
    _chart_dates = pd.to_datetime(data["Date"], errors="coerce", utc=True).dt.strftime("%Y-%m-%d")
    _present_dates = set(_chart_dates.dropna().tolist())
    _start_day = pd.to_datetime(start_date, errors="coerce", utc=True).normalize()
    _end_day = pd.to_datetime(end_date, errors="coerce", utc=True).normalize()
    _all_days = pd.date_range(_start_day, _end_day, freq="D", tz="UTC")
    _missing_days = [
        day.strftime("%Y-%m-%d")
        for day in _all_days
        if day.strftime("%Y-%m-%d") not in _present_dates
    ]
    _compact_breaks = [dict(values=_missing_days, dvalue=86400000)] if _missing_days else []

    fig.update_xaxes(showgrid=True, gridcolor="rgba(150,150,150,0.12)",
                     rangebreaks=_compact_breaks, row=1, col=1)
    fig.update_yaxes(showgrid=True, gridcolor="rgba(150,150,150,0.12)")
    if show_volume:
        fig.update_xaxes(showgrid=True, gridcolor="rgba(150,150,150,0.12)",
                         rangebreaks=_compact_breaks, row=2, col=1)
    fig.update_xaxes(range=[start_date, end_date], row=1, col=1)
    return fig


# ------------------------------------------------------------
# 6. FINAL SMC DASHBOARD
# ------------------------------------------------------------

def run_final_smc_dashboard(df, symbol):

    if df is None or df.empty:

        st.warning(
            "SMC Dashboard চালানোর জন্য Historical Data Load করুন।"
        )

        return

    st.divider()

    st.header(
        "🧠 Complete Smart Money Concepts Dashboard"
    )

    # DISPLAY SETTINGS

    st.subheader(
        "⚙️ SMC Analysis Settings"
    )

    settings_col1, settings_col2, settings_col3 = st.columns(3)

    with settings_col1:

        ob_lookback = st.number_input(
            "Order Block Lookback",
            min_value=3,
            max_value=30,
            value=10
        )

        ob_zone_method = st.selectbox(
            "Order Block Zone",
            ["Full Candle", "Body Only"]
        )

    with settings_col2:

        fvg_minimum_percent = st.number_input(
            "Minimum FVG Size (%)",
            min_value=0.0,
            max_value=5.0,
            value=0.0,
            step=0.05
        )

        equal_tolerance = st.number_input(
            "Equal High/Low Tolerance (%)",
            min_value=0.01,
            max_value=2.0,
            value=0.15,
            step=0.01
        )

    with settings_col3:

        displacement_multiplier = st.number_input(
            "Displacement Multiplier",
            min_value=1.0,
            max_value=5.0,
            value=1.5,
            step=0.1
        )

        show_volume = st.checkbox(
            "Show Volume",
            value=True
        )

    # RUN STRUCTURE ENGINE

    smc_total_started = time.perf_counter()

    with st.spinner(
        "Calculating Smart Money Structure..."
    ):

        structure_result = run_market_structure_engine(

            df,

            external_left=5,

            external_right=5,

            internal_left=2,

            internal_right=2,

            break_method="Close",

            displacement_multiplier=displacement_multiplier

        )

        advanced_result = run_advanced_smc_engine(

            df,

            structure_result,

            ob_lookback=ob_lookback,

            ob_zone_method=ob_zone_method,

            fvg_minimum_percent=fvg_minimum_percent,

            equal_tolerance=equal_tolerance,

            displacement_multiplier=displacement_multiplier

        )

    smc_engine_seconds = time.perf_counter() - smc_total_started

    if not structure_result or not advanced_result:

        st.error(
            "SMC Engine could not generate analysis."
        )

        return

    current_price = float(
        df.iloc[-1]["Close"]
    )

    # Calculate MTF once and feed the same result into confluence + display.
    smc_mtf_started = time.perf_counter()
    mtf_results = run_multi_timeframe_analysis(df)
    htf_zone_results = run_higher_timeframe_zone_analysis(
        df,
        ob_lookback=ob_lookback,
        ob_zone_method=ob_zone_method
    )
    htf_zones = combine_higher_timeframe_zones(htf_zone_results)
    smc_mtf_seconds = time.perf_counter() - smc_mtf_started

    # CONFLUENCE

    smc_confluence_started = time.perf_counter()

    confluence = calculate_smc_confluence(
        structure_result,
        advanced_result,
        current_price,
        mtf_results=mtf_results,
        data=df
    )

    smc_confluence_seconds = time.perf_counter() - smc_confluence_started

    st.divider()

    st.subheader(
        "🎯 SMC Confluence Analysis"
    )

    score_col1, score_col2, score_col3 = st.columns(3)

    score_col1.metric(
        "Bullish Score",
        f'{confluence["Bullish Score"]}/100'
    )

    score_col2.metric(
        "Bearish Score",
        f'{confluence["Bearish Score"]}/100'
    )

    score_col3.metric(
        "Overall Bias",
        confluence["Bias"]
    )

    st.caption(
        "Confluence Score একটি rule-based analytical score; "
        "এটি win probability বা profit guarantee নয়।"
    )

    reason_col1, reason_col2 = st.columns(2)

    with reason_col1:

        st.markdown(
            "**Bullish Factors**"
        )

        if confluence["Bullish Reasons"]:

            for reason in confluence["Bullish Reasons"]:
                st.write("🟢", reason)

        else:

            st.caption(
                "No bullish confluence condition detected."
            )

    with reason_col2:

        st.markdown(
            "**Bearish Factors**"
        )

        if confluence["Bearish Reasons"]:

            for reason in confluence["Bearish Reasons"]:
                st.write("🔴", reason)

        else:

            st.caption(
                "No bearish confluence condition detected."
            )

    # PREMIUM / DISCOUNT

    st.divider()

    st.subheader(
        "📐 Premium / Discount Analysis"
    )

    pd_result = advanced_result.get(
        "premium_discount",
        {}
    )

    if pd_result:

        pd_col1, pd_col2, pd_col3, pd_col4 = st.columns(4)

        pd_col1.metric(
            "Range High",
            format_number(pd_result["Range High"])
        )

        pd_col2.metric(
            "Equilibrium",
            format_number(pd_result["Equilibrium"])
        )

        pd_col3.metric(
            "Range Low",
            format_number(pd_result["Range Low"])
        )

        pd_col4.metric(
            "Current Zone",
            pd_result["Current Zone"]
        )

    else:

        st.info(
            "Premium/Discount calculation-এর জন্য "
            "যথেষ্ট confirmed swing পাওয়া যায়নি।"
        )

    # MULTI-TIMEFRAME

    st.divider()

    st.subheader(
        "🕒 Multi-Timeframe Market Structure"
    )

    mtf_columns = st.columns(3)

    for column, timeframe in zip(
        mtf_columns,
        ["Daily", "Weekly", "Monthly"]
    ):

        result = mtf_results.get(
            timeframe,
            {}
        )

        with column:

            st.markdown(
                f"**{timeframe} Structure**"
            )

            st.metric(
                "Trend",
                result.get(
                    "Trend",
                    "Unavailable"
                )
            )

            st.caption(
                f'Candles: {result.get("Candles", 0)}'
            )

            st.caption(
                result.get(
                    "Status",
                    "Unavailable"
                )
            )

    # INDEPENDENT HIGHER-TIMEFRAME ZONES
    st.divider()
    st.subheader("🗓️ Independent Weekly / Monthly Demand & Supply Zones")
    htf_col1, htf_col2 = st.columns(2)
    for col, timeframe in zip((htf_col1, htf_col2), ("Weekly", "Monthly")):
        with col:
            st.markdown(f"**{timeframe} Zones**")
            tf_zones = htf_zone_results.get(timeframe, pd.DataFrame())
            if tf_zones is None or tf_zones.empty:
                st.info(f"No confirmed active {timeframe} Demand/Supply zone.")
            else:
                show_cols = ["Zone Label", "Date", "Zone Low", "Zone High", "Status", "Related Event"]
                show_cols = [c for c in show_cols if c in tf_zones.columns]
                st.dataframe(
                    tf_zones[show_cols].sort_values("Date", ascending=False),
                    use_container_width=True,
                    hide_index=True
                )
    st.caption(
        "Weekly/Monthly zones are independently detected from their own timeframe structure. "
        "The current incomplete calendar period is excluded. Dashed chart zones: "
        "Weekly = blue/pink; Monthly = purple/orange. These are rule-based Order Block zones."
    )

    # MAIN CHART

    st.divider()

    st.subheader(
        "📈 Advanced SMC Chart"
    )

    # A horizontal radio selector behaves like tabs and directly controls the chart.
    selected_chart_timeframe = st.radio(
        "Chart timeframe",
        ["Daily", "Weekly", "Monthly", "Quarterly"],
        horizontal=True,
        index=0,
        key="selected_smc_chart_timeframe"
    )

    indicator_defaults = {
        "BOS": False,
        "CHoCH": False,
        "Demand / Supply Zones": False,
        "Swing High / Low": False,
        "Fair Value Gaps (FVG)": False,
        "Liquidity Sweeps": False,
        "Volume": True
    }
    daily_defaults = {
        "BOS": True,
        "CHoCH": True,
        "Demand / Supply Zones": True,
        "Swing High / Low": False,
        "Fair Value Gaps (FVG)": False,
        "Liquidity Sweeps": False,
        "Volume": True
    }
    defaults = daily_defaults if selected_chart_timeframe == "Daily" else indicator_defaults
    st.markdown(f"**{selected_chart_timeframe} Indicators — ON / OFF**")
    left, right = st.columns(2)
    selected_indicators = {}
    for index, (label, default_value) in enumerate(defaults.items()):
        column = left if index < 4 else right
        key_name = label.lower().replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
        with column:
            selected_indicators[label] = st.checkbox(
                label,
                value=default_value,
                key=f"chart_{selected_chart_timeframe.lower()}_{key_name}"
            )

    chart_data_map = {
        "Daily": df.copy(),
        "Weekly": resample_ohlcv(df, "Weekly"),
        "Monthly": resample_ohlcv(df, "Monthly"),
        "Quarterly": resample_ohlcv(df, "Quarterly")
    }
    chart_df = chart_data_map[selected_chart_timeframe]
    chart_bars = st.slider(
        "Visible chart candles (display only)",
        min_value=150, max_value=1500, value=600, step=50,
        help="SMC calculations still use the full available history; this only limits chart rendering."
    )

    if chart_df is None or chart_df.empty or len(chart_df) < 15:
        st.warning(
            f"{selected_chart_timeframe} timeframe-এ SMC analysis-এর জন্য "
            "পর্যাপ্ত candle নেই। অন্য timeframe নির্বাচন করুন।"
        )
        return

    # Reuse the existing Daily engine results; independently calculate other
    # timeframe structures and indicators from their own aggregated candles.
    if selected_chart_timeframe == "Daily":
        chart_structure_result = structure_result
        chart_advanced_result = advanced_result
    else:
        with st.spinner(f"Calculating {selected_chart_timeframe} SMC indicators..."):
            chart_structure_result = run_market_structure_engine(
                chart_df,
                external_left=5,
                external_right=5,
                internal_left=2,
                internal_right=2,
                break_method="Close",
                displacement_multiplier=displacement_multiplier
            )
            chart_advanced_result = run_advanced_smc_engine(
                chart_df,
                chart_structure_result,
                ob_lookback=ob_lookback,
                ob_zone_method=ob_zone_method,
                fvg_minimum_percent=fvg_minimum_percent,
                equal_tolerance=equal_tolerance,
                displacement_multiplier=displacement_multiplier
            )

    smc_chart_started = time.perf_counter()

    fig = create_smc_chart(
        chart_df,
        symbol,
        chart_structure_result,
        chart_advanced_result,
        show_swings=selected_indicators["Swing High / Low"],
        show_structure=(
            selected_indicators["BOS"] or selected_indicators["CHoCH"]
        ),
        show_bos=selected_indicators["BOS"],
        show_choch_mss=selected_indicators["CHoCH"],
        show_order_blocks=selected_indicators["Demand / Supply Zones"],
        show_fvg=selected_indicators["Fair Value Gaps (FVG)"],
        show_liquidity=selected_indicators["Liquidity Sweeps"],
        show_volume=selected_indicators["Volume"],
        htf_zones=None,
        show_weekly_zones=False,
        show_monthly_zones=False,
        mtf_results=None,
        show_weekly_structure=False,
        show_monthly_structure=False,
        chart_timeframe=selected_chart_timeframe,
        chart_bars=chart_bars
    )

    smc_chart_seconds = time.perf_counter() - smc_chart_started

    st.caption(
        f"Performance: SMC Engines {smc_engine_seconds:.2f}s | "
        f"Confluence {smc_confluence_seconds:.2f}s | "
        f"Multi-timeframe {smc_mtf_seconds:.2f}s | "
        f"Chart build {smc_chart_seconds:.2f}s"
    )

    if fig is not None:

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "scrollZoom": True,
                "displayModeBar": True,
                "displaylogo": False,
                "responsive": True,
                "doubleClick": "reset",
                "modeBarButtonsToAdd": ["zoomIn2d", "zoomOut2d", "autoScale2d"]
            }
        )

    # ORDER BLOCK TABLE

    st.divider()

    st.subheader(
        "🟩🟥 Order Block Analysis"
    )

    obs = advanced_result.get(
        "order_blocks",
        pd.DataFrame()
    )

    if not obs.empty:

        obs = score_zone_technical_points(df, obs, mtf_results=mtf_results)
        advanced_result["order_blocks"] = obs

        active_obs = obs[obs["Status"].isin(["Fresh", "Mitigated"])].copy()
        demand_obs = active_obs[active_obs["Direction"] == "Bullish"].sort_values("Zone Score", ascending=False)
        supply_obs = active_obs[active_obs["Direction"] == "Bearish"].sort_values("Zone Score", ascending=False)

        # Select zones by their position relative to the latest closing price.
        current_price = float(df.iloc[-1]["Close"])
        below_price = active_obs[active_obs["Zone High"] < current_price].copy()
        above_price = active_obs[active_obs["Zone Low"] > current_price].copy()
        inside_price = active_obs[
            (active_obs["Zone Low"] <= current_price) &
            (active_obs["Zone High"] >= current_price)
        ].copy()

        nearest_demand = (
            below_price.sort_values("Zone High", ascending=False).iloc[0]
            if not below_price.empty else None
        )
        nearest_supply = (
            above_price.sort_values("Zone Low", ascending=True).iloc[0]
            if not above_price.empty else None
        )

        st.markdown("### 📍 Zones nearest to current price")
        st.caption(f"Latest candle close: {format_number(current_price)} | Nearest zones are selected by distance, not by quality score.")
        near_col1, near_col2 = st.columns(2)

        with near_col1:
            st.markdown("**🟢 Nearest Demand (below price)**")
            if nearest_demand is not None:
                distance = (current_price - float(nearest_demand["Zone High"])) / current_price * 100
                st.metric("Distance from price", f"{distance:.2f}%")
                st.write(f'Zone: {format_number(nearest_demand["Zone Low"])} – {format_number(nearest_demand["Zone High"])}')
                st.caption(f'{nearest_demand["Status"]} | Quality {int(nearest_demand["Zone Score"])}/100 | {nearest_demand["Related Event"]}')
            else:
                st.info("No active Demand Zone completely below current price.")

        with near_col2:
            st.markdown("**🔴 Nearest Supply (above price)**")
            if nearest_supply is not None:
                distance = (float(nearest_supply["Zone Low"]) - current_price) / current_price * 100
                st.metric("Distance from price", f"{distance:.2f}%")
                st.write(f'Zone: {format_number(nearest_supply["Zone Low"])} – {format_number(nearest_supply["Zone High"])}')
                st.caption(f'{nearest_supply["Status"]} | Quality {int(nearest_supply["Zone Score"])}/100 | {nearest_supply["Related Event"]}')
            else:
                st.info("No active Supply Zone completely above current price.")

        if not inside_price.empty:
            st.markdown("**⚠️ Current price is inside an active Order Block**")
            for _, zone in inside_price.sort_values("Zone Score", ascending=False).head(3).iterrows():
                zone_type = "Demand" if zone["Direction"] == "Bullish" else "Supply"
                st.write(f'{zone_type}: {format_number(zone["Zone Low"])} – {format_number(zone["Zone High"])} | Quality {int(zone["Zone Score"])}/100 | {zone["Status"]}')

        st.markdown("### 🏆 Highest-quality active zones")
        best_col1, best_col2 = st.columns(2)
        with best_col1:
            st.markdown("**🟢 Highest Quality Demand**")
            if not demand_obs.empty:
                best = demand_obs.iloc[0]
                score_col_a, score_col_b = st.columns(2)
                score_col_a.metric("SMC Quality", f'{int(best["Zone Score"])}/100', best["Score Grade"])
                score_col_b.metric("Technical Points", f'{best["Technical Points"]:.1f}/13', best["Technical Grade"])
                st.write(f'Zone: {format_number(best["Zone Low"])} – {format_number(best["Zone High"])}')
                st.caption(f'{best["Status"]} | {best["Related Event"]} | {best["Score Factors"]}')
            else:
                st.info("No active Demand Zone.")

        with best_col2:
            st.markdown("**🔴 Highest Quality Supply**")
            if not supply_obs.empty:
                best = supply_obs.iloc[0]
                st.metric("SMC Quality Score", f'{int(best["Zone Score"])}/100', best["Score Grade"])
                st.metric("Technical Point Score", f'{best["Technical Points"]:.1f}/13', best["Technical Grade"])
                st.write(f'Zone: {format_number(best["Zone Low"])} – {format_number(best["Zone High"])}')
                st.caption(f'{best["Status"]} | {best["Related Event"]} | {best["Score Factors"]}')
            else:
                st.info("No active Supply Zone.")

        st.caption("SMC Quality Score (0–100) এবং Technical Point Score (0–13) আলাদা হিসাব। Sector data এখনো সংযুক্ত নয়, তাই Sector Pts আপাতত 0। কোনো score-ই success probability বা guaranteed return নয়.")
        display_cols = [
            "Direction", "Date", "Zone Low", "Zone High", "Status",
            "Zone Score", "Score Grade", "Technical Points", "Technical Grade",
            "Strength Pts", "Base Candle Pts", "Freshness Pts", "MTF Pts",
            "EMA20 Pts", "RSI Pts", "Sector Pts", "Origin Pts",
            "Retest Count", "Score Factors"
        ]
        display_cols = [col for col in display_cols if col in obs.columns]
        st.dataframe(
            obs[display_cols].sort_values(
                ["Zone Score", "Technical Points", "Date"],
                ascending=[False, False, False]
            ),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No qualifying Order Block detected."
        )

    # SMART MONEY TRADE CONFIRMATION ENGINE

    st.divider()
    st.subheader("🎯 Smart Money Trade Confirmation Engine")
    st.caption(
        "Zone touch alone is not an entry. The engine checks rejection, recent BOS/CHoCH/MSS, "
        "liquidity sweep, displacement, multi-timeframe structure, and minimum 1:2 risk/reward."
    )

    trade_setup = evaluate_trade_setup(
        symbol=st.session_state.get("selected_symbol", "Selected Share"),
        data=df,
        order_blocks=advanced_result.get("order_blocks", pd.DataFrame()),
        structure_events=structure_result.get("external_events", pd.DataFrame()),
        liquidity_sweeps=advanced_result.get("sweeps", pd.DataFrame()),
        displacement=advanced_result.get("displacement", pd.DataFrame()),
        mtf_results=mtf_results,
        confluence=confluence,
        data_as_of=current_bd_time(),
        max_data_age_days=5
    )

    signal_label = {
        "BUY_SETUP": "BUY SETUP — Confirmation passed",
        "SELL_SETUP": "SELL SETUP — Confirmation passed",
        "WAIT_CONFIRMATION": "WAIT — No confirmed entry",
        "WAIT_DATA": "WAIT — Data is stale",
        "INSUFFICIENT_DATA": "WAIT — Insufficient data"
    }.get(trade_setup.get("signal"), "WAIT — No setup")

    if trade_setup.get("signal") == "BUY_SETUP":
        st.success(signal_label)
    elif trade_setup.get("signal") == "SELL_SETUP":
        st.error(signal_label)
    else:
        st.warning(signal_label)

    setup_col1, setup_col2, setup_col3, setup_col4 = st.columns(4)
    setup_col1.metric("Bullish Score", f'{trade_setup.get("buy_score", 0)}/100')
    setup_col2.metric("Bearish Score", f'{trade_setup.get("sell_score", 0)}/100')
    setup_col3.metric("Selected Direction", trade_setup.get("direction", "None"))
    setup_col4.metric("Data Age", f'{trade_setup.get("data_age_days", "N/A")} days')

    rr_value = trade_setup.get("risk_reward", np.nan)
    if trade_setup.get("signal") in ("BUY_SETUP", "SELL_SETUP"):
        price_col1, price_col2, price_col3, price_col4 = st.columns(4)
        price_col1.metric("Entry Reference", format_number(trade_setup.get("entry", np.nan)))
        price_col2.metric("Stop Loss", format_number(trade_setup.get("stop_loss", np.nan)))
        price_col3.metric("Target 1", format_number(trade_setup.get("target_1", np.nan)))
        price_col4.metric("Risk / Reward", f"1:{rr_value:.2f}" if pd.notna(rr_value) and np.isfinite(rr_value) and rr_value > 0 else "N/A")
    else:
        st.info("Confirmation অসম্পূর্ণ: Entry, Stop Loss ও Target এখনো actionable signal হিসেবে প্রকাশ করা হচ্ছে না।")

    if pd.notna(trade_setup.get("zone_low", np.nan)) and pd.notna(trade_setup.get("zone_high", np.nan)):
        st.caption(
            f'Confirmation zone: {format_number(trade_setup["zone_low"])} – '
            f'{format_number(trade_setup["zone_high"])} | Status: {trade_setup.get("zone_status", "N/A")}'
        )

    with st.expander("Trade confirmation checklist", expanded=True):
        for check in trade_setup.get("checks", []):
            st.write("•", check)
        for warning in trade_setup.get("warnings", []):
            st.warning(warning)

    st.info(
        "Entry Reference হলো সর্বশেষ candle close-ভিত্তিক analytical reference, live order নয়। "
        "Target-এ নিকটবর্তী opposing Order Block ব্যবহার করা হয়; সেটি না থাকলে 1:2 fallback target দেখানো হয়। "
        "Signal কোনো profit guarantee নয় এবং stale data বা অসম্পূর্ণ confirmation-এ trade block করা হয়।"
    )

    # DSE LONG-ONLY WALK-FORWARD BACKTEST
    st.divider()
    st.subheader("📊 DSE Strategy Backtest")
    st.caption(
        "Trend + momentum baseline: EMA20/50 alignment, 20-session closing breakout, "
        "relative volume, next-session entry, ATR stop/target. Long-only; no look-ahead."
    )
    with st.expander("Backtest settings", expanded=False):
        bt_col1, bt_col2, bt_col3 = st.columns(3)
        bt_volume_multiple = bt_col1.number_input("Relative volume multiple", min_value=1.0, max_value=3.0, value=1.25, step=0.05)
        bt_stop_atr = bt_col2.number_input("Stop ATR multiple", min_value=0.5, max_value=5.0, value=2.0, step=0.25)
        bt_target_r = bt_col3.number_input("Target R multiple", min_value=1.0, max_value=5.0, value=2.0, step=0.25)
        bt_fee = st.number_input("Brokerage + fees per side (%)", min_value=0.0, max_value=2.0, value=0.0, step=0.05,
                                 help="Enter your actual broker cost. Zero is only a pre-cost research view.")
    if st.button("Run Historical Backtest", key="run_dse_backtest"):
        with st.spinner("Running walk-forward backtest on loaded historical candles..."):
            bt_result = run_dse_backtest(
                df, volume_multiple=bt_volume_multiple,
                stop_atr=bt_stop_atr, target_r=bt_target_r,
                fee_pct_per_side=bt_fee
            )
            bt_summary = bt_result.get("summary", {})
            if bt_result.get("trades") is None or bt_result["trades"].empty:
                st.warning(bt_summary.get("warning", "No qualifying trades found."))
            else:
                st.success(f"Backtest completed: {bt_summary.get('trade_count', 0)} trades.")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Win Rate", f'{bt_summary.get("win_rate_pct", 0):.1f}%')
                m2.metric("Profit Factor", f'{bt_summary.get("profit_factor", 0):.2f}')
                m3.metric("Net Strategy Return", f'{bt_summary.get("net_equity_return_pct", 0):.2f}%')
                m4.metric("Max Drawdown", f'{bt_summary.get("max_drawdown_pct", 0):.2f}%')
                m5, m6, m7, m8 = st.columns(4)
                m5.metric("Buy & Hold", f'{bt_summary.get("buy_hold_return_pct", 0):.2f}%')
                m6.metric("Average R", f'{bt_summary.get("average_r", 0):.2f}')
                m7.metric("Average Holding", f'{bt_summary.get("average_holding_candles", 0):.1f} sessions')
                m8.metric("Sample Trades", str(bt_summary.get("trade_count", 0)))
                st.caption(f'Sample: {bt_summary.get("sample_start")} to {bt_summary.get("sample_end")}. {bt_summary.get("warning", "")}')
                st.dataframe(bt_result["trades"].sort_values("Entry Date", ascending=False), use_container_width=True, hide_index=True)
                if not bt_result["equity"].empty:
                    st.line_chart(bt_result["equity"].set_index("Date")["Equity"])
                st.download_button("Download Backtest Trades CSV", bt_result["trades"].to_csv(index=False).encode("utf-8"),
                                   file_name=f"{st.session_state.get('selected_symbol','DSE')}_backtest.csv", mime="text/csv")

    # BOS / CHoCH TRADITIONAL SMC vs DEMAND 7/7 HEAD-TO-HEAD LAB
    st.divider()
    st.header("🧪 BOS/CHoCH SMC Head-to-Head Lab")
    st.caption(
        "একই confirmed internal BOS/CHoCH + linked Order Block setup দুই Engine-এ পরীক্ষা হবে। "
        "Engine B-তে শুধু Demand Zone Entry-এর সময় 7/7 না হলে বাদ যাবে; Supply unfiltered। "
        "Displacement ও Liquidity Sweep কোনো বাধ্যতামূলক filter নয়।"
    )
    lab_col1, lab_col2, lab_col3, lab_col4 = st.columns(4)
    with lab_col1:
        lab_internal_length = st.number_input(
            "Internal Pivot Length", min_value=2, max_value=20, value=5, step=1,
            key="bos_lab_internal_length"
        )
    with lab_col2:
        lab_ob_lookback = st.number_input(
            "OB Search Lookback", min_value=3, max_value=60, value=30, step=1,
            key="bos_lab_ob_lookback"
        )
    with lab_col3:
        lab_target_r = st.number_input(
            "Target R Multiple", min_value=1.0, max_value=5.0, value=2.0, step=0.25,
            key="bos_lab_target_r"
        )
    with lab_col4:
        lab_max_holding = st.number_input(
            "Maximum Holding Sessions", min_value=1, max_value=120, value=30, step=1,
            key="bos_lab_max_holding"
        )
    lab_fee = st.number_input(
        "Brokerage + Fees per Side (%)", min_value=0.0, max_value=2.0,
        value=0.40, step=0.05, key="bos_lab_fee",
        help="Default 0.40% per side, matching the existing SMC adapter assumption."
    )
    if st.button("▶ Run BOS/CHoCH Head-to-Head Test", key="run_bos_choch_head_to_head", type="primary"):
        try:
            with st.spinner(f"{symbol}: BOS/CHoCH structure, OB, Demand/Supply zones ও দুই Engine পরীক্ষা হচ্ছে..."):
                lab_config = EngineConfig(
                    internal_length=int(lab_internal_length),
                    ob_lookback=int(lab_ob_lookback),
                    ob_mitigation="Wick",
                    show_internal=True,
                    show_swing=False,
                    confluence_filter=False,
                )
                lab_engine = run_luxalgo_smc_engine(df, lab_config)
                lab_zones = identify_supply_demand_zones(df)
                lab_result = run_bos_choch_head_to_head(
                    df, lab_engine, lab_zones,
                    target_r=float(lab_target_r),
                    max_holding=int(lab_max_holding),
                    fee_pct_per_side=float(lab_fee),
                )
            st.session_state["bos_choch_lab_result"] = lab_result
            st.session_state["bos_choch_lab_symbol"] = str(symbol)
            st.success("BOS/CHoCH Head-to-Head Test সম্পন্ন হয়েছে।")
        except Exception as lab_error:
            st.exception(lab_error)

    lab_result = st.session_state.get("bos_choch_lab_result")
    lab_result_symbol = st.session_state.get("bos_choch_lab_symbol")
    if lab_result is not None and lab_result_symbol == str(symbol):
        traditional = lab_result.get("traditional", {})
        gated = lab_result.get("demand_7of7", {})
        trad_summary = traditional.get("summary", {})
        gate_summary = gated.get("summary", {})
        st.subheader(f"📊 {symbol} — Final Performance Comparison")
        comparison = pd.DataFrame([
            {"Performance": "Total Executed Trades", "Traditional SMC": trad_summary.get("trade_count", 0),
             "SMC + Demand 7/7": gate_summary.get("trade_count", 0)},
            {"Performance": "Win Rate (%)", "Traditional SMC": trad_summary.get("win_rate_pct"),
             "SMC + Demand 7/7": gate_summary.get("win_rate_pct")},
            {"Performance": "Profit Factor", "Traditional SMC": trad_summary.get("profit_factor"),
             "SMC + Demand 7/7": gate_summary.get("profit_factor")},
            {"Performance": "Net Equity Return (%)", "Traditional SMC": trad_summary.get("net_equity_return_pct", 0),
             "SMC + Demand 7/7": gate_summary.get("net_equity_return_pct", 0)},
            {"Performance": "Maximum Drawdown (%)", "Traditional SMC": trad_summary.get("max_drawdown_pct"),
             "SMC + Demand 7/7": gate_summary.get("max_drawdown_pct")},
            {"Performance": "Average R", "Traditional SMC": trad_summary.get("average_r"),
             "SMC + Demand 7/7": gate_summary.get("average_r")},
        ])
        st.dataframe(comparison, use_container_width=True, hide_index=True)
        diag = lab_result.get("diagnostics", {})
        st.subheader("🔍 Setup & 7/7 Audit")
        diag_rows = [
            ("Validated OHLCV Candles", diag.get("validated_candles", 0)),
            ("Confirmed BOS/CHoCH Events", diag.get("bos_choch_events", 0)),
            ("Events without linked OB", diag.get("events_without_linked_ob", 0)),
            ("Events without matching zone", diag.get("events_without_matching_zone", 0)),
            ("Matched Demand Setups", diag.get("matched_demand_setups", 0)),
            ("Matched Supply Setups (7/7 not applied)", diag.get("matched_supply_setups", 0)),
            ("Demand 7/7 at Entry", diag.get("demand_7of7_at_entry", 0)),
            ("Demand not 7/7 at Entry", diag.get("demand_not_7of7_at_entry", 0)),
            ("Traditional Executed Trades", diag.get("traditional_executed_trades", 0)),
            ("Demand 7/7 Executed Trades", diag.get("demand_7of7_executed_trades", 0)),
        ]
        st.dataframe(pd.DataFrame(diag_rows, columns=["Audit Item", "Count"]),
                     use_container_width=True, hide_index=True)
        for label, result_set in (("Traditional SMC — All Zones", traditional),
                                  ("SMC + Demand 7/7", gated)):
            st.markdown(f"**{label}**")
            skipped = result_set.get("diagnostics", {})
            st.caption(
                f"7/7 gate rejected: {skipped.get('skipped_7of7_gate', 0)} | "
                f"Skipped: overlapping open trade {skipped.get('skipped_open_position', 0)} | "
                f"Invalid risk {skipped.get('skipped_invalid_risk', 0)}"
            )
            trades = result_set.get("trades", pd.DataFrame())
            if trades is not None and not trades.empty:
                st.dataframe(trades, use_container_width=True, hide_index=True)
                st.download_button(
                    f"Download {label} Trades CSV",
                    trades.to_csv(index=False).encode("utf-8"),
                    file_name=f"{symbol}_{'traditional' if label.startswith('Traditional') else 'demand_7of7'}_trades.csv",
                    mime="text/csv",
                    key=f"download_{'traditional' if label.startswith('Traditional') else 'demand_7of7'}_{symbol}",
                )
            else:
                st.info("এই Engine-এ কোনো Executed Trade পাওয়া যায়নি। উপরের Audit-এ কারণ দেখুন।")
        setup_audit = lab_result.get("setup_audit", pd.DataFrame())
        with st.expander("All matched BOS/CHoCH setup audit", expanded=False):
            if setup_audit is not None and not setup_audit.empty:
                st.dataframe(setup_audit, use_container_width=True, hide_index=True)
                st.download_button(
                    "Download Setup Audit CSV",
                    setup_audit.to_csv(index=False).encode("utf-8"),
                    file_name=f"{symbol}_bos_choch_setup_audit.csv",
                    mime="text/csv",
                    key=f"download_bos_setup_audit_{symbol}",
                )
            else:
                st.info("কোনো matched setup audit row নেই।")
    elif lab_result is not None:
        st.info("আগের Test অন্য symbol-এর ছিল। বর্তমান symbol-এর জন্য আবার Run চাপুন।")

    # FVG TABLE

    st.subheader(
        "🟦 Fair Value Gap Analysis"
    )

    fvgs = advanced_result.get(
        "fvgs",
        pd.DataFrame()
    )

    if not fvgs.empty:

        st.dataframe(
            fvgs.sort_values(
                "Date",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No Fair Value Gap detected."
        )

    # LIQUIDITY ANALYSIS

    st.divider()

    st.subheader(
        "💧 Liquidity Analysis"
    )

    liquidity_col1, liquidity_col2 = st.columns(2)

    with liquidity_col1:

        st.markdown(
            "**Liquidity Pools**"
        )

        liquidity = advanced_result.get(
            "liquidity",
            pd.DataFrame()
        )

        if not liquidity.empty:

            st.dataframe(
                liquidity.sort_values(
                    "Date",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No liquidity pools detected."
            )

    with liquidity_col2:

        st.markdown(
            "**Liquidity Sweeps**"
        )

        sweeps = advanced_result.get(
            "sweeps",
            pd.DataFrame()
        )

        if not sweeps.empty:

            st.dataframe(
                sweeps.sort_values(
                    "Date",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No liquidity sweep detected."
            )

    # EQUAL HIGHS / LOWS

    st.subheader(
        "Equal Highs / Equal Lows"
    )

    equal_levels = advanced_result.get(
        "equal_levels",
        pd.DataFrame()
    )

    if not equal_levels.empty:

        st.dataframe(
            equal_levels,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No Equal High / Equal Low cluster detected."
        )

    # DISPLACEMENT

    st.divider()

    st.subheader(
        "⚡ Displacement Analysis"
    )

    displacement = advanced_result.get(
        "displacement",
        pd.DataFrame()
    )

    if not displacement.empty:

        st.dataframe(
            displacement.sort_values(
                "Date",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No displacement candle detected."
        )

    # EVENT HISTORY

    st.divider()

    st.header(
        "📚 SMC Event History"
    )

    history = build_smc_event_history(

        symbol,

        structure_result,

        advanced_result

    )

    if not history.empty:

        filter_col1, filter_col2, filter_col3 = st.columns(3)

        with filter_col1:

            event_types = sorted(
                history["Event Type"].dropna().unique().tolist()
            )

            selected_types = st.multiselect(
                "Event Type",
                event_types,
                default=event_types
            )

        with filter_col2:

            directions = sorted(
                history["Direction"].dropna().unique().tolist()
            )

            selected_directions = st.multiselect(
                "Direction",
                directions,
                default=directions
            )

        with filter_col3:

            statuses = sorted(
                history["Status"].dropna().unique().tolist()
            )

            selected_statuses = st.multiselect(
                "Status",
                statuses,
                default=statuses
            )

        filtered_history = history[

            history["Event Type"].isin(selected_types)

            & history["Direction"].isin(selected_directions)

            & history["Status"].isin(selected_statuses)

        ]

        st.dataframe(
            filtered_history,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(

            "Download SMC Event History CSV",

            data=filtered_history.to_csv(
                index=False
            ).encode("utf-8"),

            file_name=f"{symbol}_SMC_Event_History.csv",

            mime="text/csv"

        )

    else:

        st.info(
            "No SMC events available for event history."
        )

    # DATA INFORMATION

    st.divider()

    st.subheader(
        "ℹ️ Analysis Information"
    )

    st.write(
        f"**Security:** {symbol}"
    )

    st.write(
        f"**Historical Candles:** {len(df)}"
    )

    st.write(
        f"**Latest Data Date:** {df['Date'].iloc[-1]}"
    )

    st.write(
        f"**Current Analysis Price:** {format_number(current_price)}"
    )

    st.warning(
        "SMC analysis is rule-based and uses historical OHLCV. "
        "It does not confirm actual institutional orders, "
        "future price direction, or trading profitability."
    )


# ============================================================
# 7. FINAL APP EXECUTION
# ============================================================

st.divider()

st.header(
    "🚀 Run Complete SMC Analysis"
)

if not st.session_state.historical_data.empty:

    final_symbol = st.session_state.selected_symbol

    run_final_smc_dashboard(

        st.session_state.historical_data,

        final_symbol

    )

else:

    st.info(
        "প্রথমে উপরের Historical Market Data অংশ থেকে "
        "একটি Share-এর Historical Data Load করুন। "
        "তারপর Complete SMC Dashboard চালু হবে।"
    )


# ============================================================
# NEWS INTELLIGENCE
# ============================================================

st.divider()
st.header("📰 DSE News Intelligence")
st.markdown("[Official DSE PSI & Material Information](https://www.dse.com.bd/filings/psi) · [DSE News & Disclosures](https://www.dse.com.bd/news) · [BSEC Press Releases](https://sec.gov.bd/press-release)")
st.caption(
    "Symbol-specific and Bangladesh market news from Google News RSS. "
    "This is a news discovery feed, not a verified official DSE disclosure terminal. "
    "Open the original source before acting on any item."
)

@st.cache_data(ttl=900, show_spinner=False)
def _cached_symbol_news(symbol):
    return get_symbol_news(symbol, limit=30)

_news_symbol = st.text_input(
    "News for trading code",
    value=st.session_state.get("selected_symbol", DEFAULT_SYMBOL),
    key="news_symbol_input"
).strip().upper()
_news_refresh = st.button("🔄 Refresh News", key="refresh_symbol_news")
if _news_refresh:
    _cached_symbol_news.clear()
try:
    with st.spinner("Collecting recent market and company news..."):
        _news_df = _cached_symbol_news(_news_symbol)
    if _news_df is None or _news_df.empty:
        st.info("এই symbol-এর জন্য বর্তমানে কোনো news item পাওয়া যায়নি। পরে আবার চেষ্টা করুন।")
    else:
        _news_metrics = st.columns(3)
        _news_metrics[0].metric("News Items", len(_news_df))
        _news_metrics[1].metric("Positive", int((_news_df["Sentiment"] == "Positive").sum()))
        _news_metrics[2].metric("Negative", int((_news_df["Sentiment"] == "Negative").sum()))
        for _, _news_row in _news_df.head(20).iterrows():
            _news_title = str(_news_row.get("Title", "Untitled"))
            _news_url = str(_news_row.get("URL", ""))
            _news_source = str(_news_row.get("Source", "Unknown source"))
            _news_date = str(_news_row.get("Published", "Date unavailable"))
            _news_sentiment = str(_news_row.get("Sentiment", "Neutral"))
            _news_category = str(_news_row.get("Category", "General"))
            if _news_url.startswith("https://"):
                st.markdown(f"**[{_news_title}]({_news_url})**")
            else:
                st.markdown(f"**{_news_title}**")
            _news_source_type = str(_news_row.get("Source Type", "Media / Aggregator"))
            _news_relevance = str(_news_row.get("Potential Price Relevance", "No directional inference"))
            st.caption(f"{_news_source} | {_news_date} | {_news_category} | {_news_source_type} | Sentiment: {_news_sentiment}")
            st.caption(_news_relevance)
        st.caption(
            "Sentiment is keyword-based and may be wrong in context. "
            "News sentiment is not a price target or a prediction of market impact."
        )
except Exception as _news_error:
    st.warning(f"News feed unavailable: {str(_news_error)[:220]}")


# ============================================================
# APPLICATION FOOTER
# ============================================================

st.divider()

st.caption(
    "DSE Smart Money Monitor Version 6.5 | "
    "Research & Analytical Tool | "
    "Not Investment Advice"
)

st.caption(
    f"Last application refresh: "
    f"{current_bd_time().strftime('%d %B %Y, %I:%M:%S %p')}"
)

# ============================================================
# END OF PART 4
# ============================================================

# ============================================================
# 8. ALL-SHARE HYBRID OPPORTUNITY SCANNER
# ============================================================

st.divider()
st.header("🌐 All-Share Hybrid Opportunity Scanner")
st.caption(
    "Scans securities listed in the current DSE market feed using cached StockNow daily candles. "
    "A missing or stale history is reported and cannot generate a Buy setup."
)

if "all_share_scan_results" not in st.session_state:
    st.session_state.all_share_scan_results = pd.DataFrame()
if "all_share_scan_coverage" not in st.session_state:
    st.session_state.all_share_scan_coverage = {}

universe_symbols = extract_symbols(market_data)
live_quotes = quote_lookup(market_data)

scan_col1, scan_col2 = st.columns([3, 1])
with scan_col1:
    st.write(f"**Symbols found in current DSE feed:** {len(universe_symbols)}")
with scan_col2:
    run_all_share_scan = st.button(
        "🔎 Scan All Shares",
        type="primary",
        use_container_width=True,
        disabled=not bool(universe_symbols)
    )

if run_all_share_scan:
    scan_rows = []
    scan_errors = []
    usable_history = 0
    progress = st.progress(0, text="Preparing all-share scan...")
    status = st.empty()
    as_of = current_bd_time()

    for index, scan_symbol in enumerate(universe_symbols):
        try:
            history = fetch_stocknow_history(
                symbol=scan_symbol,
                batch_size=400,
                max_batches=1
            )
            if history is not None and not history.empty:
                usable_history += 1
                evaluated = evaluate_symbol(
                    scan_symbol,
                    history,
                    smc_events=None,
                    data_as_of=as_of,
                    max_data_age_days=5
                )
                quote = live_quotes.get(scan_symbol, {})
                evaluated["market_ltp"] = quote.get("ltp")
                evaluated["market_volume"] = quote.get("market_volume")
                evaluated["data_source"] = "StockNow daily OHLCV"
                scan_rows.append(evaluated)
            else:
                scan_errors.append({"symbol": scan_symbol, "reason": "No historical candles returned"})
                scan_rows.append({
                    "symbol": scan_symbol, "signal": "INSUFFICIENT_DATA",
                    "score": 0, "risk_level": "Unknown", "strategy": "Hybrid",
                    "last_close": np.nan, "data_date": None, "data_age_days": None,
                    "reasons": [], "warnings": ["No historical candles returned"],
                    "entry_zone_low": np.nan, "entry_zone_high": np.nan,
                    "stop_loss": np.nan, "target_1": np.nan, "risk_reward": np.nan,
                    "position_size_risk_1pct": 0, "market_ltp": quote_lookup(market_data).get(scan_symbol, {}).get("ltp"),
                    "market_volume": None, "data_source": "StockNow daily OHLCV"
                })
        except Exception as error:
            scan_errors.append({"symbol": scan_symbol, "reason": str(error)[:180]})
            scan_rows.append({
                "symbol": scan_symbol, "signal": "INSUFFICIENT_DATA",
                "score": 0, "risk_level": "Unknown", "strategy": "Hybrid",
                "last_close": np.nan, "data_date": None, "data_age_days": None,
                "reasons": [], "warnings": [str(error)[:180]],
                "entry_zone_low": np.nan, "entry_zone_high": np.nan,
                "stop_loss": np.nan, "target_1": np.nan, "risk_reward": np.nan,
                "position_size_risk_1pct": 0, "market_ltp": np.nan,
                "market_volume": np.nan, "data_source": "StockNow daily OHLCV"
            })
        progress.progress((index + 1) / len(universe_symbols),
                          text=f"Scanning {index + 1}/{len(universe_symbols)}: {scan_symbol}")
        status.caption(f"Completed: {index + 1} | History available: {usable_history} | Issues: {len(scan_errors)}")

    ranked = rank_opportunities(scan_rows)
    st.session_state.all_share_scan_results = ranked
    st.session_state.all_share_scan_coverage = {
        "universe": len(universe_symbols),
        "history_available": usable_history,
        "issues": len(scan_errors),
        "completed_at": as_of.strftime("%d %b %Y %I:%M:%S %p")
    }
    progress.empty()
    status.empty()

coverage = st.session_state.all_share_scan_coverage
if coverage:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("DSE Universe", coverage.get("universe", 0))
    m2.metric("History Available", coverage.get("history_available", 0))
    m3.metric("Data Issues", coverage.get("issues", 0))
    m4.metric("Last Scan", coverage.get("completed_at", "N/A"))
    results = st.session_state.all_share_scan_results
    if not results.empty:
        st.subheader("🏆 Best 10 — Risk-aware ranking")
        display_columns = [
            c for c in ["rank", "symbol", "signal", "score", "risk_level",
                        "last_close", "data_date", "data_age_days",
                        "entry_zone_low", "entry_zone_high", "stop_loss",
                        "target_1", "risk_reward", "position_size_risk_1pct"]
            if c in results.columns
        ]
        st.dataframe(
            results[display_columns].head(10),
            use_container_width=True,
            hide_index=True
        )
        st.caption(
            "Position size is an illustrative quantity for Tk 100,000 equity at 1% risk; "
            "it excludes board-lot rules, liquidity limits, fees and slippage. "
            "No SMC confirmation is injected into this first scanner version, so Buy setups are intentionally conservative."
        )
        with st.expander("View complete scan results"):
            st.dataframe(results, use_container_width=True, hide_index=True)
        csv_data = results.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download all-share scan CSV",
            data=csv_data,
            file_name="dse_all_share_hybrid_scan.csv",
            mime="text/csv"
        )
else:
    st.info(
        "Scan এখনো চালানো হয়নি। Scan All Shares চাপলে DSE feed-এ পাওয়া সব symbol-এর "
        "StockNow daily history পরীক্ষা হবে। প্রথম scan-এ সময় লাগতে পারে; পরের scan-এ "
        "15-minute cache ব্যবহার হবে।"
    )



# ============================================================
# 9. PERMANENT ALL-SHARE SUPABASE STORAGE (PHASE 1 TEST)
# ============================================================

st.divider()
st.header("🗄️ Permanent DSE Historical Database")
st.caption(
    "Phase 1: verify the complete current tradeable-symbol list, register new symbols, "
    "then sync historical OHLCV in controlled resumable batches. Existing history and statuses are preserved."
)

try:
    _all_storage_registry = get_share_universe()
    _all_storage_stats = get_supabase_storage_stats()
    _db_ready = True
except Exception as _db_error:
    _all_storage_registry = []
    _all_storage_stats = {}
    _db_ready = False
    st.warning(
        "All-share database schema এখনো প্রস্তুত নয় অথবা Supabase connection issue আছে. "
        "GitHub-এর supabase_all_share_schema.sql ফাইলটি Supabase SQL Editor-এ একবার Run করতে হবে. "
        f"Details: {str(_db_error)[:220]}"
    )

if _db_ready:
    st.subheader("DSE Tradeable Symbol Registry")
    st.caption(
        "এখানে bdshare-এর DSE current trading-code list ব্যবহার করা হয়। "
        "এটি current market quote feed-এর চেয়ে ভালো universe source; "
        "নতুন symbol যোগ হবে, আগের status পরিবর্তন হবে না।"
    )
    _refresh_registry = st.button(
        "🔄 Refresh DSE Share Registry",
        disabled=not _storage.get("supabase", False),
        help="Fetch current tradeable DSE symbols and add only previously unseen codes."
    )
    if _refresh_registry:
        with st.spinner("Fetching DSE current tradeable symbol list..."):
            _dse_codes = get_dse_current_trading_codes()
            if not _dse_codes:
                st.error(
                    "DSE trading-code list পাওয়া যায়নি। কোনো Registry পরিবর্তন করা হয়নি। "
                    "কিছুক্ষণ পর আবার চেষ্টা করুন।"
                )
            elif not (100 <= len(_dse_codes) <= 1000):
                st.error(
                    f"অস্বাভাবিক symbol count ({len(_dse_codes)})। "
                    "ভুল বা অসম্পূর্ণ তালিকা যেন Registry-তে না যায়, তাই কোনো পরিবর্তন করা হয়নি।"
                )
            else:
                try:
                    _added_codes = upsert_share_universe(
                        _dse_codes,
                        status="active",
                        note="Discovered from bdshare current trading-code list"
                    )
                    st.success(
                        f"DSE list যাচাই হয়েছে: {len(_dse_codes):,}টি tradeable symbol পাওয়া গেছে। "
                        f"নতুন {int(_added_codes):,}টি Registry-তে যোগ হয়েছে।"
                    )
                    st.caption(
                        "এটি শুধু symbol registry update করেছে; কোনো historical OHLCV download বা "
                        "Backblaze B2 read/write করা হয়নি।"
                    )
                    _all_storage_registry = get_share_universe()
                except Exception as _registry_error:
                    st.error(f"Registry update failed: {str(_registry_error)[:300]}")

    _db1, _db2, _db3 = st.columns(3)
    _db1.metric("Stored Candles", f"{int(_all_storage_stats.get('total_rows') or 0):,}")
    _db2.metric("Stored Symbols", f"{int(_all_storage_stats.get('total_symbols') or 0):,}")
    _db3.metric("Physical Table Size", _all_storage_stats.get("total_size_pretty", "N/A"))

    st.subheader("16-Share SMC Engine Test")
    st.caption(
        "নিচের বাটনটি Permanent Database থেকে সরাসরি ১৬টি নির্ধারিত শেয়ারের "
        "Supabase ও Backblaze B2 history নিয়ে SMC backtest চালাবে। "
        "Historical Market Data-তে আলাদা করে একটি শেয়ার Load করার প্রয়োজন নেই।"
    )
    _smc_marginal = ["MJLBD", "UPGDCL"]
    _smc_non_marginal = [
        "AAMRATECH", "ACMEPL", "BBS", "BDTHAI", "CENTRALPHL",
        "DESHBANDHU", "FORTUNE", "FUWANGCER", "GOLDENSON",
        "KEYACOSMET", "ORIONPHARM", "RELIANCE1", "SILVAPHL", "TALLUSPIN"
    ]
    _smc_symbols = _smc_marginal + _smc_non_marginal

    st.subheader("⚖️ 5-Share Comparative Trading Engine Lab")
    st.caption(
        "একই ৫টি শেয়ার ও একই historical OHLCV দিয়ে SMC, EMA, MACD, RSI + Bollinger, "
        "Supertrend এবং Hybrid engine তুলনা করবে। প্রতিটি engine-এর entry পরের দিনের Open-এ; "
        "indicator engine-এ ATR stop, 2R target, ৩০ candle maximum holding, প্রতি পাশে ০.৪% fee "
        "এবং প্রতি trade-এ ১% equity risk।"
    )
    _cmp_symbols = ["MJLBD", "UPGDCL", "AAMRATECH", "BBS", "BDTHAI"]
    _cmp_run = st.button(
        "🚀 Run 5-Share Comparative Engine Test",
        type="primary",
        disabled=not (_storage.get("supabase", False) or _storage.get("r2", False))
    )
    if _cmp_run:
        _cmp_rows = []
        _cmp_trades = []
        _cmp_audit_rows = []
        _cmp_progress = st.progress(0)
        _cmp_status = st.empty()
        for _cmp_i, _cmp_symbol in enumerate(_cmp_symbols, start=1):
            _cmp_status.write(f"Loading and comparing {_cmp_symbol} ({_cmp_i}/5)...")
            _cmp_frames = []
            _cmp_sources = []
            if _storage.get("supabase", False):
                try:
                    _cmp_part = load_supabase_history(_cmp_symbol)
                    if not _cmp_part.empty:
                        _cmp_frames.append(_cmp_part)
                        _cmp_sources.append("Supabase")
                except Exception as _cmp_error:
                    pass
            if _storage.get("r2", False):
                try:
                    _cmp_part = load_r2_history(_cmp_symbol)
                    if not _cmp_part.empty:
                        _cmp_frames.append(_cmp_part)
                        _cmp_sources.append("Backblaze B2")
                except Exception as _cmp_error:
                    pass
            if _cmp_frames:
                _cmp_data = pd.concat(_cmp_frames, ignore_index=True)
                _cmp_raw_audit = audit_ohlcv_integrity(_cmp_data)
                _cmp_data["Date"] = pd.to_datetime(_cmp_data["Date"], errors="coerce", utc=True)
                for _cmp_col in ["Open", "High", "Low", "Close", "Volume"]:
                    _cmp_data[_cmp_col] = pd.to_numeric(_cmp_data[_cmp_col], errors="coerce")
                _cmp_data = _cmp_data.dropna(subset=["Date", "Open", "High", "Low", "Close", "Volume"])
                _cmp_data = _cmp_data.sort_values("Date").drop_duplicates("Date", keep="last").reset_index(drop=True)
                _cmp_data, _cmp_metadata_audit, _cmp_adjustment_warning = apply_verified_data_rules(_cmp_data, _cmp_symbol)
            else:
                _cmp_data = pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
                _cmp_raw_audit = {"Rows": 0, "Invalid Date": 0, "Duplicate Dates": 0,
                                  "Conflicting Duplicate Dates": 0, "Invalid OHLCV": 0,
                                  "Negative Volume": 0}
                _cmp_adjustment_warning = "No historical data source returned candles."
            _cmp_audit_rows.append({
                "Symbol": _cmp_symbol, "Candles": len(_cmp_data),
                "Sources": " + ".join(_cmp_sources) if _cmp_sources else "None",
                "Raw Rows": _cmp_raw_audit.get("Rows"),
                "Duplicate Dates": _cmp_raw_audit.get("Duplicate Dates"),
                "Conflicting Duplicates": _cmp_raw_audit.get("Conflicting Duplicate Dates"),
                "Invalid OHLCV": _cmp_raw_audit.get("Invalid OHLCV"),
                "Metadata Warning": _cmp_adjustment_warning or ""
            })
            if len(_cmp_data) < 220:
                for _cmp_engine in ["SMC", "EMA Trend", "MACD Momentum",
                                    "RSI + Bollinger Mean Reversion", "Supertrend", "Hybrid Confluence"]:
                    _cmp_rows.append({
                        "Symbol": _cmp_symbol, "Engine": _cmp_engine, "Candles": len(_cmp_data),
                        "Trades": 0, "Win Rate %": None, "Profit Factor": None,
                        "Net Return %": None, "Max Drawdown %": None, "Average R": None,
                        "Status": "Insufficient history (<220 candles)"
                    })
            else:
                try:
                    _cmp_smc = run_smc_backtest(_cmp_data)
                    _cmp_smc_summary = _cmp_smc.get("summary", {})
                    _cmp_smc_trades = _cmp_smc.get("trades", pd.DataFrame())
                    if not _cmp_smc_trades.empty:
                        _cmp_smc_trades = score_smc_trades(_cmp_data, _cmp_smc_trades)
                    _cmp_rows.append({
                        "Symbol": _cmp_symbol, "Engine": "SMC",
                        "Candles": len(_cmp_data),
                        "Trades": int(_cmp_smc_summary.get("trade_count", len(_cmp_smc_trades))),
                        "Win Rate %": _cmp_smc_summary.get("win_rate_pct"),
                        "Profit Factor": _cmp_smc_summary.get("profit_factor"),
                        "Net Return %": _cmp_smc_summary.get("net_equity_return_pct"),
                        "Max Drawdown %": _cmp_smc_summary.get("max_drawdown_pct"),
                        "Average R": _cmp_smc_summary.get("average_r"),
                        "Avg SMC Quality": round(pd.to_numeric(_cmp_smc_trades.get("SMC Quality Score", pd.Series(dtype=float)), errors="coerce").mean(), 1) if not _cmp_smc_trades.empty else None,
                        "Avg Technical Points /13": round(pd.to_numeric(_cmp_smc_trades.get("Technical Points", pd.Series(dtype=float)), errors="coerce").mean(), 2) if not _cmp_smc_trades.empty else None,
                        "Status": "Completed" if not _cmp_smc_trades.empty else "No qualifying signals"
                    })
                    if not _cmp_smc_trades.empty:
                        _cmp_smc_trades = _cmp_smc_trades.copy()
                        _cmp_smc_trades.insert(0, "Symbol", _cmp_symbol)
                        _cmp_smc_trades.insert(1, "Engine", "SMC")
                        _cmp_trades.append(_cmp_smc_trades)
                    _cmp_suite = run_indicator_engine_suite(_cmp_data)
                    for _cmp_name, _cmp_result in _cmp_suite.items():
                        _cmp_summary = _cmp_result.get("summary", {})
                        _cmp_trade_df = _cmp_result.get("trades", pd.DataFrame())
                        _cmp_rows.append({
                            "Symbol": _cmp_symbol, "Engine": _cmp_name,
                            "Candles": len(_cmp_data),
                            "Trades": _cmp_summary.get("Trades", 0),
                            "Win Rate %": _cmp_summary.get("Win Rate %"),
                            "Profit Factor": _cmp_summary.get("Profit Factor"),
                            "Net Return %": _cmp_summary.get("Net Return %"),
                            "Max Drawdown %": _cmp_summary.get("Max Drawdown %"),
                            "Average R": _cmp_summary.get("Average R"),
                            "Status": _cmp_summary.get("Status", "Completed")
                        })
                        if not _cmp_trade_df.empty:
                            _cmp_trade_df = _cmp_trade_df.copy()
                            _cmp_trade_df.insert(0, "Symbol", _cmp_symbol)
                            _cmp_trades.append(_cmp_trade_df)
                except Exception as _cmp_error:
                    _cmp_rows.append({
                        "Symbol": _cmp_symbol, "Engine": "Engine suite",
                        "Candles": len(_cmp_data), "Trades": 0,
                        "Win Rate %": None, "Profit Factor": None,
                        "Net Return %": None, "Max Drawdown %": None,
                        "Average R": None, "Status": "Error: " + str(_cmp_error)[:180]
                    })
            _cmp_progress.progress(_cmp_i / 5)
        _cmp_progress.empty()
        _cmp_status.success("5-share comparative engine run completed.")
        _cmp_result_df = pd.DataFrame(_cmp_rows)
        _cmp_audit_df = pd.DataFrame(_cmp_audit_rows)
        _cmp_trade_export = pd.concat(_cmp_trades, ignore_index=True) if _cmp_trades else pd.DataFrame()
        st.session_state["comparative_engine_summary"] = _cmp_result_df
        st.session_state["comparative_engine_audit"] = _cmp_audit_df
        st.session_state["comparative_engine_trades"] = _cmp_trade_export
        st.markdown("**Engine performance comparison**")
        if not _cmp_result_df.empty:
            st.dataframe(_cmp_result_df, use_container_width=True, hide_index=True)
            _cmp_tsv = _cmp_result_df.to_csv(index=False, sep="\t")
            st.components.v1.html(
                "<button id='copy-comparative-engine' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy analysis table</button>"
                "<script>const d=" + json.dumps(_cmp_tsv) + ";const b=document.getElementById('copy-comparative-engine');"
                "b.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(d);b.innerText='✓ Copied';}"
                "catch(e){const t=document.createElement('textarea');t.value=d;document.body.appendChild(t);t.select();"
                "const ok=document.execCommand('copy');t.remove();b.innerText=ok?'✓ Copied':'Copy failed';}"
                "setTimeout(()=>b.innerText='📋 Copy analysis table',1800);});</script>", height=48
            )
        with st.expander("Input data integrity details"):
            st.dataframe(_cmp_audit_df, use_container_width=True, hide_index=True)
        if not _cmp_trade_export.empty:
            _cal_smc = _cmp_trade_export[
                _cmp_trade_export.get("Engine", pd.Series(index=_cmp_trade_export.index, dtype=str)).astype(str).eq("SMC")
            ].copy()
            if not _cal_smc.empty:
                st.markdown("**Score Calibration Analysis — SMC trades only**")
                st.caption(
                    "Score-ভিত্তিক historical trade outcome পরীক্ষা। Win = Net Return > 0; "
                    "Profit Factor = মোট positive Net Return / absolute মোট negative Net Return। "
                    "কম sample-এর ফলাফলকে নির্ভরযোগ্য সিদ্ধান্ত ধরা যাবে না।"
                )
                for _cal_col in ["SMC Quality Score", "Technical Points", "Net Return %", "R Multiple"]:
                    if _cal_col in _cal_smc.columns:
                        _cal_smc[_cal_col] = pd.to_numeric(_cal_smc[_cal_col], errors="coerce")
                _cal_smc = _cal_smc.dropna(subset=["SMC Quality Score", "Technical Points", "Net Return %"])
                def _cal_group(frame, score_col, bins, labels, score_name):
                    if frame.empty:
                        return pd.DataFrame()
                    work = frame.copy()
                    work["Score Band"] = pd.cut(
                        work[score_col], bins=bins, labels=labels, right=False, include_lowest=True
                    )
                    rows = []
                    for band in labels:
                        part = work[work["Score Band"].astype(str) == str(band)]
                        if part.empty:
                            continue
                        returns = pd.to_numeric(part["Net Return %"], errors="coerce").dropna()
                        wins = returns[returns > 0]
                        losses = returns[returns < 0]
                        pf = (wins.sum() / abs(losses.sum())) if len(losses) and abs(losses.sum()) > 0 else (float("inf") if len(wins) else np.nan)
                        avg_r = pd.to_numeric(part.get("R Multiple", pd.Series(index=part.index, dtype=float)), errors="coerce").mean()
                        rows.append({
                            "Score Band": str(band), "Trades": int(len(returns)),
                            "Win Rate %": round(float((returns > 0).mean() * 100), 2),
                            "Profit Factor": round(float(pf), 3) if pd.notna(pf) and np.isfinite(pf) else ("∞" if pf == float("inf") else None),
                            "Avg Net Return %": round(float(returns.mean()), 3),
                            "Total Net Return % (sum)": round(float(returns.sum()), 3),
                            "Average R": round(float(avg_r), 3) if pd.notna(avg_r) else None,
                            "Sample Status": "Reviewable (n≥10)" if len(returns) >= 10 else "Small sample"
                        })
                    return pd.DataFrame(rows)
                _cal_q = _cal_group(
                    _cal_smc, "SMC Quality Score",
                    [0, 60, 70, 80, 90, 101],
                    ["0–59", "60–69", "70–79", "80–89", "90–100"],
                    "SMC Quality"
                )
                _cal_t = _cal_group(
                    _cal_smc, "Technical Points",
                    [0, 6, 8, 10, 11.7, 13.01],
                    ["0–5.99", "6–7.99", "8–9.99", "10–11.69", "11.7–13"],
                    "Technical Points"
                )
                if not _cal_q.empty:
                    st.markdown("**A. SMC Quality Score অনুযায়ী ফলাফল**")
                    st.dataframe(_cal_q, use_container_width=True, hide_index=True)
                if not _cal_t.empty:
                    st.markdown("**B. Technical Points অনুযায়ী ফলাফল**")
                    st.dataframe(_cal_t, use_container_width=True, hide_index=True)
                _cal_symbol_rows = []
                for _cal_symbol, _cal_part in _cal_smc.groupby("Symbol"):
                    for _cal_metric, _cal_col, _cal_edges, _cal_labels in [
                        ("SMC Quality", "SMC Quality Score", [0, 60, 70, 80, 90, 101], ["0–59", "60–69", "70–79", "80–89", "90–100"]),
                        ("Technical Points", "Technical Points", [0, 6, 8, 10, 11.7, 13.01], ["0–5.99", "6–7.99", "8–9.99", "10–11.69", "11.7–13"])
                    ]:
                        _tmp = _cal_part.copy()
                        _tmp["Score Band"] = pd.cut(_tmp[_cal_col], bins=_cal_edges, labels=_cal_labels, right=False, include_lowest=True)
                        for _band in _cal_labels:
                            _part = _tmp[_tmp["Score Band"].astype(str) == _band]
                            if _part.empty:
                                continue
                            _ret = pd.to_numeric(_part["Net Return %"], errors="coerce").dropna()
                            _cal_symbol_rows.append({
                                "Symbol": _cal_symbol, "Score Type": _cal_metric, "Score Band": _band,
                                "Trades": len(_ret), "Win Rate %": round(float((_ret > 0).mean() * 100), 2),
                                "Avg Net Return %": round(float(_ret.mean()), 3),
                                "Average R": round(float(pd.to_numeric(_part.get("R Multiple", pd.Series(index=_part.index, dtype=float)), errors="coerce").mean()), 3)
                                    if "R Multiple" in _part.columns else None
                            })
                if _cal_symbol_rows:
                    with st.expander("Per-share score calibration details"):
                        st.dataframe(pd.DataFrame(_cal_symbol_rows), use_container_width=True, hide_index=True)
                _cal_corr_rows = []
                for _score_col, _score_label in [("SMC Quality Score", "SMC Quality"), ("Technical Points", "Technical Points")]:
                    _tmp = _cal_smc[[_score_col, "Net Return %"]].dropna()
                    # Spearman correlation via ranked values; avoids optional scipy dependency.
                    _corr = (
                        _tmp[_score_col].rank(method="average").corr(
                            _tmp["Net Return %"].rank(method="average"), method="pearson"
                        ) if len(_tmp) >= 3 else np.nan
                    )
                    _cal_corr_rows.append({
                        "Score": _score_label, "Matched Trades": len(_tmp),
                        "Spearman Correlation vs Net Return": round(float(_corr), 3) if pd.notna(_corr) else None,
                        "Interpretation": "Positive association" if pd.notna(_corr) and _corr > 0.1 else
                            "Negative association" if pd.notna(_corr) and _corr < -0.1 else
                            "No clear monotonic association" if pd.notna(_corr) else "Insufficient data"
                    })
                st.markdown("**C. Score ও বাস্তব ফলাফলের সম্পর্ক**")
                st.dataframe(pd.DataFrame(_cal_corr_rows), use_container_width=True, hide_index=True)
                st.session_state["score_calibration_quality"] = _cal_q
                st.session_state["score_calibration_technical"] = _cal_t
                st.session_state["score_calibration_symbol"] = pd.DataFrame(_cal_symbol_rows)
                st.session_state["score_calibration_correlation"] = pd.DataFrame(_cal_corr_rows)
                st.caption(
                    "এটি in-sample historical calibration, ভবিষ্যৎ লাভের নিশ্চয়তা নয়। "
                    "Score band-এ ১০টির কম ট্রেড থাকলে সিদ্ধান্ত স্থগিত রাখুন। "
                    "SMC Quality/Technical Points কেবল SMC ট্রেডে প্রযোজ্য; অন্য Engine-এর score ফাঁকা থাকা স্বাভাবিক।"
                )
            with st.expander("Trade-level export"):
                st.dataframe(_cmp_trade_export, use_container_width=True, hide_index=True)
                _trade_export_tsv = _cmp_trade_export.to_csv(index=False, sep="\t")
                st.components.v1.html(
                    "<button id='copy-smc-trade-level-export' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy trade-level table</button>"
                    "<script>const d=" + json.dumps(_trade_export_tsv) + ";const b=document.getElementById('copy-smc-trade-level-export');"
                    "b.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(d);b.innerText='✓ Copied';}"
                    "catch(e){const t=document.createElement('textarea');t.value=d;document.body.appendChild(t);t.select();"
                    "const ok=document.execCommand('copy');t.remove();b.innerText=ok?'✓ Copied':'Copy failed';}"
                    "setTimeout(()=>b.innerText='📋 Copy trade-level table',1800);});</script>",
                    height=48
                )
    elif st.session_state.get("comparative_engine_summary") is not None:
        st.caption("Last completed 5-share comparative engine result")
        _cmp_saved = st.session_state["comparative_engine_summary"]
        st.dataframe(_cmp_saved, use_container_width=True, hide_index=True)
        _cmp_saved_tsv = _cmp_saved.to_csv(index=False, sep="\t")
        st.components.v1.html(
            "<button id='copy-comparative-engine-saved' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy analysis table</button>"
            "<script>const d=" + json.dumps(_cmp_saved_tsv) + ";const b=document.getElementById('copy-comparative-engine-saved');"
            "b.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(d);b.innerText='✓ Copied';}"
            "catch(e){const t=document.createElement('textarea');t.value=d;document.body.appendChild(t);t.select();"
            "const ok=document.execCommand('copy');t.remove();b.innerText=ok?'✓ Copied':'Copy failed';}"
            "setTimeout(()=>b.innerText='📋 Copy analysis table',1800);});</script>", height=48
        )
        _saved_q = st.session_state.get("score_calibration_quality")
        _saved_t = st.session_state.get("score_calibration_technical")
        _saved_corr = st.session_state.get("score_calibration_correlation")
        _saved_symbol = st.session_state.get("score_calibration_symbol")
        if _saved_q is not None or _saved_t is not None:
            _cal_visible = st.session_state.get("show_score_calibration", False)
            _cal_button_label = (
                "🙈 Hide Score Calibration Analysis" if _cal_visible
                else "📊 Show Score Calibration Analysis"
            )
            if st.button(_cal_button_label, key="toggle_score_calibration"):
                _cal_visible = not _cal_visible
                st.session_state["show_score_calibration"] = _cal_visible
            if _cal_visible:
                _cal_copy_frames = []
                for _cal_copy_label, _cal_copy_df in (
                    ("SMC Quality Score", _saved_q),
                    ("Technical Points", _saved_t),
                    ("Score vs actual outcome", _saved_corr),
                    ("Per-share details", _saved_symbol),
                ):
                    if _cal_copy_df is not None and not _cal_copy_df.empty:
                        _cal_copy_part = _cal_copy_df.copy()
                        _cal_copy_part.insert(0, "Calibration Section", _cal_copy_label)
                        _cal_copy_frames.append(_cal_copy_part)
                if _cal_copy_frames:
                    _cal_copy_df = pd.concat(_cal_copy_frames, ignore_index=True, sort=False)
                    _cal_copy_tsv = _cal_copy_df.to_csv(index=False, sep="\t")
                    st.components.v1.html(
                        "<button id='copy-score-calibration-saved' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy Calibration Table</button>"
                        "<script>const d=" + json.dumps(_cal_copy_tsv) + ";const b=document.getElementById('copy-score-calibration-saved');"
                        "b.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(d);b.innerText='✓ Copied';}"
                        "catch(e){const t=document.createElement('textarea');t.value=d;document.body.appendChild(t);t.select();"
                        "const ok=document.execCommand('copy');t.remove();b.innerText=ok?'✓ Copied':'Copy failed';}"
                        "setTimeout(()=>b.innerText='📋 Copy Calibration Table',1800);});</script>",
                        height=48
                    )
                st.markdown("**Score Calibration Analysis — saved results**")
                if _saved_q is not None and not _saved_q.empty:
                    st.markdown("SMC Quality Score")
                    st.dataframe(_saved_q, use_container_width=True, hide_index=True)
                if _saved_t is not None and not _saved_t.empty:
                    st.markdown("Technical Points")
                    st.dataframe(_saved_t, use_container_width=True, hide_index=True)
                if _saved_corr is not None and not _saved_corr.empty:
                    st.markdown("Score vs actual outcome")
                    st.dataframe(_saved_corr, use_container_width=True, hide_index=True)
                if _saved_symbol is not None and not _saved_symbol.empty:
                    with st.expander("Per-share score calibration details"):
                        st.dataframe(_saved_symbol, use_container_width=True, hide_index=True)
    # ============================================================
    # SMC SCORE COMPONENT CONTRIBUTION ANALYSIS
    # ============================================================
    _component_trades = st.session_state.get("comparative_engine_trades")
    _component_visible = st.session_state.get("show_smc_component_contribution", False)
    _component_toggle_label = (
        "🙈 Hide SMC Score Component Contribution Analysis"
        if _component_visible else "🔬 Show SMC Score Component Contribution Analysis"
    )
    if st.button(_component_toggle_label, key="toggle_smc_component_contribution"):
        _component_visible = not _component_visible
        st.session_state["show_smc_component_contribution"] = _component_visible

    if _component_visible:
        st.markdown("**SMC Score Component Contribution Analysis**")
        if _component_trades is None or _component_trades.empty:
            st.warning("আগে 5-Share Comparative Engine Test চালিয়ে SMC trade data তৈরি করুন।")
        else:
            _component_smc = _component_trades.copy()
            if "Engine" in _component_smc.columns:
                _component_smc = _component_smc[
                    _component_smc["Engine"].astype(str).eq("SMC")
                ].copy()
            _component_smc["Net Return %"] = pd.to_numeric(
                _component_smc.get("Net Return %"), errors="coerce"
            )
            _component_smc = _component_smc.dropna(subset=["Net Return %"])

            _component_specs = [
                ("Strength", "Strength Pts", [0, 1, 2]),
                ("Base Candle", "Base Candle Pts", [0, 1, 2]),
                ("Freshness", "Freshness Pts", [0, 1.5, 3]),
                ("MLTFA", "MLTFA Pts", [0, 1]),
                ("EMA20", "EMA20 Pts", [0, 1]),
                ("RSI", "RSI Pts", [0, 1]),
                ("Origin", "Origin Pts", [0, 1]),
                ("Trend", "Trend Pts", [0, 1]),
            ]
            _component_rows = []
            _component_corr_rows = []
            for _component_name, _component_col, _component_levels in _component_specs:
                if _component_col not in _component_smc.columns:
                    _component_corr_rows.append({
                        "Component": _component_name, "Matched Trades": 0,
                        "Spearman vs Net Return": None, "Status": "Component column missing"
                    })
                    continue
                _component_smc[_component_col] = pd.to_numeric(
                    _component_smc[_component_col], errors="coerce"
                )
                _component_valid = _component_smc.dropna(
                    subset=[_component_col, "Net Return %"]
                )
                _component_rank_corr = (
                    _component_valid[_component_col].rank(method="average").corr(
                        _component_valid["Net Return %"].rank(method="average"),
                        method="pearson"
                    ) if len(_component_valid) >= 3 else np.nan
                )
                _component_corr_rows.append({
                    "Component": _component_name,
                    "Matched Trades": int(len(_component_valid)),
                    "Spearman vs Net Return": round(float(_component_rank_corr), 3)
                        if pd.notna(_component_rank_corr) else None,
                    "Status": "Weak positive association" if pd.notna(_component_rank_corr) and _component_rank_corr > 0.1
                        else "Weak negative association" if pd.notna(_component_rank_corr) and _component_rank_corr < -0.1
                        else "No clear association" if pd.notna(_component_rank_corr)
                        else "Insufficient data"
                })
                for _component_level in _component_levels:
                    _component_part = _component_valid[
                        np.isclose(_component_valid[_component_col], _component_level)
                    ]
                    if _component_part.empty:
                        continue
                    _component_returns = _component_part["Net Return %"].dropna()
                    _component_wins = _component_returns[_component_returns > 0]
                    _component_losses = _component_returns[_component_returns < 0]
                    _component_pf = (
                        _component_wins.sum() / abs(_component_losses.sum())
                        if len(_component_losses) and abs(_component_losses.sum()) > 0
                        else (float("inf") if len(_component_wins) else np.nan)
                    )
                    _component_r = pd.to_numeric(
                        _component_part.get("R Multiple", pd.Series(index=_component_part.index, dtype=float)),
                        errors="coerce"
                    )
                    _component_rows.append({
                        "Component": _component_name,
                        "Points / Level": _component_level,
                        "Trades": int(len(_component_returns)),
                        "Win Rate %": round(float((_component_returns > 0).mean() * 100), 2),
                        "Profit Factor": round(float(_component_pf), 3)
                            if pd.notna(_component_pf) and np.isfinite(_component_pf)
                            else ("∞" if _component_pf == float("inf") else None),
                        "Avg Net Return %": round(float(_component_returns.mean()), 3),
                        "Total Net Return % (sum)": round(float(_component_returns.sum()), 3),
                        "Average R": round(float(_component_r.mean()), 3)
                            if _component_r.notna().any() else None,
                        "Sample Status": "Reviewable (n≥10)" if len(_component_returns) >= 10 else "Small sample"
                    })

            _component_detail_df = pd.DataFrame(_component_rows)
            _component_corr_df = pd.DataFrame(_component_corr_rows)
            _component_sector = pd.to_numeric(
                _component_smc.get("Sector Support Pts", pd.Series(dtype=float)),
                errors="coerce"
            ).dropna()
            _component_sector_status = (
                "Unavailable — excluded from contribution inference"
                if "Sector Support Data" not in _component_smc.columns
                or _component_smc["Sector Support Data"].astype(str).eq("Unavailable").all()
                else "Check sector feed/mapping before interpretation"
            )
            st.caption(
                f"SMC trades analysed: {len(_component_smc)}. "
                "Each component is compared by its recorded point level; results are descriptive, "
                "not proof that a component causes profitable trades."
            )
            if not _component_detail_df.empty:
                st.markdown("**A. Component point-level outcome**")
                st.dataframe(_component_detail_df, use_container_width=True, hide_index=True)
            st.markdown("**B. Component correlation with Net Return**")
            st.dataframe(_component_corr_df, use_container_width=True, hide_index=True)
            st.info(
                "Sector Support: " + _component_sector_status +
                ". Current scoring code records Sector Support = 0 because dependable sector data is not connected."
            )
            st.caption(
                "Interpretation rule: n<10 = small sample. Compare Win Rate together with Profit Factor, "
                "Average R and Net Return; do not change score weights from this in-sample analysis alone."
            )
            _component_copy_frames = []
            if not _component_detail_df.empty:
                _tmp_component_copy = _component_detail_df.copy()
                _tmp_component_copy.insert(0, "Analysis Section", "Point-level outcomes")
                _component_copy_frames.append(_tmp_component_copy)
            if not _component_corr_df.empty:
                _tmp_component_corr_copy = _component_corr_df.copy()
                _tmp_component_corr_copy.insert(0, "Analysis Section", "Component correlation")
                _component_copy_frames.append(_tmp_component_corr_copy)
            if _component_copy_frames:
                _component_copy_df = pd.concat(
                    _component_copy_frames, ignore_index=True, sort=False
                )
                _component_copy_tsv = _component_copy_df.to_csv(index=False, sep="\t")
                st.components.v1.html(
                    "<button id='copy-smc-component-contribution' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy Component Analysis</button>"
                    "<script>const d=" + json.dumps(_component_copy_tsv) + ";const b=document.getElementById('copy-smc-component-contribution');"
                    "b.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(d);b.innerText='✓ Copied';}"
                    "catch(e){const t=document.createElement('textarea');t.value=d;document.body.appendChild(t);t.select();"
                    "const ok=document.execCommand('copy');t.remove();b.innerText=ok?'✓ Copied':'Copy failed';}"
                    "setTimeout(()=>b.innerText='📋 Copy Component Analysis',1800);});</script>",
                    height=48
                )

    _smc_run_batch = st.button(
        "🧪 Run 16-Share SMC Batch Backtest",
        type="primary",
        disabled=not (_storage.get("supabase", False) or _storage.get("r2", False))
    )
    if _smc_run_batch:
        _smc_rows = []
        _smc_trade_frames = []
        _smc_progress = st.progress(0)
        _smc_status = st.empty()
        for _smc_idx, _smc_symbol in enumerate(_smc_symbols):
            _smc_status.write(f"Loading and testing {_smc_symbol} ({_smc_idx + 1}/16)...")
            _smc_frames = []
            _smc_sources = []
            _smc_errors = []
            if _storage.get("supabase", False):
                try:
                    _smc_df = load_supabase_history(_smc_symbol)
                    if not _smc_df.empty:
                        _smc_frames.append(_smc_df)
                        _smc_sources.append("Supabase")
                except Exception as _smc_err:
                    _smc_errors.append("Supabase: " + str(_smc_err)[:120])
            if _storage.get("r2", False):
                try:
                    _smc_df = load_r2_history(_smc_symbol)
                    if not _smc_df.empty:
                        _smc_frames.append(_smc_df)
                        _smc_sources.append("Backblaze B2")
                except Exception as _smc_err:
                    _smc_errors.append("B2: " + str(_smc_err)[:120])
            if _smc_frames:
                _smc_data = pd.concat(_smc_frames, ignore_index=True)
                _smc_data["Date"] = pd.to_datetime(_smc_data["Date"], errors="coerce", utc=True)
                for _smc_col in ["Open", "High", "Low", "Close", "Volume"]:
                    _smc_data[_smc_col] = pd.to_numeric(_smc_data[_smc_col], errors="coerce")
                _smc_data = _smc_data.dropna(subset=["Date", "Open", "High", "Low", "Close", "Volume"])
                _smc_data = _smc_data.sort_values("Date").drop_duplicates("Date", keep="last").reset_index(drop=True)
            else:
                _smc_data = pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
            _smc_row = {
                "Symbol": _smc_symbol,
                "Group": "Marginal" if _smc_symbol in _smc_marginal else "Non-marginal",
                "Valid Candles": len(_smc_data),
                "Data Sources": " + ".join(_smc_sources) if _smc_sources else "None"
            }
            if len(_smc_data) < 80:
                _smc_row.update({
                    "Trades": 0, "Win Rate %": None, "Profit Factor": None,
                    "Net Return %": None, "Max Drawdown %": None, "Average R": None,
                    "Status": "Insufficient / no stored data"
                })
            else:
                try:
                    _smc_result = run_smc_backtest(_smc_data)
                    _smc_summary = _smc_result.get("summary", {})
                    _smc_trades = _smc_result.get("trades", pd.DataFrame())
                    _smc_exp_result = run_smc_backtest(_smc_data, require_ob_retest=True)
                    _smc_exp_summary = _smc_exp_result.get("summary", {})
                    _smc_exp_trades = _smc_exp_result.get("trades", pd.DataFrame())
                    _smc_row.update({
                        "Baseline Trades": int(_smc_summary.get("trade_count", len(_smc_trades))),
                        "Baseline Win Rate %": _smc_summary.get("win_rate_pct"),
                        "Baseline PF": _smc_summary.get("profit_factor"),
                        "Baseline Net Return %": _smc_summary.get("net_equity_return_pct"),
                        "Baseline Max DD %": _smc_summary.get("max_drawdown_pct"),
                        "Baseline Avg R": _smc_summary.get("average_r"),
                        "Experimental Trades": int(_smc_exp_summary.get("trade_count", len(_smc_exp_trades))),
                        "Experimental Win Rate %": _smc_exp_summary.get("win_rate_pct"),
                        "Experimental PF": _smc_exp_summary.get("profit_factor"),
                        "Experimental Net Return %": _smc_exp_summary.get("net_equity_return_pct"),
                        "Experimental Max DD %": _smc_exp_summary.get("max_drawdown_pct"),
                        "Experimental Avg R": _smc_exp_summary.get("average_r"),
                        "Status": "Completed"
                    })
                    for _model_name, _model_trades in (("Baseline", _smc_trades), ("OB Retest Experimental", _smc_exp_trades)):
                        if not _model_trades.empty:
                            _model_trades = _model_trades.copy()
                            _model_trades.insert(0, "Model", _model_name)
                            _model_trades.insert(1, "Symbol", _smc_symbol)
                            _model_trades.insert(2, "Group", _smc_row["Group"])
                            _smc_trade_frames.append(_model_trades)
                except Exception as _smc_err:
                    _smc_row.update({
                        "Trades": 0, "Win Rate %": None, "Profit Factor": None,
                        "Net Return %": None, "Max Drawdown %": None, "Average R": None,
                        "Status": "Engine error: " + str(_smc_err)[:160]
                    })
            if _smc_errors:
                _smc_row["Load Notes"] = " | ".join(_smc_errors)
            _smc_rows.append(_smc_row)
            _smc_progress.progress((_smc_idx + 1) / len(_smc_symbols))
        _smc_summary_df = pd.DataFrame(_smc_rows)
        _smc_all_trades = pd.concat(_smc_trade_frames, ignore_index=True) if _smc_trade_frames else pd.DataFrame()
        st.session_state["smc_batch_summary"] = _smc_summary_df
        st.session_state["smc_batch_trades"] = _smc_all_trades
        _smc_status.success("16-share SMC batch test finished.")
        st.dataframe(_smc_summary_df, use_container_width=True, hide_index=True)
        _summary_tsv = _smc_summary_df.to_csv(index=False, sep="\t")
        st.components.v1.html(
            "<button style='padding:7px 14px;border:1px solid #888;border-radius:7px;cursor:pointer' "
            "onclick='navigator.clipboard.writeText(" + json.dumps(_summary_tsv) + ").then(()=>this.innerText=\"Copied!\").catch(()=>this.innerText=\"Copy failed\")'>"
            "📋 Copy summary table</button>", height=42
        )
        st.download_button(
            "Download 16-share SMC summary CSV",
            _smc_summary_df.to_csv(index=False).encode("utf-8"),
            file_name="dse_16_share_smc_summary.csv",
            mime="text/csv"
        )
        # Detailed trade rows remain stored in session state for internal analysis,
        # but are intentionally hidden from the page. Show only the analysis summary.
    elif st.session_state.get("smc_batch_summary") is not None:
        st.caption("Last completed 16-share SMC batch result")
        st.dataframe(st.session_state["smc_batch_summary"], use_container_width=True, hide_index=True)
        _saved_summary_tsv = st.session_state["smc_batch_summary"].to_csv(index=False, sep="\t")
        st.components.v1.html(
            "<button style='padding:7px 14px;border:1px solid #888;border-radius:7px;cursor:pointer' "
            "onclick='navigator.clipboard.writeText(" + json.dumps(_saved_summary_tsv) + ").then(()=>this.innerText=\"Copied!\").catch(()=>this.innerText=\"Copy failed\")'>"
            "📋 Copy summary table</button>", height=42
        )
        # Keep the detailed trade dataset available internally; do not render it here.


    st.subheader("📊 Daily vs Weekly vs Monthly SMC Performance")
    st.caption(
        "একই ১৬টি শেয়ার ও একই Baseline SMC rules দিয়ে Daily, completed Weekly এবং completed Monthly candle পরীক্ষা করবে। "
        "Weekly candle বৃহস্পতিবার-শেষ এবং Monthly candle মাসশেষে সম্পূর্ণ না হলে বাদ যাবে।"
    )
    _tf_run = st.button(
        "🧭 Run Daily / Weekly / Monthly Comparison",
        disabled=not (_storage.get("supabase", False) or _storage.get("r2", False))
    )
    if _tf_run:
        from smc_backtest import resample_smc_timeframe
        _tf_rows = []
        _tf_progress = st.progress(0)
        _tf_status = st.empty()
        _tf_total = len(_smc_symbols) * 3
        _tf_done = 0
        for _tf_symbol in _smc_symbols:
            _tf_frames = []
            if _storage.get("supabase", False):
                try:
                    _tmp = load_supabase_history(_tf_symbol)
                    if not _tmp.empty:
                        _tf_frames.append(_tmp)
                except Exception:
                    pass
            if _storage.get("r2", False):
                try:
                    _tmp = load_r2_history(_tf_symbol)
                    if not _tmp.empty:
                        _tf_frames.append(_tmp)
                except Exception:
                    pass
            if _tf_frames:
                _tf_daily = pd.concat(_tf_frames, ignore_index=True)
                _tf_daily["Date"] = pd.to_datetime(_tf_daily["Date"], errors="coerce", utc=True)
                for _c in ["Open", "High", "Low", "Close", "Volume"]:
                    _tf_daily[_c] = pd.to_numeric(_tf_daily[_c], errors="coerce")
                _tf_daily = _tf_daily.dropna(subset=["Date", "Open", "High", "Low", "Close", "Volume"])
                _tf_daily = _tf_daily.sort_values("Date").drop_duplicates("Date", keep="last")
            else:
                _tf_daily = pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
            for _tf_name in ["Daily", "Weekly", "Monthly"]:
                _tf_done += 1
                _tf_status.write(f"Testing {_tf_symbol}: {_tf_name} ({_tf_done}/{_tf_total})")
                try:
                    _tf_data = resample_smc_timeframe(_tf_daily, _tf_name)
                    if len(_tf_data) < 80:
                        _tf_rows.append({
                            "Symbol": _tf_symbol, "Timeframe": _tf_name,
                            "Candles": len(_tf_data), "Trades": 0,
                            "Win Rate %": None, "Profit Factor": None,
                            "Net Return %": None, "Max Drawdown %": None,
                            "Average R": None, "Status": "Insufficient candles (<80)"
                        })
                    else:
                        _tf_result = run_smc_backtest(_tf_data)
                        _tf_sum = _tf_result.get("summary", {})
                        _tf_rows.append({
                            "Symbol": _tf_symbol, "Timeframe": _tf_name,
                            "Candles": len(_tf_data),
                            "Trades": _tf_sum.get("trade_count", 0),
                            "Win Rate %": _tf_sum.get("win_rate_pct"),
                            "Profit Factor": _tf_sum.get("profit_factor"),
                            "Net Return %": _tf_sum.get("net_equity_return_pct"),
                            "Max Drawdown %": _tf_sum.get("max_drawdown_pct"),
                            "Average R": _tf_sum.get("average_r"),
                            "Status": "Completed" if _tf_sum.get("trade_count", 0) else _tf_sum.get("warning", "No trades")
                        })
                except Exception as _tf_error:
                    _tf_rows.append({
                        "Symbol": _tf_symbol, "Timeframe": _tf_name,
                        "Candles": 0, "Trades": 0, "Win Rate %": None,
                        "Profit Factor": None, "Net Return %": None,
                        "Max Drawdown %": None, "Average R": None,
                        "Status": "Error: " + str(_tf_error)[:120]
                    })
                _tf_progress.progress(_tf_done / _tf_total)
        _tf_df = pd.DataFrame(_tf_rows)
        st.session_state["smc_timeframe_summary"] = _tf_df
        _tf_status.success("Daily / Weekly / Monthly comparison completed.")
        st.dataframe(_tf_df, use_container_width=True, hide_index=True)
        _tf_tsv = _tf_df.to_csv(index=False, sep="\t")
        st.components.v1.html(
            "<button id='copy-timeframe-current' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy analysis table</button>"
            "<script>"
            "const copyData = " + json.dumps(_tf_tsv) + ";"
            "const copyBtn = document.getElementById('copy-timeframe-current');"
            "copyBtn.addEventListener('click', async () => {"
            "try { await navigator.clipboard.writeText(copyData); copyBtn.innerText = '✓ Copied'; }"
            "catch (err) { const area=document.createElement('textarea'); area.value=copyData; document.body.appendChild(area); area.select(); const ok=document.execCommand('copy'); area.remove(); copyBtn.innerText=ok?'✓ Copied':'Copy failed'; }"
            "setTimeout(() => copyBtn.innerText='📋 Copy analysis table', 1800);"
            "});"
            "</script>", height=48
        )
    elif st.session_state.get("smc_timeframe_summary") is not None:
        st.caption("Last completed timeframe comparison")
        _tf_saved = st.session_state["smc_timeframe_summary"]
        st.dataframe(_tf_saved, use_container_width=True, hide_index=True)
        _tf_saved_tsv = _tf_saved.to_csv(index=False, sep="\t")
        st.components.v1.html(
            "<button id='copy-timeframe-saved' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy analysis table</button>"
            "<script>"
            "const copyData = " + json.dumps(_tf_saved_tsv) + ";"
            "const copyBtn = document.getElementById('copy-timeframe-saved');"
            "copyBtn.addEventListener('click', async () => {"
            "try { await navigator.clipboard.writeText(copyData); copyBtn.innerText = '✓ Copied'; }"
            "catch (err) { const area=document.createElement('textarea'); area.value=copyData; document.body.appendChild(area); area.select(); const ok=document.execCommand('copy'); area.remove(); copyBtn.innerText=ok?'✓ Copied':'Copy failed'; }"
            "setTimeout(() => copyBtn.innerText='📋 Copy analysis table', 1800);"
            "});"
            "</script>", height=48
        )


    st.subheader("🧭 Multi-Timeframe Confluence Backtest")
    st.caption(
        "Test A: Daily SMC entry + completed Weekly bullish structure. "
        "Test B: Daily entry + Weekly and Monthly bullish structure. "
        "Test C: Weekly entry + completed Monthly bullish structure. "
        "Higher-timeframe trend is mapped only from candles completed by the signal date."
    )
    _mtf_run = st.button(
        "🚦 Run 3 Multi-Timeframe Strategy Tests",
        disabled=not (_storage.get("supabase", False) or _storage.get("r2", False))
    )
    if _mtf_run:
        from smc_backtest import resample_smc_timeframe, align_causal_trend
        _mtf_rows = []
        _mtf_progress = st.progress(0)
        _mtf_status = st.empty()
        _mtf_total = len(_smc_symbols)
        for _mtf_i, _mtf_symbol in enumerate(_smc_symbols, start=1):
            _mtf_frames = []
            if _storage.get("supabase", False):
                try:
                    _mtf_tmp = load_supabase_history(_mtf_symbol)
                    if not _mtf_tmp.empty:
                        _mtf_frames.append(_mtf_tmp)
                except Exception:
                    pass
            if _storage.get("r2", False):
                try:
                    _mtf_tmp = load_r2_history(_mtf_symbol)
                    if not _mtf_tmp.empty:
                        _mtf_frames.append(_mtf_tmp)
                except Exception:
                    pass
            if _mtf_frames:
                _mtf_daily = pd.concat(_mtf_frames, ignore_index=True)
                _mtf_daily["Date"] = pd.to_datetime(_mtf_daily["Date"], errors="coerce", utc=True)
                for _mtf_col in ["Open", "High", "Low", "Close", "Volume"]:
                    _mtf_daily[_mtf_col] = pd.to_numeric(_mtf_daily[_mtf_col], errors="coerce")
                _mtf_daily = _mtf_daily.dropna(subset=["Date", "Open", "High", "Low", "Close", "Volume"])
                _mtf_daily = _mtf_daily.sort_values("Date").drop_duplicates("Date", keep="last")
            else:
                _mtf_daily = pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
            _mtf_weekly = resample_smc_timeframe(_mtf_daily, "Weekly")
            _mtf_monthly = resample_smc_timeframe(_mtf_daily, "Monthly")
            _mtf_tests = []
            if len(_mtf_daily) >= 80 and len(_mtf_weekly) >= 80:
                _mtf_tests.append(("A: Daily + Weekly", _mtf_daily,
                    align_causal_trend(_mtf_daily, _mtf_weekly)))
                if len(_mtf_monthly) >= 80:
                    _mtf_week = align_causal_trend(_mtf_daily, _mtf_weekly)
                    _mtf_month = align_causal_trend(_mtf_daily, _mtf_monthly)
                    _mtf_tests.append(("B: Daily + Weekly + Monthly", _mtf_daily,
                        _mtf_week & _mtf_month))
            if len(_mtf_weekly) >= 80 and len(_mtf_monthly) >= 80:
                _mtf_tests.append(("C: Weekly + Monthly", _mtf_weekly,
                    align_causal_trend(_mtf_weekly, _mtf_monthly)))
            for _mtf_name, _mtf_data, _mtf_mask in _mtf_tests:
                try:
                    _mtf_result = run_smc_backtest(_mtf_data, entry_allowed=_mtf_mask)
                    _mtf_sum = _mtf_result.get("summary", {})
                    _mtf_rows.append({
                        "Symbol": _mtf_symbol, "Strategy": _mtf_name,
                        "Candles": len(_mtf_data),
                        "Trades": _mtf_sum.get("trade_count", 0),
                        "Win Rate %": _mtf_sum.get("win_rate_pct"),
                        "Profit Factor": _mtf_sum.get("profit_factor"),
                        "Net Return %": _mtf_sum.get("net_equity_return_pct"),
                        "Max Drawdown %": _mtf_sum.get("max_drawdown_pct"),
                        "Average R": _mtf_sum.get("average_r"),
                        "Status": "Completed" if _mtf_sum.get("trade_count", 0) else _mtf_sum.get("warning", "No trades")
                    })
                except Exception as _mtf_error:
                    _mtf_rows.append({
                        "Symbol": _mtf_symbol, "Strategy": _mtf_name,
                        "Candles": len(_mtf_data), "Trades": 0,
                        "Win Rate %": None, "Profit Factor": None,
                        "Net Return %": None, "Max Drawdown %": None,
                        "Average R": None, "Status": "Error: " + str(_mtf_error)[:120]
                    })
            _mtf_status.write(f"Testing {_mtf_symbol} ({_mtf_i}/{_mtf_total})")
            _mtf_progress.progress(_mtf_i / max(1, _mtf_total))
        _mtf_df = pd.DataFrame(_mtf_rows)
        st.session_state["smc_mtf_summary"] = _mtf_df
        _mtf_status.success("Multi-timeframe strategy tests completed.")
        if not _mtf_df.empty:
            st.dataframe(_mtf_df, use_container_width=True, hide_index=True)
            _mtf_tsv = _mtf_df.to_csv(index=False, sep="\t")
            st.components.v1.html(
                "<button id='copy-mtf-current' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy analysis table</button>"
                "<script>const d=" + json.dumps(_mtf_tsv) + ";const b=document.getElementById('copy-mtf-current');"
                "b.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(d);b.innerText='✓ Copied';}"
                "catch(e){const t=document.createElement('textarea');t.value=d;document.body.appendChild(t);t.select();"
                "const ok=document.execCommand('copy');t.remove();b.innerText=ok?'✓ Copied':'Copy failed';}"
                "setTimeout(()=>b.innerText='📋 Copy analysis table',1800);});</script>", height=48
            )
        else:
            st.warning("No strategy rows were produced. Check historical data availability.")
    elif st.session_state.get("smc_mtf_summary") is not None:
        st.caption("Last completed multi-timeframe strategy result")
        _mtf_saved = st.session_state["smc_mtf_summary"]
        st.dataframe(_mtf_saved, use_container_width=True, hide_index=True)
        _mtf_saved_tsv = _mtf_saved.to_csv(index=False, sep="\t")
        st.components.v1.html(
            "<button id='copy-mtf-saved' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy analysis table</button>"
            "<script>const d=" + json.dumps(_mtf_saved_tsv) + ";const b=document.getElementById('copy-mtf-saved');"
            "b.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(d);b.innerText='✓ Copied';}"
            "catch(e){const t=document.createElement('textarea');t.value=d;document.body.appendChild(t);t.select();"
            "const ok=document.execCommand('copy');t.remove();b.innerText=ok?'✓ Copied':'Copy failed';}"
            "setTimeout(()=>b.innerText='📋 Copy analysis table',1800);});</script>", height=48
        )

    st.subheader("🧪 Walk-Forward / Out-of-Sample Validation")
    st.caption(
        "Chronological 70% development / 30% unseen test split. Rules stay fixed; "
        "only the final 30% is used for out-of-sample reporting. Trades crossing the split are excluded from both periods. "
        "This is a first validation pass, not proof of future profitability."
    )
    _wf_run = st.button(
        "🔬 Run Walk-Forward Validation (16 Shares)",
        disabled=not (_storage.get("supabase", False) or _storage.get("r2", False))
    )
    if _wf_run:
        from smc_backtest import resample_smc_timeframe, align_causal_trend, summarize_smc_trade_slice, audit_ohlcv_integrity, audit_backtest_execution
        _wf_rows = []
        _wf_data_audit_rows = []
        _wf_progress = st.progress(0)
        _wf_status = st.empty()
        _wf_total = len(_smc_symbols)
        for _wf_i, _wf_symbol in enumerate(_smc_symbols, start=1):
            _wf_frames = []
            if _storage.get("supabase", False):
                try:
                    _wf_part = load_supabase_history(_wf_symbol)
                    if not _wf_part.empty:
                        _wf_frames.append(_wf_part)
                except Exception:
                    pass
            if _storage.get("r2", False):
                try:
                    _wf_part = load_r2_history(_wf_symbol)
                    if not _wf_part.empty:
                        _wf_frames.append(_wf_part)
                except Exception:
                    pass
            if _wf_frames:
                _wf_daily = pd.concat(_wf_frames, ignore_index=True)
                _wf_raw_audit = audit_ohlcv_integrity(_wf_daily)
                _wf_data_audit_rows.append({"Symbol": _wf_symbol, **_wf_raw_audit})
                _wf_daily["Date"] = pd.to_datetime(_wf_daily["Date"], errors="coerce", utc=True)
                for _wf_col in ["Open", "High", "Low", "Close", "Volume"]:
                    _wf_daily[_wf_col] = pd.to_numeric(_wf_daily[_wf_col], errors="coerce")
                _wf_daily = _wf_daily.dropna(subset=["Date", "Open", "High", "Low", "Close", "Volume"])
                _wf_daily = _wf_daily.sort_values("Date").drop_duplicates("Date", keep="last").reset_index(drop=True)
            else:
                _wf_daily = pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])
            # Apply only verified suspension/corporate-action metadata to the analysis copy.
            _wf_adjustment_warning = None
            if not _wf_daily.empty:
                _wf_daily, _wf_metadata_audit, _wf_adjustment_warning = apply_verified_data_rules(_wf_daily, _wf_symbol)
            _wf_weekly = resample_smc_timeframe(_wf_daily, "Weekly")
            _wf_monthly = resample_smc_timeframe(_wf_daily, "Monthly")
            _wf_cases = []
            if len(_wf_daily) >= 80 and len(_wf_weekly) >= 80:
                _wf_cases.append(("A: Daily + Weekly", _wf_daily,
                    align_causal_trend(_wf_daily, _wf_weekly)))
                if len(_wf_monthly) >= 80:
                    _wf_cases.append(("B: Daily + Weekly + Monthly", _wf_daily,
                        align_causal_trend(_wf_daily, _wf_weekly) & align_causal_trend(_wf_daily, _wf_monthly)))
            if len(_wf_weekly) >= 80 and len(_wf_monthly) >= 80:
                _wf_cases.append(("C: Weekly + Monthly", _wf_weekly,
                    align_causal_trend(_wf_weekly, _wf_monthly)))
            for _wf_name, _wf_frame, _wf_mask in _wf_cases:
                if len(_wf_frame) < 100:
                    _wf_rows.append({"Symbol": _wf_symbol, "Strategy": _wf_name,
                        "Fold": "N/A", "Train Trades": 0, "OOS Trades": 0,
                        "Status": "Insufficient split history"})
                    continue
                try:
                    # Expanding-window validation: independently re-run the engine
                    # using only candles available through each OOS fold end.
                    for _wf_fold_no, _wf_start_pct in enumerate((0.50, 0.60, 0.70, 0.80, 0.90), start=1):
                        _wf_start_i = min(int(len(_wf_frame) * _wf_start_pct), len(_wf_frame) - 1)
                        _wf_end_i = min(int(len(_wf_frame) * (_wf_start_pct + 0.10)), len(_wf_frame))
                        if _wf_end_i <= _wf_start_i:
                            continue
                        _wf_fold_start = pd.to_datetime(_wf_frame["Date"].iloc[_wf_start_i], utc=True)
                        _wf_fold_end = (pd.to_datetime(_wf_frame["Date"].iloc[_wf_end_i], utc=True)
                                        if _wf_end_i < len(_wf_frame) else
                                        pd.to_datetime(_wf_frame["Date"].iloc[-1], utc=True) + pd.Timedelta(days=1))
                        _wf_prefix = _wf_frame.iloc[:_wf_end_i].reset_index(drop=True)
                        _wf_prefix_mask = _wf_mask[:_wf_end_i]
                        _wf_result = run_smc_backtest(_wf_prefix, entry_allowed=_wf_prefix_mask)
                        _wf_trades = _wf_result.get("trades", pd.DataFrame()).copy()
                        if not _wf_trades.empty:
                            for _wf_date_col in ["Signal Date", "Entry Date", "Exit Date"]:
                                _wf_trades[_wf_date_col] = pd.to_datetime(_wf_trades[_wf_date_col], utc=True)
                            _wf_train = _wf_trades.loc[_wf_trades["Exit Date"] < _wf_fold_start]
                            # Keep only trades signalled and fully exited inside this OOS window.
                            _wf_oos = _wf_trades.loc[
                                (_wf_trades["Signal Date"] >= _wf_fold_start) &
                                (_wf_trades["Signal Date"] < _wf_fold_end) &
                                (_wf_trades["Exit Date"] < _wf_fold_end) &
                                (_wf_trades["Exit Reason"] != "Max holding / end of data")
                            ]
                            _wf_boundary = int((
                                (_wf_trades["Signal Date"] >= _wf_fold_start) &
                                (_wf_trades["Signal Date"] < _wf_fold_end) &
                                ~_wf_trades.index.isin(_wf_oos.index)
                            ).sum())
                        else:
                            _wf_train = _wf_trades
                            _wf_oos = _wf_trades
                            _wf_boundary = 0
                        _wf_execution_audit = audit_backtest_execution(_wf_prefix, _wf_trades)
                        _wf_train_metrics = summarize_smc_trade_slice(_wf_train)
                        _wf_oos_metrics = summarize_smc_trade_slice(_wf_oos)
                        _wf_rows.append({
                            "Symbol": _wf_symbol, "Strategy": _wf_name,
                            "Fold": f"WF-{_wf_fold_no}",
                            "Train Through": (_wf_fold_start - pd.Timedelta(days=1)).date().isoformat(),
                            "OOS Start": _wf_fold_start.date().isoformat(),
                            "OOS End": (_wf_fold_end - pd.Timedelta(days=1)).date().isoformat(),
                            "Train Trades": _wf_train_metrics["Trades"],
                            "Train Win Rate %": _wf_train_metrics["Win Rate %"],
                            "Train PF": _wf_train_metrics["Profit Factor"],
                            "Train Return %": _wf_train_metrics["Net Return %"],
                            "OOS Trades": _wf_oos_metrics["Trades"],
                            "OOS Win Rate %": _wf_oos_metrics["Win Rate %"],
                            "OOS PF": _wf_oos_metrics["Profit Factor"],
                            "OOS Return %": _wf_oos_metrics["Net Return %"],
                            "OOS Max DD %": _wf_oos_metrics["Max Drawdown %"],
                            "OOS Average R": _wf_oos_metrics["Average R"],
                            "Boundary Excluded": int(_wf_boundary),
                            "Execution Audit": _wf_execution_audit.get("Integrity Status", "N/A"),
                            "Entry Timing Errors": _wf_execution_audit.get("Entry Timing Errors", 0),
                            "Entry Price Errors": _wf_execution_audit.get("Entry Price Errors", 0),
                            "Invalid Risk Levels": _wf_execution_audit.get("Invalid Risk Levels", 0),
                            "Date Order Errors": _wf_execution_audit.get("Date Order Errors", 0),
                            "Overlapping Trades": _wf_execution_audit.get("Overlapping Trades", 0),
                            "Status": "Completed"
                        })
                except Exception as _wf_error:
                    _wf_rows.append({"Symbol": _wf_symbol, "Strategy": _wf_name,
                        "Fold": "Error", "Train Trades": 0, "OOS Trades": 0,
                        "Status": "Error: " + str(_wf_error)[:120]})
            _wf_status.write(f"Validating {_wf_symbol} ({_wf_i}/{_wf_total})")
            _wf_progress.progress(_wf_i / max(1, _wf_total))
        _wf_df = pd.DataFrame(_wf_rows)
        _wf_data_audit_df = pd.DataFrame(_wf_data_audit_rows)
        st.session_state["smc_walk_forward_summary"] = _wf_df
        if not _wf_data_audit_df.empty:
            st.subheader("Walk-Forward Input Data Integrity")
            st.dataframe(_wf_data_audit_df, use_container_width=True, hide_index=True)
            st.caption("Conflicting duplicate dates are counted before deduplication. Verified metadata adjustments are applied to the analysis copy; raw archives remain unchanged.")
        _wf_status.success("Walk-forward validation completed.")
        if not _wf_df.empty:
            st.dataframe(_wf_df, use_container_width=True, hide_index=True)
            _wf_tsv = _wf_df.to_csv(index=False, sep="\t")
            st.components.v1.html(
                "<button id='copy-wf-current' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy validation table</button>"
                "<script>const d=" + json.dumps(_wf_tsv) + ";const b=document.getElementById('copy-wf-current');"
                "b.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(d);b.innerText='✓ Copied';}"
                "catch(e){const t=document.createElement('textarea');t.value=d;document.body.appendChild(t);t.select();"
                "const ok=document.execCommand('copy');t.remove();b.innerText=ok?'✓ Copied':'Copy failed';}"
                "setTimeout(()=>b.innerText='📋 Copy validation table',1800);});</script>", height=48
            )
    elif st.session_state.get("smc_walk_forward_summary") is not None:
        st.caption("Last completed walk-forward validation")
        _wf_saved = st.session_state["smc_walk_forward_summary"]
        st.dataframe(_wf_saved, use_container_width=True, hide_index=True)
        _wf_saved_tsv = _wf_saved.to_csv(index=False, sep="\t")
        st.components.v1.html(
            "<button id='copy-wf-saved' style='padding:8px 15px;border:1px solid #888;border-radius:7px;cursor:pointer;background:#fff;color:#222;font-size:14px'>📋 Copy validation table</button>"
            "<script>const d=" + json.dumps(_wf_saved_tsv) + ";const b=document.getElementById('copy-wf-saved');"
            "b.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(d);b.innerText='✓ Copied';}"
            "catch(e){const t=document.createElement('textarea');t.value=d;document.body.appendChild(t);t.select();"
            "const ok=document.execCommand('copy');t.remove();b.innerText=ok?'✓ Copied':'Copy failed';}"
            "setTimeout(()=>b.innerText='📋 Copy validation table',1800);});</script>", height=48
        )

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
