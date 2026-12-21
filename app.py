
import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go

from datetime import timezone
from plotly.subplots import make_subplots


# ==========================================
# DSE SMART MONEY MONITOR - VERSION 4.0
# ==========================================

st.set_page_config(
    page_title="DSE Smart Money Monitor",
    page_icon="📈",
    layout="wide"
)

st.title("🇧🇩 DSE Smart Money Monitor")
st.caption("Bangladesh Stock Market Analytics")


# ==========================================
# 1. DSE MARKET DATA
# ==========================================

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
                col1.metric("Last Trade Price", str(share["ltp"]))

            if "high" in df.columns:
                col2.metric("Day High", str(share["high"]))

            if "low" in df.columns:
                col3.metric("Day Low", str(share["low"]))

            st.dataframe(
                selected_data,
                use_container_width=True,
                hide_index=True
            )

except ImportError:

    st.error(
        "bdshare library পাওয়া যায়নি। "
        "requirements.txt পরীক্ষা করো।"
    )

except Exception as e:

    st.error("DSE Data Connection Failed")
    st.write(str(e))


# ==========================================
# 2. STOCKNOW HISTORICAL DATA
# ==========================================

def fetch_stocknow_history(
    symbol="SQURPHARMA",
    batch_size=400,
    max_batches=50
):

    base_url = (
        f"https://stocknow.com.bd/api/v1/instruments/"
        f"{symbol}/history"
    )

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Referer": "https://stocknow.com.bd/"
    }

    session = requests.Session()
    all_frames = []

    for batch in range(max_batches):

        response = session.get(
            base_url,
            params={
                "data2": "true",
                "resolution": "1D",
                "skip": batch * batch_size
            },
            headers=headers,
            timeout=25
        )

        response.raise_for_status()
        payload = response.json()

        if not isinstance(payload, list) or len(payload) < 6:
            raise ValueError(
                "StockNow API-এর ডেটা কাঠামো প্রত্যাশিত নয়।"
            )

        columns = []

        for item in payload:
            if isinstance(item, list):
                columns.append(item)

        if len(columns) != 6:
            raise ValueError(
                "StockNow থেকে ৬টি OHLCV array পাওয়া যায়নি।"
            )

        frame = pd.DataFrame({
            "open": columns[0],
            "high": columns[1],
            "low": columns[2],
            "close": columns[3],
            "volume": columns[4],
            "time": columns[5]
        })

        for col in ["open", "high", "low", "close", "volume", "time"]:
            frame[col] = pd.to_numeric(
                frame[col],
                errors="coerce"
            )

        if frame["time"].dropna().empty:
            raise ValueError("StockNow timestamp পাওয়া যায়নি।")

        unit = (
            "ms"
            if frame["time"].median() > 10**12
            else "s"
        )

        frame["date"] = pd.to_datetime(
            frame["time"],
            unit=unit,
            errors="coerce",
            utc=True
        ).dt.tz_convert(None)

        valid = (
            frame["date"].notna()
            & frame[["open", "high", "low", "close"]].notna().all(axis=1)
            & (frame["high"] >= frame[["open", "close", "low"]].max(axis=1))
            & (frame["low"] <= frame[["open", "close", "high"]].min(axis=1))
            & (frame[["open", "high", "low", "close"]] > 0).all(axis=1)
        )

        frame = frame.loc[
            valid,
            ["date", "open", "high", "low", "close", "volume"]
        ]

        if not frame.empty:
            all_frames.append(frame)

        if len(columns[0]) < batch_size:
            break

    if not all_frames:
        raise ValueError("যাচাইকৃত Historical OHLCV পাওয়া যায়নি।")

    result = pd.concat(all_frames, ignore_index=True)

    result = (
        result.drop_duplicates(subset=["date"])
        .sort_values("date")
        .reset_index(drop=True)
    )

    return result


# ==========================================
# 3. LOAD HISTORICAL DATA
# ==========================================

st.divider()

st.header("📊 Historical OHLCV")

symbol = st.text_input(
    "Trading Code",
    value="SQURPHARMA"
).strip().upper()

if "history_data" not in st.session_state:
    st.session_state["history_data"] = None

if st.button("Load Historical Data", type="primary"):

    try:

        with st.spinner("Historical Data লোড হচ্ছে..."):

            history = fetch_stocknow_history(symbol)

        st.session_state["history_data"] = history

        st.success(
            f"{len(history):,}টি Daily Candle পাওয়া গেছে।"
        )

    except Exception as e:

        st.error("Historical Data Load Failed")
        st.write(str(e))


history = st.session_state["history_data"]


# ==========================================
# 4. CANDLESTICK + SMC
# ==========================================

if history is not None and not history.empty:

    chart_data = history.copy()

    chart_data["date"] = pd.to_datetime(chart_data["date"])

    chart_data = (
        chart_data.dropna(
            subset=["date", "open", "high", "low", "close"]
        )
        .sort_values("date")
        .reset_index(drop=True)
    )

    if len(chart_data) < 3:

        st.warning("SMC বিশ্লেষণের জন্য পর্যাপ্ত Candle নেই।")

    else:

        st.divider()
        st.subheader("🕯️ Candlestick Chart")

        # =====================================
        # FVG DETECTION
        # =====================================

        fvg_list = []

        for i in range(1, len(chart_data) - 1):

            # Bullish FVG
            if (
                chart_data.loc[i + 1, "low"]
                > chart_data.loc[i - 1, "high"]
            ):

                upper = chart_data.loc[i + 1, "low"]
                lower = chart_data.loc[i - 1, "high"]

                future = chart_data.iloc[i + 2:]

                bullish_filled = (
                    not future.empty
                    and future["low"].min() <= lower
                )

                fvg_list.append({
                    "Date": chart_data.loc[i + 1, "date"],
                    "Direction": "Bullish",
                    "Upper": upper,
                    "Lower": lower,
                    "Gap Size": upper - lower,
                    "Status": (
                        "Filled" if bullish_filled else "Open"
                    )
                })

            # Bearish FVG
            if (
                chart_data.loc[i + 1, "high"]
                < chart_data.loc[i - 1, "low"]
            ):

                upper = chart_data.loc[i - 1, "low"]
                lower = chart_data.loc[i + 1, "high"]

                future = chart_data.iloc[i + 2:]

                bearish_filled = (
                    not future.empty
                    and future["high"].max() >= upper
                )

                fvg_list.append({
                    "Date": chart_data.loc[i + 1, "date"],
                    "Direction": "Bearish",
                    "Upper": upper,
                    "Lower": lower,
                    "Gap Size": upper - lower,
                    "Status": (
                        "Filled" if bearish_filled else "Open"
                    )
                })

        fvg_df = pd.DataFrame(fvg_list)

        # =====================================
        # FVG DISPLAY FILTER
        # =====================================

        st.markdown("### FVG Chart Filters")

        fc1, fc2, fc3 = st.columns(3)

        show_bullish = fc1.checkbox(
            "Bullish FVG",
            value=True
        )

        show_bearish = fc2.checkbox(
            "Bearish FVG",
            value=True
        )

        show_filled = fc3.checkbox(
            "Show Filled FVG",
            value=False
        )

        if not fvg_df.empty:

            visible_fvg = fvg_df.copy()

            if not show_bullish:
                visible_fvg = visible_fvg[
                    visible_fvg["Direction"] != "Bullish"
                ]

            if not show_bearish:
                visible_fvg = visible_fvg[
                    visible_fvg["Direction"] != "Bearish"
                ]

            if not show_filled:
                visible_fvg = visible_fvg[
                    visible_fvg["Status"] == "Open"
                ]

            visible_fvg = (
                visible_fvg.sort_values("Date")
                .tail(20)
            )

        else:
            visible_fvg = pd.DataFrame()

        # =====================================
        # CREATE CHART
        # =====================================

        volume_colors = [
            "#089981" if c >= o else "#F23645"
            for o, c in zip(
                chart_data["open"],
                chart_data["close"]
            )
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
                x=chart_data["date"],
                open=chart_data["open"],
                high=chart_data["high"],
                low=chart_data["low"],
                close=chart_data["close"],
                name=symbol,
                increasing_line_color="#089981",
                decreasing_line_color="#F23645"
            ),
            row=1,
            col=1
        )

        fig.add_trace(
            go.Bar(
                x=chart_data["date"],
                y=chart_data["volume"],
                marker_color=volume_colors,
                name="Volume"
            ),
            row=2,
            col=1
        )

        # =====================================
        # DRAW FVG RECTANGLES
        # =====================================

        for _, zone in visible_fvg.iterrows():

            is_bullish = zone["Direction"] == "Bullish"
            is_filled = zone["Status"] == "Filled"

            if is_bullish:

                fill_color = (
                    "rgba(8,153,129,0.10)"
                    if not is_filled
                    else "rgba(8,153,129,0.035)"
                )

                line_color = "#089981"

            else:

                fill_color = (
                    "rgba(242,54,69,0.10)"
                    if not is_filled
                    else "rgba(242,54,69,0.035)"
                )

                line_color = "#F23645"

            fig.add_shape(
                type="rect",
                x0=zone["Date"],
                x1=chart_data["date"].max(),
                y0=zone["Lower"],
                y1=zone["Upper"],
                xref="x",
                yref="y",
                fillcolor=fill_color,
                line=dict(
                    color=line_color,
                    width=1
                ),
                layer="below"
            )

        fig.update_layout(
            title=f"{symbol} — Daily Candlestick + FVG",
            template="plotly_dark",
            paper_bgcolor="#131722",
            plot_bgcolor="#131722",
            height=820,
            hovermode="x unified",
            dragmode="pan",
            margin=dict(l=20, r=85, t=70, b=45),
            showlegend=False,
            uirevision=f"{symbol}-daily-chart"
        )

        fig.update_xaxes(
            type="date",
            rangeslider_visible=False,
            showgrid=True,
            gridcolor="#303642",
            fixedrange=False
        )

        fig.update_yaxes(
            title="Price (BDT)",
            side="right",
            showgrid=True,
            gridcolor="#303642",
            fixedrange=False,
            row=1,
            col=1
        )

        fig.update_yaxes(
            title="Volume",
            side="right",
            showgrid=True,
            gridcolor="#303642",
            fixedrange=False,
            row=2,
            col=1
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "displayModeBar": True,
                "scrollZoom": True,
                "displaylogo": False,
                "responsive": True,
                "modeBarButtonsToAdd": [
                    "zoom2d",
                    "pan2d",
                    "resetScale2d"
                ]
            },
            key=f"{symbol}_chart"
        )

        st.caption(
            "Green Zone = Bullish FVG | Red Zone = Bearish FVG | "
            "Light Zone = Filled FVG"
        )

        # =====================================
        # FVG TABLE
        # =====================================

        st.divider()
        st.subheader("📦 Fair Value Gap Analysis")

        if not fvg_df.empty:

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Total FVG",
                len(fvg_df)
            )

            c2.metric(
                "Bullish FVG",
                int((fvg_df["Direction"] == "Bullish").sum())
            )

            c3.metric(
                "Bearish FVG",
                int((fvg_df["Direction"] == "Bearish").sum())
            )

            st.dataframe(
                fvg_df.sort_values(
                    "Date",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("কোনো FVG শনাক্ত হয়নি।")

        # =====================================
        # BOS / CHoCH
        # =====================================

        st.divider()
        st.subheader("📈 Market Structure Analysis")

        smc = chart_data.copy()

        swing_high = [False] * len(smc)
        swing_low = [False] * len(smc)

        for i in range(2, len(smc) - 2):

            if (
                smc["high"].iloc[i]
                == smc["high"].iloc[i-2:i+3].max()
            ):
                swing_high[i] = True

            if (
                smc["low"].iloc[i]
                == smc["low"].iloc[i-2:i+3].min()
            ):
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

                event = (
                    "CHoCH" if trend == -1 else "BOS"
                )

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

                event = (
                    "CHoCH" if trend == 1 else "BOS"
                )

                events.append({
                    "Date": smc.loc[i, "date"],
                    "Price": close,
                    "Type": event,
                    "Direction": "Bearish"
                })

                trend = -1
                broken_low = last_low

        events_df = pd.DataFrame(events)

        if not events_df.empty:

            st.success("Structure analysis completed.")

            st.dataframe(
                events_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "এই ডেটায় কোনো Structure Break শনাক্ত হয়নি।"
            )

else:

    st.info(
        "Historical Data লোড করলে Candlestick Chart ও SMC Analysis দেখা যাবে।"
    )


st.divider()

st.caption(
    "DSE Smart Money Monitor | Version 4.0 | Development Build"
)
