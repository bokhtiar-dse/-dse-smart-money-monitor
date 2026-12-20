import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go

from plotly.subplots import make_subplots
from datetime import datetime, date, timedelta, timezone


# ==========================================
# DSE SMART MONEY MONITOR - VERSION 3.0
# ==========================================

st.set_page_config(
    page_title="DSE Smart Money Monitor",
    page_icon="📈",
    layout="wide"
)

st.title("📈 DSE Smart Money Monitor")
st.caption("Bangladesh Stock Market Analysis | Candlestick | Smart Money Concepts")

st.divider()


# ==========================================
# SESSION STATE
# ==========================================

if "daily_history" not in st.session_state:
    st.session_state.daily_history = None

if "chart_reset_counter" not in st.session_state:
    st.session_state.chart_reset_counter = 0


# ==========================================
# DSE MARKET OVERVIEW
# ==========================================

st.header("🇧🇩 DSE Market Overview")

try:
    from bdshare import get_market_info

    market_info = get_market_info()

    if market_info is not None:
        st.dataframe(
            market_info,
            use_container_width=True
        )
    else:
        st.warning("DSE market information is not available.")

except Exception as e:
    st.warning(f"Market overview unavailable: {e}")


st.divider()


# ==========================================
# LATEST SHARE PRICE
# ==========================================

st.header("📊 Latest Share Prices")

try:
    from bdshare import get_basic_stock_info

    latest_prices = get_basic_stock_info()

    if latest_prices is not None:
        st.dataframe(
            latest_prices,
            use_container_width=True,
            height=400
        )
    else:
        st.info("Latest share price data is unavailable.")

except Exception as e:
    st.info(f"Latest share prices unavailable: {e}")


st.divider()
# ==========================================
# STOCKNOW HISTORICAL DATA
# ==========================================

@st.cache_data(ttl=900)
def fetch_stocknow_history(
    symbol="SQURPHARMA",
    batch_size=400,
    max_batches=50
):
    """
    Fetch daily historical OHLCV data from StockNow.
    """

    all_rows = []

    url = (
        f"https://stocknow.com.bd/api/v1/"
        f"instruments/{symbol}/history"
    )

    for batch in range(max_batches):

        params = {
            "data2": "true",
            "resolution": "1D",
            "skip": batch * batch_size
        }

        try:
            response = requests.get(
                url,
                params=params,
                timeout=30,
                headers={
                    "User-Agent": "Mozilla/5.0"
                }
            )

            response.raise_for_status()
            result = response.json()

        except Exception:
            break

        if not result:
            break

        # Handle dictionary response
        if isinstance(result, dict):

            if "data" in result:
                result = result["data"]

            elif "result" in result:
                result = result["result"]

            else:
                break

        # Handle column-based response
        if isinstance(result, dict):

            try:
                df_temp = pd.DataFrame(result)

                if df_temp.empty:
                    break

                all_rows.extend(
                    df_temp.to_dict("records")
                )

            except Exception:
                break

        # Handle row-based response
        elif isinstance(result, list):

            if len(result) == 0:
                break

            for row in result:

                if isinstance(row, dict):
                    all_rows.append(row)

                elif isinstance(row, (list, tuple)) and len(row) >= 6:

                    all_rows.append({
                        "open": row[0],
                        "high": row[1],
                        "low": row[2],
                        "close": row[3],
                        "volume": row[4],
                        "time": row[5]
                    })

        else:
            break

        if len(result) < batch_size:
            break

    if not all_rows:
        return pd.DataFrame()

    df = pd.DataFrame(all_rows)

    # --------------------------------------
    # Identify column names
    # --------------------------------------

    column_map = {}

    for col in df.columns:

        name = str(col).lower()

        if name in ["open", "o"]:
            column_map[col] = "Open"

        elif name in ["high", "h"]:
            column_map[col] = "High"

        elif name in ["low", "l"]:
            column_map[col] = "Low"

        elif name in ["close", "c"]:
            column_map[col] = "Close"

        elif name in ["volume", "vol", "v"]:
            column_map[col] = "Volume"

        elif name in ["time", "timestamp", "date", "datetime"]:
            column_map[col] = "Date"

    df = df.rename(columns=column_map)

    required = [
        "Open",
        "High",
        "Low",
        "Close",
        "Volume",
        "Date"
    ]

    if not all(col in df.columns for col in required):
        return pd.DataFrame()

    # --------------------------------------
    # Convert data types
    # --------------------------------------

    for col in ["Open", "High", "Low", "Close", "Volume"]:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # Convert timestamp
    if pd.api.types.is_numeric_dtype(df["Date"]):

        sample = df["Date"].dropna()

        if not sample.empty and sample.iloc[0] > 100000000000:
            df["Date"] = pd.to_datetime(
                df["Date"],
                unit="ms",
                errors="coerce",
                utc=True
            )

        else:
            df["Date"] = pd.to_datetime(
                df["Date"],
                unit="s",
                errors="coerce",
                utc=True
            )

    else:
        df["Date"] = pd.to_datetime(
            df["Date"],
            errors="coerce"
        )

    # --------------------------------------
    # Clean and sort
    # --------------------------------------

    df = df.dropna(subset=required)

    df = df[
        (df["High"] >= df["Low"]) &
        (df["Open"] > 0) &
        (df["Close"] > 0)
    ]

    df = df.drop_duplicates(
        subset=["Date"]
    )

    df = df.sort_values("Date")

    df = df.reset_index(drop=True)

    return df
    # ==========================================
# CANDLE TIMEFRAME CONVERSION
# ==========================================

def make_timeframe_data(
    daily_data,
    timeframe="Daily",
    custom_days=5
):

    if daily_data is None or daily_data.empty:
        return pd.DataFrame()

    df = daily_data.copy()

    df["Date"] = pd.to_datetime(df["Date"])

    df = df.set_index("Date")

    df = df.sort_index()

    # Daily candles
    if timeframe == "Daily":
        return df.reset_index()

    # Select resampling rule
    if timeframe == "Weekly":
        rule = "W-FRI"

    elif timeframe == "Monthly":
        rule = "M"

    else:
        rule = f"{custom_days}D"

    # Aggregate OHLCV correctly
    result = df.resample(
        rule,
        label="right",
        closed="right"
    ).agg({
        "Open": "first",
        "High": "max",
        "Low": "min",
        "Close": "last",
        "Volume": "sum"
    })

    result = result.dropna(
        subset=["Open", "High", "Low", "Close"]
    )

    return result.reset_index()


# ==========================================
# CHART DATE RANGE FILTER
# ==========================================

def apply_chart_range(
    data,
    range_option,
    start_date=None,
    end_date=None
):

    if data is None or data.empty:
        return pd.DataFrame()

    df = data.copy()

    df["Date"] = pd.to_datetime(df["Date"])

    latest_date = df["Date"].max()

    if range_option == "Lifetime":
        return df

    if range_option == "1M":
        cutoff = latest_date - pd.DateOffset(months=1)

    elif range_option == "3M":
        cutoff = latest_date - pd.DateOffset(months=3)

    elif range_option == "6M":
        cutoff = latest_date - pd.DateOffset(months=6)

    elif range_option == "1Y":
        cutoff = latest_date - pd.DateOffset(years=1)

    elif range_option == "Custom":

        if start_date is None or end_date is None:
            return df

        start = pd.Timestamp(start_date)

        end = pd.Timestamp(end_date) + pd.Timedelta(days=1)

        return df[
            (df["Date"] >= start) &
            (df["Date"] < end)
        ]

    else:
        return df

    return df[
        df["Date"] >= cutoff
    ].reset_index(drop=True)
    # ==========================================
# SMART MONEY CONCEPTS
# BOS & CHoCH DETECTION
# ==========================================

def detect_market_structure(data, swing_length=3):

    if data is None or len(data) < (swing_length * 2 + 1):
        return pd.DataFrame()

    df = data.copy().reset_index(drop=True)

    df["Swing_High"] = False
    df["Swing_Low"] = False

    events = []

    # --------------------------------------
    # Identify swing highs and swing lows
    # --------------------------------------

    for i in range(swing_length, len(df) - swing_length):

        high_window = df["High"].iloc[
            i - swing_length:i + swing_length + 1
        ]

        low_window = df["Low"].iloc[
            i - swing_length:i + swing_length + 1
        ]

        if df["High"].iloc[i] == high_window.max():
            df.loc[i, "Swing_High"] = True

        if df["Low"].iloc[i] == low_window.min():
            df.loc[i, "Swing_Low"] = True

    # --------------------------------------
    # Detect BOS and CHoCH
    # --------------------------------------

    previous_high = None
    previous_low = None

    market_trend = "Neutral"

    broken_highs = set()
    broken_lows = set()

    for i in range(len(df)):

        current_close = df["Close"].iloc[i]

        # Save confirmed swing levels
        if df["Swing_High"].iloc[i]:
            previous_high = (
                df["High"].iloc[i],
                i
            )

        if df["Swing_Low"].iloc[i]:
            previous_low = (
                df["Low"].iloc[i],
                i
            )

        # Bullish structure break
        if previous_high is not None:

            level, swing_index = previous_high

            if (
                i > swing_index and
                i not in broken_highs and
                current_close > level
            ):

                if market_trend == "Bearish":
                    event = "Bullish CHoCH"
                else:
                    event = "Bullish BOS"

                events.append({
                    "Date": df["Date"].iloc[i],
                    "Price": current_close,
                    "Level": level,
                    "Type": event,
                    "Direction": "Bullish"
                })

                market_trend = "Bullish"

                broken_highs.add(i)

        # Bearish structure break
        if previous_low is not None:

            level, swing_index = previous_low

            if (
                i > swing_index and
                i not in broken_lows and
                current_close < level
            ):

                if market_trend == "Bullish":
                    event = "Bearish CHoCH"
                else:
                    event = "Bearish BOS"

                events.append({
                    "Date": df["Date"].iloc[i],
                    "Price": current_close,
                    "Level": level,
                    "Type": event,
                    "Direction": "Bearish"
                })

                market_trend = "Bearish"

                broken_lows.add(i)

    return pd.DataFrame(events)
    # ==========================================
# MAIN CHART INTERFACE
# ==========================================

st.header("📈 Individual Share Analysis")

symbol = st.text_input(
    "Enter DSE Share Symbol",
    value="SQURPHARMA"
).strip().upper()

if st.button("🔄 Load Historical Data", type="primary"):

    with st.spinner("Loading historical data from StockNow..."):

        history = fetch_stocknow_history(symbol)

        if history is not None and not history.empty:

            st.session_state.daily_history = history
            st.session_state.loaded_symbol = symbol

            st.success(
                f"{symbol} historical data loaded successfully."
            )

        else:
            st.error(
                "Historical data could not be loaded. "
                "Please check the symbol or try again."
            )


# ==========================================
# DISPLAY CHART
# ==========================================

if (
    st.session_state.daily_history is not None
    and not st.session_state.daily_history.empty
):

    daily_data = st.session_state.daily_history.copy()

    loaded_symbol = st.session_state.get(
        "loaded_symbol",
        symbol
    )

    st.subheader(f"📊 {loaded_symbol} Chart")

    # --------------------------------------
    # TIMEFRAME AND RANGE CONTROLS
    # --------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        timeframe = st.selectbox(
            "Candle Timeframe",
            [
                "Daily",
                "Weekly",
                "Monthly",
                "Custom"
            ]
        )

    with col2:

        range_option = st.selectbox(
            "Chart Range",
            [
                "1M",
                "3M",
                "6M",
                "1Y",
                "Lifetime",
                "Custom"
            ],
            index=3
        )

    with col3:

        custom_days = st.number_input(
            "Custom Candle Interval (Days)",
            min_value=2,
            max_value=365,
            value=5,
            step=1,
            disabled=(timeframe != "Custom")
        )

    # --------------------------------------
    # CUSTOM DATE RANGE
    # --------------------------------------

    start_date = None
    end_date = None

    if range_option == "Custom":

        date_col1, date_col2 = st.columns(2)

        minimum_date = daily_data["Date"].min().date()
        maximum_date = daily_data["Date"].max().date()

        with date_col1:

            start_date = st.date_input(
                "Start Date",
                value=minimum_date,
                min_value=minimum_date,
                max_value=maximum_date
            )

        with date_col2:

            end_date = st.date_input(
                "End Date",
                value=maximum_date,
                min_value=minimum_date,
                max_value=maximum_date
            )

        if start_date > end_date:
            st.error("Start Date cannot be later than End Date.")
            st.stop()

    # --------------------------------------
    # PREPARE TIMEFRAME DATA
    # --------------------------------------

    chart_data = make_timeframe_data(
        daily_data,
        timeframe=timeframe,
        custom_days=int(custom_days)
    )

    chart_data = apply_chart_range(
        chart_data,
        range_option,
        start_date,
        end_date
    )

    if chart_data.empty:

        st.warning("No chart data available for this selection.")

    else:

        # ----------------------------------
        # CHART CONTROL BUTTONS
        # ----------------------------------

        zoom_col1, zoom_col2, zoom_col3 = st.columns(3)

        with zoom_col1:

            if st.button("🔍 Zoom In"):
                st.session_state.zoom_level = (
                    st.session_state.get("zoom_level", 1) + 1
                )

        with zoom_col2:

            if st.button("🔎 Zoom Out"):
                st.session_state.zoom_level = max(
                    1,
                    st.session_state.get("zoom_level", 1) - 1
                )

        with zoom_col3:

            if st.button("⛶ Auto Fit / Reset Zoom"):

                st.session_state.chart_reset_counter += 1
                st.session_state.zoom_level = 1

        # ----------------------------------
        # CALCULATE INITIAL VISIBLE CANDLES
        # ----------------------------------

        zoom_level = st.session_state.get(
            "zoom_level",
            1
        )

        total_candles = len(chart_data)

        visible_candles = max(
            10,
            int(total_candles / zoom_level)
        )

        visible_candles = min(
            visible_candles,
            total_candles
        )

        # ----------------------------------
        # SMC ANALYSIS
        # ----------------------------------

        events_df = detect_market_structure(
            chart_data,
            swing_length=3
        )

        # ----------------------------------
        # CREATE CANDLESTICK + VOLUME CHART
        # ----------------------------------

        fig = make_subplots(
            rows=2,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.04,
            row_heights=[0.75, 0.25]
        )

        # Candlestick
        fig.add_trace(
            go.Candlestick(
                x=chart_data["Date"],
                open=chart_data["Open"],
                high=chart_data["High"],
                low=chart_data["Low"],
                close=chart_data["Close"],
                name="Price",
                increasing_line_color="#16A34A",
                decreasing_line_color="#DC2626"
            ),
            row=1,
            col=1
        )

        # Volume
        fig.add_trace(
            go.Bar(
                x=chart_data["Date"],
                y=chart_data["Volume"],
                name="Volume",
                marker_color="#64748B",
                opacity=0.65
            ),
            row=2,
            col=1
        )

        # ----------------------------------
        # BOS / CHoCH MARKERS
        # ----------------------------------

        if events_df is not None and not events_df.empty:

            bullish = events_df[
                events_df["Direction"] == "Bullish"
            ]

            bearish = events_df[
                events_df["Direction"] == "Bearish"
            ]

            if not bullish.empty:

                fig.add_trace(
                    go.Scatter(
                        x=bullish["Date"],
                        y=bullish["Price"],
                        mode="markers+text",
                        name="Bullish BOS / CHoCH",
                        text=bullish["Type"],
                        textposition="top center",
                        marker=dict(
                            symbol="triangle-up",
                            size=11,
                            color="#16A34A"
                        )
                    ),
                    row=1,
                    col=1
                )

            if not bearish.empty:

                fig.add_trace(
                    go.Scatter(
                        x=bearish["Date"],
                        y=bearish["Price"],
                        mode="markers+text",
                        name="Bearish BOS / CHoCH",
                        text=bearish["Type"],
                        textposition="bottom center",
                        marker=dict(
                            symbol="triangle-down",
                            size=11,
                            color="#DC2626"
                        )
                    ),
                    row=1,
                    col=1
                )

        # ----------------------------------
        # DYNAMIC DATE LABELS
        # ----------------------------------

        tick_formats = [
            dict(
                dtickrange=[None, 86400000 * 2],
                value="%-d"
            ),
            dict(
                dtickrange=[
                    86400000 * 2,
                    86400000 * 32
                ],
                value="%-d %b"
            ),
            dict(
                dtickrange=[
                    86400000 * 32,
                    86400000 * 370
                ],
                value="%b %Y"
            ),
            dict(
                dtickrange=[
                    86400000 * 370,
                    None
                ],
                value="%Y"
            )
        ]

        # ----------------------------------
        # CHART LAYOUT
        # ----------------------------------

        chart_key = (
            f"{loaded_symbol}_"
            f"{timeframe}_"
            f"{range_option}_"
            f"{st.session_state.chart_reset_counter}"
        )

        fig.update_layout(
            height=750,
            template="plotly_white",
            title=f"{loaded_symbol} | {timeframe} Candlestick Chart",
            xaxis_rangeslider_visible=False,
            dragmode="pan",
            hovermode="x unified",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0
            ),
            margin=dict(
                l=40,
                r=30,
                t=80,
                b=40
            ),
            uirevision=chart_key
        )

        fig.update_xaxes(
            type="date",
            tickformatstops=tick_formats,
            showgrid=True,
            gridcolor="rgba(128,128,128,0.15)"
        )

        fig.update_yaxes(
            title_text="Price (Tk)",
            autorange=True,
            fixedrange=False,
            showgrid=True,
            gridcolor="rgba(128,128,128,0.15)",
            row=1,
            col=1
        )

        fig.update_yaxes(
            title_text="Volume",
            rangemode="tozero",
            row=2,
            col=1
        )

        # Initial visible range
        if total_candles > 0:

            first_visible_date = chart_data["Date"].iloc[
                -visible_candles
            ]

            last_visible_date = chart_data["Date"].iloc[-1]

            fig.update_xaxes(
                range=[
                    first_visible_date,
                    last_visible_date
                ],
                row=1,
                col=1
            )

        # ----------------------------------
        # DISPLAY INTERACTIVE CHART
        # ----------------------------------

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "scrollZoom": True,
                "displayModeBar": True,
                "doubleClick": "reset",
                "responsive": True,
                "modeBarButtonsToAdd": [
                    "zoomIn2d",
                    "zoomOut2d",
                    "autoScale2d"
                ]
            },
            key=chart_key
        )

        # ----------------------------------
        # MARKET DATA TABLE
        # ----------------------------------

        st.subheader("📋 Historical OHLCV Data")

        display_data = chart_data.copy()

        display_data["Date"] = (
            display_data["Date"].dt.strftime("%Y-%m-%d")
        )

        st.dataframe(
            display_data.sort_values(
                "Date",
                ascending=False
            ),
            use_container_width=True,
            height=350
        )

        # ----------------------------------
        # SMC EVENTS TABLE
        # ----------------------------------

        st.subheader("🧠 BOS / CHoCH Structure Analysis")

        if events_df is not None and not events_df.empty:

            st.success(
                f"{len(events_df)} structure events detected."
            )

            st.dataframe(
                events_df.sort_values(
                    "Date",
                    ascending=False
                ),
                use_container_width=True
            )

        else:

            st.info(
                "এই ডেটায় এখনো কোনো Structure Break শনাক্ত হয়নি।"
            )

        # ----------------------------------
        # RAW DATA INSPECTION
        # ----------------------------------

        with st.expander("🔍 View Raw Historical Data"):

            st.write("Original daily data from StockNow")

            st.dataframe(
                daily_data,
                use_container_width=True
            )

            st.write("Selected timeframe data")

            st.dataframe(
                chart_data,
                use_container_width=True
            )

else:

    st.info(
        "প্রথমে একটি Share Symbol লিখে "
        "'Load Historical Data' বাটনে ক্লিক করো।"
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "DSE Smart Money Monitor | Personal Research Tool | "
    "Data availability depends on the source."
)
