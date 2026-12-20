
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
    "DSE Smart Money Monitor | Development Version 2.0"
)

from datetime import date, timedelta
from bdshare import get_basic_historical_data
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.divider()
st.header("📊 SQURPHARMA Historical OHLCV")
st.write("Selected Trading Code: SQURPHARMA")
st.caption("Lifetime mode: bdshare উৎসে যত পুরোনো OHLCV ডেটা পাওয়া যায়, সব লোড করার চেষ্টা করা হবে।")

if "squrpharma_history" not in st.session_state:
    st.session_state["squrpharma_history"] = None

if st.button("Load SQURPHARMA Historical Data", type="primary"):
    try:
        end_date = date.today()
        # 1990 থেকে শুরু: উৎসে যত পুরোনো রেকর্ড আছে, সব আনার চেষ্টা
        start_date = date(1990, 1, 1)

        with st.spinner("Historical data লোড হচ্ছে..."):
            history = get_basic_historical_data(
                str(start_date),
                str(end_date),
                "SQURPHARMA"
            )

        if history is None or history.empty:
            st.warning("এই সময়ের Historical Data পাওয়া যায়নি।")
            st.session_state["squrpharma_history"] = None
        else:
            st.session_state["squrpharma_history"] = history.copy()
            st.success("Historical Data successfully received!")

    except Exception as e:
        st.error("Historical Data Connection Failed")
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
            # Plotly-এর duplicated range selector বাদ দিয়ে Streamlit-এর একটি selector
            period = st.radio(
                "চার্টের সময়সীমা নির্বাচন করুন",
                ["1M", "3M", "6M", "1Y", "Lifetime"],
                index=4,
                horizontal=True,
                key="squrpharma_period"
            )

            last_date = chart_data["date"].max()
            period_days = {"1M": 30, "3M": 90, "6M": 180, "1Y": 365}
            if period != "Lifetime":
                first_date = last_date - pd.Timedelta(days=period_days[period])
                view_data = chart_data[chart_data["date"] >= first_date].copy()
                if view_data.empty:
                    view_data = chart_data.tail(30).copy()
            else:
                view_data = chart_data.copy()

            st.caption(
                f"ডেটার সময়সীমা: {chart_data['date'].min().date()} থেকে "
                f"{chart_data['date'].max().date()} | "
                f"মোট পাওয়া রেকর্ড: {len(chart_data):,}"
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
                    text=f"<b>SQURPHARMA · DSE</b> — {period}",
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
                bargap=0.15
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

            fig.update_xaxes(**common_axis, rangeslider_visible=False, row=1, col=1)
            fig.update_xaxes(
                **common_axis,
                rangeslider_visible=False,
                tickformat="%d %b\n%Y",
                row=2, col=1
            )

            fig.update_yaxes(
                title=dict(text="Price (BDT)", font=dict(size=14, color="#F0F3FA")),
                side="right",
                **common_axis,
                row=1, col=1
            )
            fig.update_yaxes(
                title=dict(text="Volume", font=dict(size=14, color="#F0F3FA")),
                side="right",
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
                    "responsive": True
                },
                key="squrpharma_candlestick"
            )

            st.caption(
                "Mouse wheel: Zoom  |  Drag: Pan  |  "
                "Double-click: Reset chart"
            )

            st.divider()
            st.subheader("📈 SMC Structure Analysis")

            smc = chart_data.copy().reset_index(drop=True)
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
            last_high = last_low = broken_high = broken_low = None
            trend = 0
            events = []

            for i in range(len(smc)):
                if smc.loc[i, "swing_high"]:
                    last_high = smc.loc[i, "high"]
                if smc.loc[i, "swing_low"]:
                    last_low = smc.loc[i, "low"]

                close = smc.loc[i, "close"]
                if last_high is not None and close > last_high and broken_high != last_high:
                    event = "CHoCH" if trend == -1 else "BOS"
                    events.append({
                        "date": smc.loc[i, "date"],
                        "price": close,
                        "type": event,
                        "direction": "Bullish"
                    })
                    trend = 1
                    broken_high = last_high
                elif last_low is not None and close < last_low and broken_low != last_low:
                    event = "CHoCH" if trend == 1 else "BOS"
                    events.append({
                        "date": smc.loc[i, "date"],
                        "price": close,
                        "type": event,
                        "direction": "Bearish"
                    })
                    trend = -1
                    broken_low = last_low

            events_df = pd.DataFrame(events)
            if not events_df.empty:
                st.success("Structure analysis completed.")
                st.dataframe(events_df, use_container_width=True, hide_index=True)
            else:
                st.info("এই ডেটায় এখনো কোনো Structure Break শনাক্ত হয়নি।")
        else:
            st.warning("যাচাইয়ের পর কোনো বৈধ OHLC ডেটা পাওয়া যায়নি।")
    else:
        st.warning("Candlestick chart-এর জন্য প্রয়োজনীয় OHLC কলাম পাওয়া যায়নি।")
