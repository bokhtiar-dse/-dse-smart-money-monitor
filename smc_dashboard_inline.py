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

from storage import (storage_status, get_priority_symbols, set_priority_symbols, load_r2_history, save_r2_history, load_supabase_history, get_share_universe, upsert_share_universe, set_share_status, get_supabase_storage_stats, get_symbols_with_history)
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
from smc_luxalgo_engine import EngineConfig, run_luxalgo_smc_engine
from smc_core import identify_supply_demand_zones
from smc_bos_choch_head_to_head import run_bos_choch_head_to_head

BANGLADESH_TZ = timezone(timedelta(hours=6))
DEFAULT_SYMBOL = "SQURPHARMA"
STOCKNOW_BASE_URL = "https://stocknow.com.bd/api/v1/instruments"
REQUEST_TIMEOUT = 25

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



def detect_swing_points(
    df,
    left=5,
    right=5,
    structure_type="External"

def detect_provisional_swings(
    df,
    left=5,
    structure_type="External"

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



def detect_displacement(
    df,
    index,
    multiplier=1.5,
    atr_period=14

def detect_structure_breaks(
    df,
    swings,
    break_method="Close",
    structure_type="External",
    displacement_multiplier=1.5,
    require_displacement=False

@st.cache_data(show_spinner=False)
def run_market_structure_engine(
    df,
    external_left=5,
    external_right=5,
    internal_left=2,
    internal_right=2,
    break_method="Close",
    displacement_multiplier=1.5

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



def detect_order_blocks(
    df,
    structure_events,
    lookback=10,
    zone_method="Full Candle"

def update_order_block_status(
    df,
    order_blocks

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




def detect_fair_value_gaps(
    df,
    minimum_gap_percent=0.0

def update_fvg_status(
    df,
    fvgs

def detect_equal_highs_lows(
    swings,
    tolerance_percent=0.15

def detect_liquidity_pools(
    swings,
    tolerance_percent=0.15

def detect_liquidity_sweeps(
    df,
    liquidity_pools

def calculate_premium_discount(
    df,
    swings

def build_displacement_history(
    df,
    multiplier=1.5,
    atr_period=14

@st.cache_data(show_spinner=False)
def run_advanced_smc_engine(
    df,
    structure_result,
    ob_lookback=10,
    ob_zone_method="Full Candle",
    fvg_minimum_percent=0.0,
    equal_tolerance=0.15,
    displacement_multiplier=1.5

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



def calculate_smc_confluence(
    structure_result,
    advanced_result,
    current_price,
    mtf_results=None,
    data=None

def build_smc_event_history(
    symbol,
    structure_result,
    advanced_result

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



def render_inline_smc_dashboard(symbol):
    """Render the selected share's complete SMC dashboard inside the calling page."""
    symbol = str(symbol).strip().upper()
    try:
        storage = storage_status()
    except Exception as storage_error:
        st.error(f"Cloud storage status check failed: {storage_error}")
        return
    if not storage.get("supabase"):
        st.error("Supabase connection পাওয়া যায়নি। Historical Data সরাসরি Supabase থেকে Load করা সম্ভব হয়নি।")
        return
    try:
        with st.spinner(f"{symbol}: Supabase Historical Data Load হচ্ছে..."):
            stored_history = load_supabase_history(symbol)
        if stored_history is None or stored_history.empty:
            st.error(f"{symbol}: Supabase-এ Historical OHLCV Data পাওয়া যায়নি।")
            return
        stored_history = stored_history.copy()
        if "Date" not in stored_history.columns:
            st.error("Supabase Data-তে Date column নেই; SMC Analysis বন্ধ রাখা হয়েছে।")
            return
        stored_history["Date"] = pd.to_datetime(stored_history["Date"], utc=True, errors="coerce")
        stored_history = stored_history.sort_values("Date").reset_index(drop=True)
        valid_history, invalid_candles, separation_error = separate_invalid_ohlc_candles(stored_history)
        if separation_error:
            st.error(f"Historical Data validation failed: {separation_error}")
            return
        if valid_history.empty:
            st.error("কোনো structurally valid OHLCV candle পাওয়া যায়নি।")
            return
        analysis_history, data_audit, data_warning = apply_verified_data_rules(valid_history, symbol)
        if data_warning:
            st.warning(data_warning)
        is_valid, validation_message = validate_ohlcv_data(analysis_history)
        if not is_valid:
            st.error(f"Analysis Data validation failed: {validation_message}")
            return
        if len(analysis_history) < 60:
            st.warning(f"এই Share-এ মাত্র {len(analysis_history)}টি valid candle আছে; SMC Analysis-এর ফল সীমিত হতে পারে.")
        st.success(
            f"Supabase থেকে {len(analysis_history):,} valid candles Load হয়েছে | "
            f"Source rows: {len(stored_history):,} | Invalid excluded: {len(invalid_candles):,}"
        )
        st.caption(
            f"Date range: {analysis_history['Date'].min().date()} to "
            f"{analysis_history['Date'].max().date()}"
        )
        if not invalid_candles.empty:
            with st.expander("Excluded invalid source candles", expanded=False):
                st.dataframe(invalid_candles, use_container_width=True, hide_index=True)
        st.session_state.selected_symbol = symbol
        engine_history = analysis_history.copy()
        engine_history["Date"] = (
            pd.to_datetime(engine_history["Date"], errors="coerce", utc=True)
            .dt.tz_localize(None)
        )
        run_final_smc_dashboard(engine_history, symbol)
    except Exception as analysis_error:
        st.error(f"{symbol}: Complete SMC Analysis চালানো যায়নি — {analysis_error}")
