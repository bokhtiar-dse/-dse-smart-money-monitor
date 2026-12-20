import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def resample_ohlcv(df: pd.DataFrame, tf_mode: str, custom_days: int = 10) -> pd.DataFrame:
    """
    Daily OHLCV ডেটাকে 1D, 1W, 1M অথবা Custom N-Trading-Days ক্যান্ডেলে রূপান্তর করে।
    """
    data = df.copy().sort_values("date").reset_index(drop=True)
    if tf_mode == "1D":
        return data

    agg_rules = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "volume": "sum",
    }

    if tf_mode == "1W":
        # DSE-এর সপ্তাহ সাধারণত রবি-বৃহঃ (শুক্রবার সপ্তাহ শেষ ধরে W-THU)
        resampled = (
            data.set_index("date")
            .resample("W-THU")
            .agg(agg_rules)
            .dropna(subset=["open", "high", "low", "close"])
            .reset_index()
        )
        return resampled

    if tf_mode == "1M":
        resampled = (
            data.set_index("date")
            .resample("ME")
            .agg(agg_rules)
            .dropna(subset=["open", "high", "low", "close"])
            .reset_index()
        )
        return resampled

    if tf_mode == "Custom":
        n = max(2, int(custom_days))
        data["group_id"] = np.arange(len(data)) // n
        resampled = (
            data.groupby("group_id", as_index=False)
            .agg(
                date=("date", "last"),
                open=("open", "first"),
                high=("high", "max"),
                low=("low", "min"),
                close=("close", "last"),
                volume=("volume", "sum"),
            )
            .drop(columns=["group_id"])
        )
        return resampled

    return data


def render_advanced_candlestick(chart_data: pd.DataFrame, symbol: str = "SQURPHARMA"):
    """
    1D/1W/1M/Custom Timeframe + 1M/3M/6M/1Y/Lifetime/Custom Range + Auto Fit চার্ট।
    """
    st.subheader(f"🕯️ {symbol} Interactive Candlestick Chart")

    if "chart_reset_counter" not in st.session_state:
        st.session_state["chart_reset_counter"] = 0

    # ১. কন্ট্রোল প্যানেল (Timeframe, Range, Auto Fit)
    col_tf, col_range, col_fit = st.columns([2, 2, 1])

    with col_tf:
        tf_choice = st.radio(
            "Candle Timeframe",
            options=["1D", "1W", "1M", "Custom"],
            horizontal=True,
            key=f"tf_{symbol}",
        )
        custom_tf_days = 10
        if tf_choice == "Custom":
            custom_tf_days = st.number_input(
                "Custom Candle Period (Trading Days)",
                min_value=2,
                max_value=250,
                value=10,
                step=1,
                key=f"custom_tf_{symbol}",
            )

    with col_range:
        range_choice = st.radio(
            "Chart Range",
            options=["1M", "3M", "6M", "1Y", "Lifetime", "Custom"],
            index=3,  # ডিফল্ট 1Y
            horizontal=True,
            key=f"range_{symbol}",
        )

    with col_fit:
        st.write("")
        st.write("")
        if st.button("🔄 Auto Fit / Reset Zoom", use_container_width=True, key=f"autofit_{symbol}"):
            st.session_state["chart_reset_counter"] += 1

    # ২. ক্যান্ডেল রিস্যাম্পলিং
    view_data = resample_ohlcv(chart_data, tf_choice, custom_tf_days)
    if view_data.empty:
        st.warning("নির্বাচিত Timeframe-এ দেখানোর মতো পর্যাপ্ত ক্যান্ডেল নেই।")
        return

    min_date = view_data["date"].min().date()
    max_date = view_data["date"].max().date()

    # ৩. দৃশ্যমান X-Axis রেঞ্জ নির্ধারণ
    if range_choice == "1M":
        visible_start = pd.Timestamp(max_date) - pd.DateOffset(months=1)
        visible_end = pd.Timestamp(max_date) + pd.Timedelta(days=2)
    elif range_choice == "3M":
        visible_start = pd.Timestamp(max_date) - pd.DateOffset(months=3)
        visible_end = pd.Timestamp(max_date) + pd.Timedelta(days=2)
    elif range_choice == "6M":
        visible_start = pd.Timestamp(max_date) - pd.DateOffset(months=6)
        visible_end = pd.Timestamp(max_date) + pd.Timedelta(days=2)
    elif range_choice == "1Y":
        visible_start = pd.Timestamp(max_date) - pd.DateOffset(years=1)
        visible_end = pd.Timestamp(max_date) + pd.Timedelta(days=2)
    elif range_choice == "Custom":
        c_start, c_end = st.columns(2)
        default_start = max(min_date, (pd.Timestamp(max_date) - pd.DateOffset(years=1)).date())
        with c_start:
            picked_start = st.date_input(
                "Start Date",
                value=default_start,
                min_value=min_date,
                max_value=max_date,
                key=f"start_date_{symbol}",
            )
        with c_end:
            picked_end = st.date_input(
                "End Date",
                value=max_date,
                min_value=min_date,
                max_value=max_date,
                key=f"end_date_{symbol}",
            )
        if picked_start > picked_end:
            st.error("Start Date অবশ্যই End Date-এর আগে বা সমান হতে হবে।")
            return
        visible_start = pd.Timestamp(picked_start)
        visible_end = pd.Timestamp(picked_end) + pd.Timedelta(days=1)
    else:  # Lifetime
        visible_start = pd.Timestamp(min_date)
        visible_end = pd.Timestamp(max_date) + pd.Timedelta(days=2)

    visible_start = max(pd.Timestamp(min_date), visible_start)

    # দৃশ্যমান রেঞ্জের ভেতরের High/Low দেখে Automatic Price Scale বের করা
    in_view = view_data[
        (view_data["date"] >= visible_start) & (view_data["date"] <= visible_end)
    ]
    if in_view.empty:
        in_view = view_data

    price_min = float(in_view["low"].min())
    price_max = float(in_view["high"].max())
    pad = (price_max - price_min) * 0.06 if price_max > price_min else price_max * 0.05
    y_range = [max(0, price_min - pad), price_max + pad]

    tf_label = f"{custom_tf_days}D Custom" if tf_choice == "Custom" else tf_choice
    st.caption(
        f"Timeframe: **{tf_label}** | Range: **{range_choice}** | "
        f"Visible Candles: **{len(in_view):,}** (Total: {len(view_data):,})"
    )

    # ৪. Plotly চার্ট তৈরি
    volume_colors = [
        "#089981" if c >= o else "#F23645"
        for o, c in zip(view_data["open"], view_data["close"])
    ]

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.035,
        row_heights=[0.78, 0.22],
    )

    fig.add_trace(
        go.Candlestick(
            x=view_data["date"],
            open=view_data["open"],
            high=view_data["high"],
            low=view_data["low"],
            close=view_data["close"],
            name=symbol,
            increasing_line_color="#089981",
            increasing_fillcolor="#089981",
            decreasing_line_color="#F23645",
            decreasing_fillcolor="#F23645",
            whiskerwidth=0.7,
        ),
        row=1,
        col=1,
    )

    if "volume" in view_data.columns:
        fig.add_trace(
            go.Bar(
                x=view_data["date"],
                y=view_data["volume"].fillna(0),
                marker_color=volume_colors,
                name="Volume",
                hovertemplate="Volume: %{y:,.0f}<extra></extra>",
            ),
            row=2,
            col=1,
        )

    fig.update_layout(
        title=dict(
            text=f"<b>{symbol} · DSE</b> — {tf_label} Candles ({range_choice})",
            x=0.02,
            font=dict(size=20, color="#F0F3FA"),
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
        bargap=0.18,  # Automatic candle width সামঞ্জস্য রাখে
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
        spikethickness=1,
    )

    dynamic_date_ticks = [
        dict(dtickrange=[None, 2 * 24 * 60 * 60 * 1000], value="%-d %b"),
        dict(dtickrange=[2 * 24 * 60 * 60 * 1000, 32 * 24 * 60 * 60 * 1000], value="%-d %b"),
        dict(dtickrange=[32 * 24 * 60 * 60 * 1000, 370 * 24 * 60 * 60 * 1000], value="%b\n%Y"),
        dict(dtickrange=[370 * 24 * 60 * 60 * 1000, None], value="%Y"),
    ]

    for row_idx in (1, 2):
        fig.update_xaxes(
            **common_axis,
            type="date",
            range=[visible_start, visible_end],
            rangeslider_visible=False,
            tickformatstops=dynamic_date_ticks,
            row=row_idx,
            col=1,
        )

    fig.update_yaxes(
        title=dict(text="Price (BDT)", font=dict(size=14, color="#F0F3FA")),
        side="right",
        range=y_range,
        autorange=False,
        fixedrange=False,
        **common_axis,
        row=1,
        col=1,
    )
    fig.update_yaxes(
        title=dict(text="Volume", font=dict(size=14, color="#F0F3FA")),
        side="right",
        autorange=True,
        fixedrange=False,
        **common_axis,
        row=2,
        col=1,
    )

    # Auto Fit চাপলে chart_reset_counter বদলে চার্টটি নতুন করে সঠিক রেঞ্জে ফিট হবে
    chart_key = f"candlestick_{symbol}_{tf_choice}_{custom_tf_days}_{range_choice}_{st.session_state['chart_reset_counter']}"

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "scrollZoom": True,
            "displaylogo": False,
            "responsive": True,
        },
        key=chart_key,
    )

    st.caption(
        "Mouse wheel: Zoom  |  Drag: Pan  |  Auto Fit / Reset Zoom: নির্বাচিত রেঞ্জে ফিরে যান"
    )
