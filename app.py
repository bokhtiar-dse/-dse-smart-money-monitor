import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go

from datetime import timezone
from plotly.subplots import make_subplots


# ============================================================
# DSE SMART MONEY MONITOR - VERSION 5.0
# ============================================================

st.set_page_config(
    page_title="DSE Smart Money Monitor",
    page_icon="📈",
    layout="wide"
)

st.title("🇧🇩 DSE Smart Money Monitor")
st.caption("Bangladesh Stock Market Analytics")

st.info(
    "Market Data: DSE / bdshare | Historical Data: StockNow. "
    "Data availability and publication delay depend on the source."
)


# ============================================================
# 1. DSE MARKET DATA
# ============================================================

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
        raise ValueError("DSE থেকে কোনো ডেটা পাওয়া যায়নি।")

    data_time = fetched_at(data)

    return data, market_status, data_time


st.subheader("Market Overview")

if st.button("🔄 Refresh Market Data"):
    st.cache_data.clear()
    st.rerun()

try:

    df, market_status, data_time = load_market_data()

    c1, c2, c3 = st.columns(3)

    c1.metric("Market Status", str(market_status))
    c2.metric("Listed Instruments", len(df))
    c3.metric("Data Source", "DSE / bdshare")

    if data_time:
        st.caption(
            "Fetched at UTC: "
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

except Exception as e:

    st.warning("DSE Market Data পাওয়া যায়নি।")
    st.caption(str(e))


# ============================================================
# 2. STOCKNOW HISTORICAL DATA
# ============================================================

def fetch_stocknow_history(symbol="SQURPHARMA"):

    url = (
        f"https://stocknow.com.bd/api/v1/"
        f"instruments/{symbol}/history"
    )

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://stocknow.com.bd/"
    }

    all_data = []

    session = requests.Session()

    batch_size = 400

    for batch in range(50):

        response = session.get(
            url,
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

        if isinstance(payload, dict):

            for key in (
                "data",
                "result",
                "history",
                "bars",
                "candles"
            ):
                if key in payload:
                    payload = payload[key]
                    break

        if not isinstance(payload, list):
            raise ValueError("StockNow JSON format পরিবর্তিত হয়েছে।")

        # Column format:
        # Open, High, Low, Close, Volume, Time

        if len(payload) != 6:
            raise ValueError(
                "StockNow থেকে প্রত্যাশিত ৬টি data array পাওয়া যায়নি।"
            )

        columns = []

        for item in payload:

            if not isinstance(item, list):
                raise ValueError("Invalid StockNow data array.")

            columns.append(item)

        if len(set(len(x) for x in columns)) != 1:
            raise ValueError("StockNow data array length mismatch.")

        page = pd.DataFrame({
            "open": columns[0],
            "high": columns[1],
            "low": columns[2],
            "close": columns[3],
            "volume": columns[4],
            "time": columns[5]
        })

        if page.empty:
            break

        for col in [
            "open",
            "high",
            "low",
            "close",
            "volume",
            "time"
        ]:
            page[col] = pd.to_numeric(
                page[col],
                errors="coerce"
            )

        timestamp = page["time"].dropna()

        if timestamp.empty:
            raise ValueError("Valid timestamp পাওয়া যায়নি।")

        unit = "ms" if timestamp.median() > 10**12 else "s"

        page["date"] = pd.to_datetime(
            page["time"],
            unit=unit,
            errors="coerce",
            utc=True
        ).dt.tz_convert(None)

        valid = (
            page["date"].notna()
            & page[["open", "high", "low", "close"]].notna().all(axis=1)
            & (page[["open", "high", "low", "close"]] > 0).all(axis=1)
            & (
                page["high"]
                >= page[["open", "close", "low"]].max(axis=1)
            )
            & (
                page["low"]
                <= page[["open", "close", "high"]].min(axis=1)
            )
        )

        page = page.loc[
            valid,
            [
                "date",
                "open",
                "high",
                "low",
                "close",
                "volume"
            ]
        ]

        if not page.empty:
            all_data.append(page)

        if len(columns[0]) < batch_size:
            break

    if not all_data:
        raise ValueError("কোনো বৈধ Historical OHLCV পাওয়া যায়নি।")

    result = pd.concat(
        all_data,
        ignore_index=True
    )

    result = (
        result
        .drop_duplicates(subset=["date"])
        .sort_values("date")
        .reset_index(drop=True)
    )

    result["volume"] = result["volume"].fillna(0)

    return result


# ============================================================
# 3. ATR
# ============================================================

def calculate_atr(data, period=14):

    previous_close = data["close"].shift(1)

    tr = pd.concat(
        [
            data["high"] - data["low"],
            (data["high"] - previous_close).abs(),
            (data["low"] - previous_close).abs()
        ],
        axis=1
    ).max(axis=1)

    return tr.rolling(
        period,
        min_periods=1
    ).mean()


# ============================================================
# 4. SWING HIGH / LOW
# ============================================================

def detect_swings(data, left=3, right=3):

    highs = []
    lows = []

    for i in range(left, len(data) - right):

        high_window = data["high"].iloc[
            i-left:i+right+1
        ]

        low_window = data["low"].iloc[
            i-left:i+right+1
        ]

        if data.loc[i, "high"] == high_window.max():

            highs.append({
                "index": i,
                "confirm_index": i + right,
                "date": data.loc[i, "date"],
                "price": float(data.loc[i, "high"])
            })

        if data.loc[i, "low"] == low_window.min():

            lows.append({
                "index": i,
                "confirm_index": i + right,
                "date": data.loc[i, "date"],
                "price": float(data.loc[i, "low"])
            })

    return highs, lows


# ============================================================
# 5. BOS / CHoCH
# ============================================================

def detect_structure(data, swing_highs, swing_lows):

    events = []

    highs_by_confirm = {}
    lows_by_confirm = {}

    for p in swing_highs:
        highs_by_confirm.setdefault(
            p["confirm_index"], []
        ).append(p)

    for p in swing_lows:
        lows_by_confirm.setdefault(
            p["confirm_index"], []
        ).append(p)

    last_high = None
    last_low = None

    broken_high = None
    broken_low = None

    trend = 0

    for i in range(len(data)):

        for p in highs_by_confirm.get(i, []):
            last_high = p

        for p in lows_by_confirm.get(i, []):
            last_low = p

        close = float(data.loc[i, "close"])

        if (
            last_high is not None
            and close > last_high["price"]
            and broken_high != last_high["index"]
        ):

            event = "CHoCH" if trend == -1 else "BOS"

            events.append({
                "Date": data.loc[i, "date"],
                "Type": event,
                "Direction": "Bullish",
                "Level": last_high["price"],
                "Close": close
            })

            trend = 1
            broken_high = last_high["index"]

        elif (
            last_low is not None
            and close < last_low["price"]
            and broken_low != last_low["index"]
        ):

            event = "CHoCH" if trend == 1 else "BOS"

            events.append({
                "Date": data.loc[i, "date"],
                "Type": event,
                "Direction": "Bearish",
                "Level": last_low["price"],
                "Close": close
            })

            trend = -1
            broken_low = last_low["index"]

    return events


# ============================================================
# 6. FAIR VALUE GAP
# ============================================================

def detect_fvg(data, atr, minimum_gap=0.10):

    zones = []

    for i in range(2, len(data)):

        current_atr = float(atr.iloc[i])

        if current_atr <= 0:
            continue

        # Bullish FVG

        lower = float(data.loc[i-2, "high"])
        upper = float(data.loc[i, "low"])

        gap = upper - lower

        if gap > 0 and gap >= current_atr * minimum_gap:

            future = data.iloc[i+1:]

            bullish_filled = (
                not future.empty
                and future["low"].min() <= lower
            )

            bullish_partial = (
                not future.empty
                and future["low"].min() < upper
                and not bullish_filled
            )

            if bullish_filled:
                status = "Filled"
            elif bullish_partial:
                status = "Partial"
            else:
                status = "Open"

            zones.append({
                "Date": data.loc[i, "date"],
                "Direction": "Bullish",
                "Lower": lower,
                "Upper": upper,
                "Status": status,
                "Formation Index": i
            })

        # Bearish FVG

        lower = float(data.loc[i, "high"])
        upper = float(data.loc[i-2, "low"])

        gap = upper - lower

        if gap > 0 and gap >= current_atr * minimum_gap:

            future = data.iloc[i+1:]

            bearish_filled = (
                not future.empty
                and future["high"].max() >= upper
            )

            bearish_partial = (
                not future.empty
                and future["high"].max() > lower
                and not bearish_filled
            )

            if bearish_filled:
                status = "Filled"
            elif bearish_partial:
                status = "Partial"
            else:
                status = "Open"

            zones.append({
                "Date": data.loc[i, "date"],
                "Direction": "Bearish",
                "Lower": lower,
                "Upper": upper,
                "Status": status,
                "Formation Index": i
            })

    return zones


# ============================================================
# 7. ORDER BLOCK
# ============================================================

def detect_order_blocks(data, events, lookback=12):

    zones = []
    used = set()

    for event in events:

        positions = data.index[
            data["date"] == event["Date"]
        ].tolist()

        if not positions:
            continue

        break_index = positions[0]

        direction = event["Direction"]

        start = max(0, break_index - lookback)

        candidate = None

        for j in range(break_index - 1, start - 1, -1):

            o = float(data.loc[j, "open"])
            c = float(data.loc[j, "close"])

            if direction == "Bullish" and c < o:
                candidate = j
                break

            if direction == "Bearish" and c > o:
                candidate = j
                break

        if candidate is None or candidate in used:
            continue

        used.add(candidate)

        if direction == "Bullish":

            lower = float(data.loc[candidate, "low"])
            upper = float(data.loc[candidate, "open"])

        else:

            lower = float(data.loc[candidate, "open"])
            upper = float(data.loc[candidate, "high"])

        future = data.iloc[break_index + 1:]

        if direction == "Bullish":
            invalid = (
                not future.empty
                and future["close"].min() < lower
            )
        else:
            invalid = (
                not future.empty
                and future["close"].max() > upper
            )

        zones.append({
            "Date": data.loc[candidate, "date"],
            "Direction": direction,
            "Lower": lower,
            "Upper": upper,
            "Status": "Invalidated" if invalid else "Active"
        })

    return zones


# ============================================================
# 8. SUPPLY / DEMAND ZONES
# ============================================================

def detect_supply_demand(data, swing_highs, swing_lows, atr):

    zones = []

    for p in swing_highs:

        i = p["index"]

        candle_range = (
            float(data.loc[i, "high"])
            - float(data.loc[i, "low"])
        )

        if candle_range > float(atr.iloc[i]) * 2.5:
            continue

        zones.append({
            "Date": data.loc[i, "date"],
            "Direction": "Supply",
            "Lower": float(data.loc[i, "low"]),
            "Upper": float(data.loc[i, "high"]),
            "Status": "Candidate"
        })

    for p in swing_lows:

        i = p["index"]

        candle_range = (
            float(data.loc[i, "high"])
            - float(data.loc[i, "low"])
        )

        if candle_range > float(atr.iloc[i]) * 2.5:
            continue

        zones.append({
            "Date": data.loc[i, "date"],
            "Direction": "Demand",
            "Lower": float(data.loc[i, "low"]),
            "Upper": float(data.loc[i, "high"]),
            "Status": "Candidate"
        })

    return zones


# ============================================================
# 9. CHART INPUT
# ============================================================

st.divider()

st.header("📊 Historical Chart & Smart Money Analysis")

symbol = st.text_input(
    "Trading Code",
    value="SQURPHARMA"
).strip().upper()

if "history_v5" not in st.session_state:
    st.session_state["history_v5"] = None

if st.button("📥 Load Historical Data", type="primary"):

    try:

        with st.spinner("Historical OHLCV লোড হচ্ছে..."):

            history = fetch_stocknow_history(symbol)

        st.session_state["history_v5"] = history
        st.session_state["history_symbol_v5"] = symbol

        st.success(
            f"{len(history):,}টি Daily Candle পাওয়া গেছে।"
        )

    except Exception as e:

        st.error("Historical Data লোড করা যায়নি।")
        st.code(str(e))


history = st.session_state.get("history_v5")

if history is not None and not history.empty:

    chart_data = history.copy()

    chart_data = chart_data.sort_values(
        "date"
    ).reset_index(drop=True)

    if len(chart_data) < 30:
        st.warning("আরও বেশি Historical Candle থাকলে SMC Analysis উন্নত হবে।")

    atr = calculate_atr(chart_data)

    swing_highs, swing_lows = detect_swings(
        chart_data,
        left=3,
        right=3
    )

    structure_events = detect_structure(
        chart_data,
        swing_highs,
        swing_lows
    )

    fvg_zones = detect_fvg(
        chart_data,
        atr
    )

    order_blocks = detect_order_blocks(
        chart_data,
        structure_events
    )

    sd_zones = detect_supply_demand(
        chart_data,
        swing_highs,
        swing_lows,
        atr
    )


    # ========================================================
    # 10. CHART FILTERS
    # ========================================================

    st.subheader("Chart Layers")

    col1, col2, col3, col4 = st.columns(4)

    show_bull_fvg = col1.checkbox(
        "Bullish FVG",
        value=True
    )

    show_bear_fvg = col2.checkbox(
        "Bearish FVG",
        value=True
    )

    show_ob = col3.checkbox(
        "Order Blocks",
        value=True
    )

    show_sd = col4.checkbox(
        "Supply / Demand",
        value=True
    )

    col5, col6, col7 = st.columns(3)

    show_partial = col5.checkbox(
        "Partial FVG",
        value=True
    )

    show_filled = col6.checkbox(
        "Filled FVG",
        value=False
    )

    show_structure = col7.checkbox(
        "BOS / CHoCH",
        value=True
    )

    max_zones = st.slider(
        "প্রতি Layer-এ সর্বোচ্চ Zone",
        min_value=1,
        max_value=10,
        value=4
    )


    # ========================================================
    # 11. PREPARE CHART
    # ========================================================

    plot_data = chart_data.tail(1500).copy()

    first_date = plot_data["date"].min()
    last_date = plot_data["date"].max()

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.035,
        row_heights=[0.78, 0.22]
    )

    volume_colors = [
        "#26A69A" if c >= o else "#EF5350"
        for o, c in zip(
            plot_data["open"],
            plot_data["close"]
        )
    ]

    # Candlestick

    fig.add_trace(
        go.Candlestick(
            x=plot_data["date"],
            open=plot_data["open"],
            high=plot_data["high"],
            low=plot_data["low"],
            close=plot_data["close"],
            name=symbol,
            increasing_line_color="#26A69A",
            increasing_fillcolor="#26A69A",
            decreasing_line_color="#EF5350",
            decreasing_fillcolor="#EF5350"
        ),
        row=1,
        col=1
    )

    # Volume

    fig.add_trace(
        go.Bar(
            x=plot_data["date"],
            y=plot_data["volume"],
            marker_color=volume_colors,
            name="Volume"
        ),
        row=2,
        col=1
    )


    # ========================================================
    # 12. SUPPLY / DEMAND ZONES
    # ========================================================

    if show_sd:

        visible_sd = sorted(
            sd_zones,
            key=lambda x: x["Date"]
        )[-max_zones * 2:]

        for zone in visible_sd:

            if zone["Date"] < first_date:
                continue

            if zone["Direction"] == "Supply":

                color = "#EF5350"
                fill = "rgba(239,83,80,0.10)"

            else:

                color = "#42A5F5"
                fill = "rgba(66,165,245,0.12)"

            fig.add_shape(
                type="rect",
                x0=zone["Date"],
                x1=last_date,
                y0=zone["Lower"],
                y1=zone["Upper"],
                fillcolor=fill,
                line=dict(
                    color=color,
                    width=1
                ),
                layer="below",
                row=1,
                col=1
            )


    # ========================================================
    # 13. ORDER BLOCK ZONES
    # ========================================================

    if show_ob:

        active_obs = [
            z for z in order_blocks
            if z["Status"] == "Active"
        ][-max_zones:]

        for zone in active_obs:

            if zone["Date"] < first_date:
                continue

            if zone["Direction"] == "Bullish":

                color = "#00C853"
                fill = "rgba(0,200,83,0.16)"

            else:

                color = "#FF1744"
                fill = "rgba(255,23,68,0.16)"

            fig.add_shape(
                type="rect",
                x0=zone["Date"],
                x1=last_date,
                y0=zone["Lower"],
                y1=zone["Upper"],
                fillcolor=fill,
                line=dict(
                    color=color,
                    width=1.5
                ),
                layer="below",
                row=1,
                col=1
            )


    # ========================================================
    # 14. FAIR VALUE GAP ZONES
    # ========================================================

    visible_fvg = []

    for zone in fvg_zones:

        if zone["Direction"] == "Bullish" and not show_bull_fvg:
            continue

        if zone["Direction"] == "Bearish" and not show_bear_fvg:
            continue

        if zone["Status"] == "Partial" and not show_partial:
            continue

        if zone["Status"] == "Filled" and not show_filled:
            continue

        visible_fvg.append(zone)

    open_fvg = [
        z for z in visible_fvg
        if z["Status"] == "Open"
    ][-max_zones * 2:]

    partial_fvg = [
        z for z in visible_fvg
        if z["Status"] == "Partial"
    ][-max_zones:]

    filled_fvg = [
        z for z in visible_fvg
        if z["Status"] == "Filled"
    ][-max_zones:]

    visible_fvg = open_fvg + partial_fvg + filled_fvg

    for zone in visible_fvg:

        if zone["Date"] < first_date:
            continue

        bullish = zone["Direction"] == "Bullish"

        if bullish:

            color = "#00E5A8"

            fill = (
                "rgba(0,229,168,0.16)"
                if zone["Status"] == "Open"
                else "rgba(0,229,168,0.07)"
            )

        else:

            color = "#FF4560"

            fill = (
                "rgba(255,69,96,0.16)"
                if zone["Status"] == "Open"
                else "rgba(255,69,96,0.07)"
            )

        x_end = last_date

        if zone["Status"] == "Filled":

            formation_index = zone["Formation Index"]

            future = chart_data.iloc[
                formation_index + 1:
            ]

            if bullish:

                filled_rows = future[
                    future["low"] <= zone["Lower"]
                ]

            else:

                filled_rows = future[
                    future["high"] >= zone["Upper"]
                ]

            if not filled_rows.empty:
                x_end = filled_rows.iloc[0]["date"]

        fig.add_shape(
            type="rect",
            x0=zone["Date"],
            x1=x_end,
            y0=zone["Lower"],
            y1=zone["Upper"],
            fillcolor=fill,
            line=dict(
                color=color,
                width=1.3
            ),
            layer="below",
            row=1,
            col=1
        )


    # ========================================================
    # 15. BOS / CHoCH LABELS
    # ========================================================

    if show_structure:

        for event in structure_events[-60:]:

            if event["Date"] < first_date:
                continue

            bullish = event["Direction"] == "Bullish"

            color = "#00E5A8" if bullish else "#FF4560"

            marker = (
                "triangle-up"
                if bullish
                else "triangle-down"
            )

            fig.add_trace(
                go.Scatter(
                    x=[event["Date"]],
                    y=[event["Close"]],
                    mode="markers+text",
                    marker=dict(
                        symbol=marker,
                        size=8,
                        color=color
                    ),
                    text=[event["Type"]],
                    textposition=(
                        "top center"
                        if bullish
                        else "bottom center"
                    ),
                    textfont=dict(
                        size=9,
                        color=color
                    ),
                    showlegend=False,
                    hovertemplate=(
                        "%{x|%Y-%m-%d}"
                        "<br>Price: %{y:.2f}"
                        "<extra></extra>"
                    )
                ),
                row=1,
                col=1
            )


    # ========================================================
    # 16. CHART DESIGN
    # ========================================================

    fig.update_layout(
        title=dict(
            text=f"<b>{symbol}</b> · Daily Candlestick / SMC",
            x=0.02,
            font=dict(
                size=19,
                color="#E8EDF5"
            )
        ),
        template="plotly_dark",
        paper_bgcolor="#131722",
        plot_bgcolor="#131722",
        font=dict(
            family="Arial",
            size=12,
            color="#DCE3ED"
        ),
        height=800,
        hovermode="x unified",
        dragmode="pan",
        margin=dict(
            l=20,
            r=80,
            t=65,
            b=35
        ),
        showlegend=False,
        uirevision=f"{symbol}-v5"
    )

    axis_style = dict(
        showgrid=True,
        gridcolor="#29313D",
        zeroline=False,
        showline=True,
        linecolor="#465160",
        fixedrange=False,
        tickfont=dict(
            size=11,
            color="#C5CEDA"
        )
    )

    fig.update_xaxes(
        **axis_style,
        type="date",
        rangeslider_visible=False,
        row=1,
        col=1
    )

    fig.update_xaxes(
        **axis_style,
        type="date",
        rangeslider_visible=False,
        row=2,
        col=1
    )

    fig.update_yaxes(
        **axis_style,
        title_text="Price (BDT)",
        side="right",
        row=1,
        col=1
    )

    fig.update_yaxes(
        **axis_style,
        title_text="Volume",
        side="right",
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
            "doubleClick": "reset+autosize",
            "modeBarButtonsToAdd": [
                "zoom2d",
                "pan2d",
                "resetScale2d"
            ]
        },
        key=f"{symbol}_v5_chart"
    )

    st.caption(
        "Green = Bullish FVG / Bullish OB | "
        "Red = Bearish FVG / Bearish OB | "
        "Blue = Demand | Red/Pink = Supply"
    )


    # ========================================================
    # 17. SMC DASHBOARD
    # ========================================================

    st.divider()

    st.subheader("📌 Smart Money Dashboard")

    open_count = sum(
        1 for z in fvg_zones
        if z["Status"] == "Open"
    )

    partial_count = sum(
        1 for z in fvg_zones
        if z["Status"] == "Partial"
    )

    filled_count = sum(
        1 for z in fvg_zones
        if z["Status"] == "Filled"
    )

    d1, d2, d3, d4 = st.columns(4)

    d1.metric("Open FVG", open_count)
    d2.metric("Partial FVG", partial_count)
    d3.metric("Filled FVG", filled_count)
    d4.metric("BOS / CHoCH", len(structure_events))


    # ========================================================
    # 18. DETAIL TABLES
    # ========================================================

    with st.expander("📦 FVG Details"):

        if fvg_zones:

            fvg_df = pd.DataFrame(fvg_zones)

            fvg_df = fvg_df.drop(
                columns=["Formation Index"],
                errors="ignore"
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

            st.info("FVG পাওয়া যায়নি।")


    with st.expander("🧱 Order Block Details"):

        if order_blocks:

            st.dataframe(
                pd.DataFrame(order_blocks).sort_values(
                    "Date",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("Order Block পাওয়া যায়নি।")


    with st.expander("🟦 Supply / Demand Details"):

        if sd_zones:

            st.dataframe(
                pd.DataFrame(sd_zones).sort_values(
                    "Date",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("Supply / Demand Zone পাওয়া যায়নি।")


    with st.expander("📈 BOS / CHoCH Details"):

        if structure_events:

            st.dataframe(
                pd.DataFrame(structure_events).sort_values(
                    "Date",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("কোনো Structure Break পাওয়া যায়নি।")


    with st.expander("🔺 Swing High / Swing Low"):

        swing_rows = []

        for p in swing_highs:

            swing_rows.append({
                "Date": p["date"],
                "Type": "Swing High",
                "Price": p["price"],
                "Confirmation Date": chart_data.loc[
                    p["confirm_index"],
                    "date"
                ]
            })

        for p in swing_lows:

            swing_rows.append({
                "Date": p["date"],
                "Type": "Swing Low",
                "Price": p["price"],
                "Confirmation Date": chart_data.loc[
                    p["confirm_index"],
                    "date"
                ]
            })

        if swing_rows:

            st.dataframe(
                pd.DataFrame(swing_rows).sort_values(
                    "Date",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("Swing point পাওয়া যায়নি।")


    st.warning(
        "এটি Daily OHLCV-ভিত্তিক প্রাথমিক rule-based SMC Engine। "
        "এটি institutional order flow নিশ্চিত করে না এবং "
        "কোনো নিশ্চিত buy/sell signal নয়।"
    )

else:

    st.info(
        "প্রথমে Trading Code লিখে Load Historical Data চাপো।"
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "DSE Smart Money Monitor | Version 5.0 | Development Build"
)
