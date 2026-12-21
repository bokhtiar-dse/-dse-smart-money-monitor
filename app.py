
import streamlit as st
import pandas as pd
from datetime import datetime, timezone

st.set_page_config(
    page_title="DSE Smart Money Monitor",
    page_icon="📈",
    layout="wide"
)

st.title("🇧🇩 DSE Smart Money Monitor")
st.caption("Bangladesh Stock Market Analytics")

st.info(
    "Data Source: DSE market data through bdshare. "
    "Data availability and publication delay depend on DSE."
)

@st.cache_data(ttl=30)
def load_market_data():
    from bdshare import (
        get_current_trade_data,
        get_market_status,
        fetched_at
    )

    market_status = get_market_status()
    data = get_current_trade_data()

    if data is None or data.empty:
        raise ValueError("DSE থেকে কোনো শেয়ার ডেটা পাওয়া যায়নি।")

    data_time = fetched_at(data)

    return data, market_status, data_time


st.subheader("Market Overview")

if st.button("🔄 Refresh Market Data"):
    st.cache_data.clear()
    st.rerun()

try:
    df, market_status, data_time = load_market_data()

    st.success("DSE data successfully received")

    c1, c2, c3 = st.columns(3)

    c1.metric("Market Status", str(market_status))
    c2.metric("Listed Instruments Received", len(df))
    c3.metric("Data Source", "DSE / bdshare")

    if data_time:
        st.caption(
            "Data fetched at (UTC): "
            + data_time.astimezone(timezone.utc).strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        )
    else:
        st.caption("Data fetch timestamp unavailable.")

    st.warning(
        "Fetch time is not the same as DSE trade time. "
        "Real-time publication delay has not been independently verified."
    )

    st.divider()

    st.subheader("Latest Share Prices")

    if "symbol" in df.columns:
        search = st.text_input(
            "Search Trading Code",
            placeholder="Example: GP, ACI, SQURPHARMA"
        )

        if search:
            df = df[
                df["symbol"].astype(str).str.contains(
                    search.strip(),
                    case=False,
                    na=False
                )
            ]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.caption("Source: DSE data accessed through bdshare.")

    st.divider()

    st.subheader("Individual Share Analysis")

    if "symbol" in df.columns and not df.empty:

        selected = st.selectbox(
            "Select Trading Code",
            sorted(df["symbol"].dropna().astype(str).unique())
        )

        selected_data = df[
            df["symbol"].astype(str) == selected
        ]

        if not selected_data.empty:

            share = selected_data.iloc[0]

            col1, col2, col3 = st.columns(3)

            if "ltp" in df.columns:
                col1.metric(
                    "Last Trade Price",
                    str(share["ltp"])
                )

            if "high" in df.columns:
                col2.metric(
                    "Day High",
                    str(share["high"])
                )

            if "low" in df.columns:
                col3.metric(
                    "Day Low",
                    str(share["low"])
                )

            st.write("Selected Share Information")
            st.dataframe(
                selected_data,
                use_container_width=True,
                hide_index=True
            )

    else:
        st.info("Searchable trading codes are not available.")

except ImportError:
    st.error(
        "bdshare library পাওয়া যায়নি। "
        "requirements.txt এবং Streamlit build log পরীক্ষা করো।"
    )

except Exception as e:
    st.error("DSE Data Connection Failed")
    st.write("Error details:", str(e))

    st.info(
        "DSE server, network, data format অথবা library "
        "সংক্রান্ত সমস্যার কারণে ডেটা পাওয়া যায়নি। "
        "পরে Refresh করে আবার চেষ্টা করো।"
    )

st.divider()

st.subheader("Smart Money Concept (SMC)")

st.info(
    "SMC Engine এখনো তৈরি করা হচ্ছে। "
    "প্রথমে নির্ভরযোগ্য Historical OHLCV Data যুক্ত করা হবে।"
)

st.write("- Break of Structure (BOS)")
st.write("- Change of Character (CHoCH)")
st.write("- Order Blocks")
st.write("- Fair Value Gaps (FVG)")
st.write("- Liquidity Sweep")

st.divider()

st.caption(
    "DSE Smart Money Monitor | Development Version 3.0"
)

from datetime import date, timedelta
import requests
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def fetch_stocknow_raw_json(symbol="SQURPHARMA"):
    """Return the first unmodified StockNow API response for format inspection."""
    url = f"https://stocknow.com.bd/api/v1/instruments/{symbol}/history"
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; DSE-Smart-Money-Monitor/1.0)",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://stocknow.com.bd/",
    }
    response = requests.get(
        url,
        params={"data2": "true", "resolution": "1D", "skip": 0},
        headers=headers,
        timeout=25,
    )
    response.raise_for_status()
    return response.json()


def _flatten_numeric_column(value):
    """Flatten nested numeric arrays while preserving order."""
    out = []
    if isinstance(value, (list, tuple)):
        for item in value:
            out.extend(_flatten_numeric_column(item))
    else:
        out.append(value)
    return out


def _extract_stocknow_columns(payload):
    """
    StockNow data2=true may return column-oriented arrays.
    Return each top-level column as a flat list.
    """
    if isinstance(payload, dict):
        # Common named-array response variants.
        for key in ("data", "result", "history", "bars", "candles"):
            if key in payload:
                found = _extract_stocknow_columns(payload[key])
                if found:
                    return found
        # Named OHLCV arrays.
        lowered = {str(k).lower(): v for k, v in payload.items()}
        aliases = {
            "open": ("open", "o"),
            "high": ("high", "h"),
            "low": ("low", "l"),
            "close": ("close", "c"),
            "volume": ("volume", "vol", "v"),
            "time": ("time", "timestamp", "t", "date"),
        }
        result = {}
        for name, keys in aliases.items():
            for key in keys:
                if key in lowered and isinstance(lowered[key], list):
                    result[name] = _flatten_numeric_column(lowered[key])
                    break
        return result if result else {}

    if isinstance(payload, list):
        # Column-oriented: each top-level item is one full series.
        columns = []
        for item in payload:
            if isinstance(item, list):
                flat = _flatten_numeric_column(item)
                if flat and all(x is None or isinstance(x, (int, float, str)) for x in flat):
                    columns.append(flat)
        return columns

    return {}


def fetch_stocknow_history(symbol="SQURPHARMA", batch_size=400, max_batches=50):
    """
    Fetch StockNow daily OHLCV. Handles column-oriented arrays and
    refuses to fabricate dates or candle values when the schema is unclear.
    """
    base_url = f"https://stocknow.com.bd/api/v1/instruments/{symbol}/history"
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; DSE-Smart-Money-Monitor/1.0)",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://stocknow.com.bd/",
    }

    all_frames = []
    session = requests.Session()
    detected_layout = None

    for batch in range(max_batches):
        response = session.get(
            base_url,
            params={"data2": "true", "resolution": "1D", "skip": batch * batch_size},
            headers=headers,
            timeout=25,
        )
        response.raise_for_status()
        payload = response.json()
        columns = _extract_stocknow_columns(payload)

        if isinstance(columns, dict):
            # Named arrays: require all six fields.
            required = ("time", "open", "high", "low", "close", "volume")
            if not all(k in columns for k in required):
                raise ValueError(
                    "StockNow-এর named JSON-এ time/open/high/low/close/volume "
                    f"সব পাওয়া যায়নি। পাওয়া keys: {list(columns.keys())}"
                )
            mapped = {k: columns[k] for k in required}
            detected_layout = "named OHLCV arrays"
        else:
            if len(columns) < 6:
                raise ValueError(
                    "StockNow JSON-এ ৬টি column array পাওয়া যায়নি। "
                    f"শনাক্ত হয়েছে {len(columns)}টি। Raw JSON-এর পূর্ণ কাঠামো দরকার।"
                )

            # StockNow data2 column-series layout:
            # [open, high, low, close, volume, time].
            # The first two expanded arrays in the user's Raw JSON are price series;
            # verify the expected OHLC relationship before accepting this mapping.
            if len(columns) != 6:
                raise ValueError(
                    f"StockNow থেকে {len(columns)}টি array এসেছে; "
                    "OHLCV + timestamp-এর জন্য ৬টি array প্রত্যাশিত।"
                )

            numeric_cols = [
                pd.to_numeric(pd.Series(col), errors="coerce")
                for col in columns
            ]
            lengths = [len(col) for col in numeric_cols]
            if len(set(lengths)) != 1:
                raise ValueError(f"StockNow array-গুলোর দৈর্ঘ্য এক নয়: {lengths}")

            mapped = {
                "open": numeric_cols[0],
                "high": numeric_cols[1],
                "low": numeric_cols[2],
                "close": numeric_cols[3],
                "volume": numeric_cols[4],
                "time": numeric_cols[5],
            }

            # Reject an unexpected field order instead of drawing false candles.
            o, h, l, c = (
                mapped["open"], mapped["high"], mapped["low"], mapped["close"]
            )
            check = pd.concat([o, h, l, c], axis=1).dropna()
            if check.empty:
                raise ValueError("প্রথম চারটি array থেকে OHLC সংখ্যা পাওয়া যায়নি।")
            valid_ratio = (
                (check.iloc[:, 1] >= check[[0, 2, 3]].max(axis=1))
                & (check.iloc[:, 2] <= check[[0, 1, 3]].min(axis=1))
                & (check > 0).all(axis=1)
            ).mean()
            if valid_ratio < 0.90:
                raise ValueError(
                    "StockNow-এর array order [open, high, low, close, volume, time] "
                    f"হিসেবে মেলেনি (OHLC validation {valid_ratio:.0%})। "
                    "ভুল candle তৈরি না করে ডেটা থামানো হয়েছে।"
                )

            time_values = mapped["time"]
            detected_layout = "column arrays [open, high, low, close, volume, time]"

        frame = pd.DataFrame(mapped)
        # StockNow timestamps are Unix seconds or milliseconds.
        ts = pd.to_numeric(frame["time"], errors="coerce")
        if ts.dropna().empty:
            raise ValueError("Timestamp array-তে বৈধ সংখ্যা নেই।")
        unit = "ms" if ts.dropna().median() > 10**12 else "s"
        frame["date"] = pd.to_datetime(ts, unit=unit, errors="coerce", utc=True).dt.tz_convert(None)

        for col in ("open", "high", "low", "close", "volume"):
            frame[col] = pd.to_numeric(frame[col], errors="coerce")

        frame = frame.dropna(subset=["date", "open", "high", "low", "close"])
        valid = (
            (frame["high"] >= frame[["open", "close", "low"]].max(axis=1))
            & (frame["low"] <= frame[["open", "close", "high"]].min(axis=1))
            & (frame[["open", "high", "low", "close"]] > 0).all(axis=1)
        )
        frame = frame.loc[valid, ["date", "open", "high", "low", "close", "volume"]]
        if not frame.empty:
            all_frames.append(frame)

        # Stop when this page is shorter than the requested batch size.
        page_len = len(mapped["time"])
        if page_len < batch_size:
            break

    if not all_frames:
        raise ValueError("StockNow থেকে কোনো যাচাইকৃত OHLC candle পাওয়া যায়নি।")

    result = pd.concat(all_frames, ignore_index=True)
    result = (
        result.drop_duplicates(subset=["date"])
        .sort_values("date")
        .reset_index(drop=True)
    )

    # Bangladesh independence date: keep only the requested historical period.
    # If SQURPHARMA was listed later, its first available trading date will naturally be later.
    result = result[result["date"] >= pd.Timestamp("1971-03-26")].reset_index(drop=True)

    result.attrs["stocknow_layout"] = detected_layout
    return result


st.divider()
st.header("📊 SQURPHARMA Historical OHLCV")
st.write("Selected Trading Code: SQURPHARMA")
st.caption("Data Source: StockNow | Daily OHLCV | Bangladesh independence (26 Mar 1971) to latest available data")

if "squrpharma_history" not in st.session_state:
    st.session_state["squrpharma_history"] = None

with st.expander("StockNow-এর Raw JSON পরীক্ষা করুন"):
    st.caption(
        "এটি StockNow সার্ভার থেকে আসা অপরিবর্তিত JSON। "
        "ডেটার সঠিক কাঠামো বোঝার জন্য এই অংশটি ব্যবহার করা হবে।"
    )
    if st.button("Fetch Raw JSON", key="fetch_stocknow_raw"):
        try:
            with st.spinner("StockNow-এর আসল JSON আনা হচ্ছে..."):
                raw_payload = fetch_stocknow_raw_json("SQURPHARMA")
            st.session_state["stocknow_raw_json"] = raw_payload
            st.success("Raw JSON পাওয়া গেছে।")
        except Exception as e:
            st.error("Raw JSON আনা যায়নি।")
            st.code(str(e))

    if st.session_state.get("stocknow_raw_json") is not None:
        st.json(st.session_state["stocknow_raw_json"], expanded=True)


if st.button("Load SQURPHARMA Historical Data", type="primary"):
    try:
        with st.spinner("StockNow থেকে Historical OHLCV ডেটা লোড হচ্ছে..."):
            history = fetch_stocknow_history("SQURPHARMA")

        if history is None or history.empty:
            st.warning("StockNow থেকে SQURPHARMA-এর Historical Data পাওয়া যায়নি।")
            st.session_state["squrpharma_history"] = None
        else:
            st.session_state["squrpharma_history"] = history.copy()
            st.success(
                f"StockNow থেকে {len(history):,}টি যাচাইকৃত daily OHLCV candle পাওয়া গেছে।"
            )
            if history.attrs.get("stocknow_layout"):
                st.caption(f"JSON parser: {history.attrs['stocknow_layout']}")

    except requests.exceptions.RequestException as e:
        st.error("StockNow API-তে সংযোগ করা যায়নি।")
        st.write(str(e))
    except Exception as e:
        st.error("StockNow Historical Data লোড করা যায়নি।")
        st.write(str(e))

history = st.session_state.get("squrpharma_history")

if history is not None and not history.empty:
    st.write("Total Records:", len(history))
    with st.expander("Historical OHLCV Table দেখুন"):
        st.dataframe(history, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("🕯️ SQURPHARMA Candlestick Chart")

    required_columns = ["date", "open", "high", "low", "close"]

    if all(col in history.columns for col in required_columns):
        chart_data = history.copy()
        chart_data["date"] = pd.to_datetime(chart_data["date"], errors="coerce")

        price_columns = ["open", "high", "low", "close"]
        for col in price_columns:
            chart_data[col] = pd.to_numeric(chart_data[col], errors="coerce")

        valid = (
            chart_data["date"].notna()
            & chart_data[price_columns].notna().all(axis=1)
            & (chart_data["low"] > 0)
            & (chart_data["high"] >= chart_data["low"])
            & (chart_data["high"] >= chart_data["open"])
            & (chart_data["high"] >= chart_data["close"])
            & (chart_data["low"] <= chart_data["open"])
            & (chart_data["low"] <= chart_data["close"])
        )

        rejected_data = chart_data[~valid].copy()
        chart_data = chart_data[valid].copy().sort_values("date").reset_index(drop=True)

        st.caption(
            f"Valid candles: {len(chart_data)}  |  "
            f"Rejected records: {len(rejected_data)}"
        )

        if not rejected_data.empty:
            with st.expander("বাদ পড়া OHLC রেকর্ড দেখুন"):
                st.dataframe(rejected_data, use_container_width=True)

        if not chart_data.empty:
            # Keep daily candles; adapt only the date labels as the user zooms.
            view_data = chart_data.copy().sort_values("date").reset_index(drop=True)
            st.caption(
                f"Daily candles: {len(view_data):,} | "
                f"ডেটা: {view_data['date'].min().date()} থেকে "
                f"{view_data['date'].max().date()}"
            )

            volume_colors = [
                "#089981" if c >= o else "#F23645"
                for o, c in zip(view_data["open"], view_data["close"])
            ]

            fig = make_subplots(
                rows=2,
                cols=1,
                shared_xaxes=True,
                vertical_spacing=0.035,
                row_heights=[0.78, 0.22]
            )

            fig.add_trace(
                go.Candlestick(
                    x=view_data["date"],
                    open=view_data["open"],
                    high=view_data["high"],
                    low=view_data["low"],
                    close=view_data["close"],
                    name="SQURPHARMA",
                    increasing_line_color="#089981",
                    increasing_fillcolor="#089981",
                    decreasing_line_color="#F23645",
                    decreasing_fillcolor="#F23645",
                    whiskerwidth=0.7
                ),
                row=1, col=1
            )

            if "volume" in view_data.columns:
                view_data["volume"] = pd.to_numeric(view_data["volume"], errors="coerce").fillna(0)
                fig.add_trace(
                    go.Bar(
                        x=view_data["date"],
                        y=view_data["volume"],
                        marker_color=volume_colors,
                        name="Volume",
                        hovertemplate="Volume: %{y:,.0f}<extra></extra>"
                    ),
                    row=2, col=1
                )

            fig.update_layout(
                title=dict(
                    text="<b>SQURPHARMA · DSE</b> — Daily Candles",
                    x=0.02,
                    font=dict(size=20, color="#F0F3FA")
                ),
                template="plotly_dark",
                paper_bgcolor="#131722",
                plot_bgcolor="#131722",
                font=dict(family="Arial, sans-serif", size=14, color="#E6EAF2"),
                height=820,
                hovermode="x unified",
                dragmode="pan",
                margin=dict(l=20, r=85, t=75, b=45),
                showlegend=False,
                bargap=0.15,
                uirevision="squrpharma-daily-chart"
            )

            common_axis = dict(
                showgrid=True,
                gridcolor="#303642",
                gridwidth=1,
                showline=True,
                linecolor="#596273",
                linewidth=1,
                tickfont=dict(size=13, color="#E6EAF2"),
                ticks="outside",
                tickcolor="#8A93A3",
                showspikes=True,
                spikemode="across",
                spikesnap="cursor",
                spikecolor="#AAB4C5",
                spikethickness=1
            )

            # Keep the visible date axis limited to dates actually returned by the data source.
            actual_date_range = [
                view_data["date"].min(),
                view_data["date"].max()
            ]

            dynamic_date_ticks = [
                dict(dtickrange=[None, 2 * 24 * 60 * 60 * 1000], value="%-d"),
                dict(dtickrange=[2 * 24 * 60 * 60 * 1000, 32 * 24 * 60 * 60 * 1000], value="%-d %b"),
                dict(dtickrange=[32 * 24 * 60 * 60 * 1000, 370 * 24 * 60 * 60 * 1000], value="%b\n%Y"),
                dict(dtickrange=[370 * 24 * 60 * 60 * 1000, None], value="%Y"),
            ]

            fig.update_xaxes(
                **common_axis,
                type="date",
                range=actual_date_range,
                rangeslider_visible=False,
                fixedrange=False,
                tickformatstops=dynamic_date_ticks,
                row=1, col=1
            )
            fig.update_xaxes(
                **common_axis,
                type="date",
                range=actual_date_range,
                rangeslider_visible=False,
                fixedrange=False,
                tickformatstops=dynamic_date_ticks,
                row=2, col=1
            )

            fig.update_yaxes(
                title=dict(text="Price (BDT)", font=dict(size=14, color="#F0F3FA")),
                side="right",
                fixedrange=False,
                autorange=True,
                **common_axis,
                row=1, col=1
            )
            fig.update_yaxes(
                title=dict(text="Volume", font=dict(size=14, color="#F0F3FA")),
                side="right",
                fixedrange=False,
                autorange=True,
                **common_axis,
                row=2, col=1
            )

            
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={
                    "displayModeBar": True,
                    "scrollZoom": True,
                    "displaylogo": False,
                    "responsive": True,
                    "doubleClick": "reset+autosize",

                    # Enable horizontal and vertical axis dragging
                    "showAxisDragHandles": True,
                    "showAxisRangeEntryBoxes": False,

                    "modeBarButtonsToAdd": [
                        "zoom2d",
                        "pan2d",
                        "resetScale2d"
                    ]
                },
                key="squrpharma_candlestick"
            )

            st.caption(
                "Mouse wheel: Zoom | Chart drag: Pan | "
                "Bottom Axis drag: Horizontal Zoom | "
                "Right Price Axis drag: Vertical Zoom | "
                "Double-click: Reset / Auto-Fit"
            )


            
            st.divider()
            st.subheader("📈 SMC Structure Analysis")

            smc = chart_data.copy().reset_index(drop=True)

            # =====================================
            # 1. SWING HIGH / SWING LOW
            # =====================================

            swing_high = [False] * len(smc)
            swing_low = [False] * len(smc)

            for i in range(2, len(smc) - 2):
                high_window = smc["high"].iloc[i-2:i+3]
                low_window = smc["low"].iloc[i-2:i+3]

                if smc["high"].iloc[i] == high_window.max():
                    swing_high[i] = True

                if smc["low"].iloc[i] == low_window.min():
                    swing_low[i] = True

            smc["swing_high"] = swing_high
            smc["swing_low"] = swing_low

            # =====================================
            # 2. BOS / CHoCH
            # =====================================

            last_high = None
            last_low = None
            broken_high = None
            broken_low = None
            trend = 0
            events = []

            for i in range(len(smc)):

                if smc.loc[i, "swing_high"]:
                    last_high = smc.loc[i, "high"]

                if smc.loc[i, "swing_low"]:
                    last_low = smc.loc[i, "low"]

                close = smc.loc[i, "close"]

                if (
                    last_high is not None
                    and close > last_high
                    and broken_high != last_high
                ):
                    event = "CHoCH" if trend == -1 else "BOS"

                    events.append({
                        "Date": smc.loc[i, "date"],
                        "Price": close,
                        "Type": event,
                        "Direction": "Bullish"
                    })

                    trend = 1
                    broken_high = last_high

                elif (
                    last_low is not None
                    and close < last_low
                    and broken_low != last_low
                ):
                    event = "CHoCH" if trend == 1 else "BOS"

                    events.append({
                        "Date": smc.loc[i, "date"],
                        "Price": close,
                        "Type": event,
                        "Direction": "Bearish"
                    })

                    trend = -1
                    broken_low = last_low

            events_df = pd.DataFrame(events)

            st.markdown("### Market Structure")

            if not events_df.empty:
                st.success("Structure analysis completed.")
                st.dataframe(
                    events_df,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("এই ডেটায় এখনো কোনো Structure Break শনাক্ত হয়নি।")

            # =====================================
            # 3. FAIR VALUE GAP (FVG)
            # =====================================

            st.markdown("### Fair Value Gap (FVG)")

            fvg_list = []

            for i in range(1, len(smc) - 1):

                # ---------------------------------
                # BULLISH FVG
                # ---------------------------------

                if smc.loc[i+1, "low"] > smc.loc[i-1, "high"]:

                    upper = smc.loc[i+1, "low"]
                    lower = smc.loc[i-1, "high"]

                    # Check candles AFTER FVG formation
                    future = smc.iloc[i+2:]

                    bullish_filled = (
                        not future.empty
                        and future["low"].min() <= lower
                    )

                    fvg_list.append({
                        "Date": smc.loc[i+1, "date"],
                        "Direction": "Bullish",
                        "Upper": upper,
                        "Lower": lower,
                        "Gap Size": upper - lower,
                        "Status": (
                            "Filled" if bullish_filled else "Open"
                        )
                    })

                # ---------------------------------
                # BEARISH FVG
                # ---------------------------------

                if smc.loc[i+1, "high"] < smc.loc[i-1, "low"]:

                    upper = smc.loc[i-1, "low"]
                    lower = smc.loc[i+1, "high"]

                    # Check candles AFTER FVG formation
                    future = smc.iloc[i+2:]

                    bearish_filled = (
                        not future.empty
                        and future["high"].max() >= upper
                    )

                    fvg_list.append({
                        "Date": smc.loc[i+1, "date"],
                        "Direction": "Bearish",
                        "Upper": upper,
                        "Lower": lower,
                        "Gap Size": upper - lower,
                        "Status": (
                            "Filled" if bearish_filled else "Open"
                        )
                    })

            fvg_df = pd.DataFrame(fvg_list)

            if not fvg_df.empty:

                st.success(
                    f"মোট {len(fvg_df)}টি FVG শনাক্ত হয়েছে।"
                )

                col1, col2, col3 = st.columns(3)

                bullish_count = (
                    fvg_df["Direction"] == "Bullish"
                ).sum()

                bearish_count = (
                    fvg_df["Direction"] == "Bearish"
                ).sum()

                open_count = (
                    fvg_df["Status"] == "Open"
                ).sum()

                col1.metric("Bullish FVG", bullish_count)
                col2.metric("Bearish FVG", bearish_count)
                col3.metric("Open FVG", open_count)

                st.dataframe(
                    fvg_df.sort_values(
                        "Date",
                        ascending=False
                    ),
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("এই ডেটায় কোনো FVG শনাক্ত হয়নি।")
        else:
            st.warning("যাচাইয়ের পর কোনো বৈধ OHLC ডেটা পাওয়া যায়নি।")
    else:
        st.warning("Candlestick chart-এর জন্য প্রয়োজনীয় OHLC কলাম পাওয়া যায়নি।")

