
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

st.divider()

st.header("📊 SQURPHARMA Historical OHLCV")

st.write("Selected Trading Code: SQURPHARMA")
st.write("Period: Last 1 Year")

if st.button("Load SQURPHARMA Historical Data"):

    try:
        end_date = date.today()
        start_date = end_date - timedelta(days=365)

        history = get_basic_historical_data(
            str(start_date),
            str(end_date),
            "SQURPHARMA"
        )

        if history is None or history.empty:
            st.warning("এই সময়ের Historical Data পাওয়া যায়নি।")

        else:
            st.success("Historical Data successfully received!")

            st.write("Total Records:", len(history))

            st.subheader("Historical OHLCV Table")

            st.dataframe(
                history,
                use_container_width=True
            )

            st.subheader("Closing Price Chart")

            if "close" in history.columns:
                st.line_chart(history["close"])

            st.subheader("Volume Chart")

            if "volume" in history.columns:
                st.bar_chart(history["volume"])
                
            st.divider()

            st.subheader("🕯️ SQURPHARMA Candlestick Chart")

            import plotly.graph_objects as go

            required_columns = [
                "date", "open", "high", "low", "close"
            ]

            if all(col in history.columns for col in required_columns):

                chart_data = history.copy()

                chart_data["date"] = pd.to_datetime(
                    chart_data["date"]
                )

                chart_data = chart_data.sort_values("date")

                fig = go.Figure(
                    data=[
                        go.Candlestick(
                            x=chart_data["date"],
                            open=chart_data["open"],
                            high=chart_data["high"],
                            low=chart_data["low"],
                            close=chart_data["close"],
                            increasing_line_color="green",
                            decreasing_line_color="red"
                        )
                    ]
                )

                fig.update_layout(
                    title="SQURPHARMA Daily Candlestick",
                    xaxis_title="Trading Date",
                    yaxis_title="Price (BDT)",
                    xaxis_rangeslider_visible=False,
                    height=600
                )
                
                st.divider()
                st.subheader("📈 SMC Structure Analysis")

                smc = chart_data.copy().reset_index(drop=True)

                swing_high = [False] * len(smc)
                swing_low = [False] * len(smc)

                # Identify swing points
                for i in range(2, len(smc) - 2):
                    high_window = smc["high"].iloc[i-2:i+3]
                    low_window = smc["low"].iloc[i-2:i+3]

                    if smc["high"].iloc[i] == high_window.max():
                        swing_high[i] = True

                    if smc["low"].iloc[i] == low_window.min():
                        swing_low[i] = True

                smc["swing_high"] = swing_high
                smc["swing_low"] = swing_low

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
                            "date": smc.loc[i, "date"],
                            "price": close,
                            "type": event,
                            "direction": "Bullish"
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
                            "date": smc.loc[i, "date"],
                            "price": close,
                            "type": event,
                            "direction": "Bearish"
                        })

                        trend = -1
                        broken_low = last_low

                events_df = pd.DataFrame(events)

                if not events_df.empty:

                    st.success(
                        "Structure analysis completed."
                    )

                    st.dataframe(
                        events_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    smc_fig = go.Figure()

                    smc_fig.add_trace(
                        go.Candlestick(
                            x=smc["date"],
                            open=smc["open"],
                            high=smc["high"],
                            low=smc["low"],
                            close=smc["close"],
                            name="SQURPHARMA"
                        )
                    )

                    for event_type, color in [
                        ("BOS", "blue"),
                        ("CHoCH", "orange")
                    ]:

                        subset = events_df[
                            events_df["type"] == event_type
                        ]

                        smc_fig.add_trace(
                            go.Scatter(
                                x=subset["date"],
                                y=subset["price"],
                                mode="markers+text",
                                name=event_type,
                                text=subset["type"],
                                textposition="top center",
                                marker=dict(
                                    size=11,
                                    color=color
                                )
                            )
                        )

                    smc_fig.update_layout(
                        title="SQURPHARMA BOS / CHoCH",
                        xaxis_rangeslider_visible=False,
                        height=600
                    )

                    st.plotly_chart(
                        smc_fig,
                        use_container_width=True
                    )

                else:
                    st.info(
                        "এই ডেটায় এখনো কোনো Structure Break শনাক্ত হয়নি।"
                    )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.warning(
                    "Candlestick chart-এর জন্য প্রয়োজনীয় "
                    "OHLC কলাম পাওয়া যায়নি।"
                )
                

    except Exception as e:
        st.error("Historical Data Connection Failed")
        st.write(str(e))
        
