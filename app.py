import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st


def resample_ohlcv(df: pd.DataFrame, tf_mode: str, custom_days: int = 10) -> pd.DataFrame:
    data = df.copy().sort_values("date").reset_index(drop=True)
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data = data.dropna(subset=["date", "open", "high", "low", "close"])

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
        return (
            data.set_index("date")
            .resample("W-THU")
            .agg(agg_rules)
            .dropna(subset=["open", "high", "low", "close"])
            .reset_index()
        )

    if tf_mode == "1M":
        return (
            data.set_index("date")
            .resample("ME")
            .agg(agg_rules)
            .dropna(subset=["open", "high", "low", "close"])
            .reset_index()
        )

    n = max(2, int(custom_days))
    data["grp"] = np.arange(len(data)) // n
    return (
        data.groupby("grp", as_index=False)
        .agg(
            date=("date", "last"),
            open=("open", "first"),
            high=("high", "max"),
            low=("low", "min"),
            close=("close", "last"),
            volume=("volume", "sum"),
        )
        .drop(columns=["grp"])
    )


def render_candlestick_section(chart_data: pd.DataFrame, symbol: str = "SQURPHARMA"):
    st.subheader(f"🕯️ {symbol} Candlestick Chart")

    reset_key = f"reset_{symbol}"
    if reset_key not in st.session_state:
        st.session_state[reset_key] = 0

    c1, c2, c3 = st.columns([2, 2, 1])
    with c1:
        tf_mode = st.radio("Candle Timeframe", ["1D", "1W", "1M", "Custom"], horizontal=True)
        custom_days = 10
        if tf_mode == "Custom":
            custom_days = st.number_input("Custom Candle (Trading Days)", min_value=2, max_value=250, value=10)

    with c2:
        range_mode = st.radio("Chart Range", ["1M", "3M", "6M", "1Y", "Lifetime", "Custom"], index=3, horizontal=True)

    with c3:
        st.write("")
        if st.button("Auto Fit"):
            st.session_state[reset_key] += 1

    view_df = resample_ohlcv(chart_data, tf_mode, custom_days)
    if view_df.empty:
        st.warning("এই Timeframe-এ কোনো ক্যান্ডেল নেই।")
        return

    max_ts = view_df["date"].max()
    min_ts = view_df["date"].min()

    if range_mode == "1M":
        start_ts = max_ts - pd.DateOffset(months=1)
    elif range_mode == "3M":
        start_ts = max_ts - pd.DateOffset(months=3)
    elif range_mode == "6M":
        start_ts = max_ts - pd.DateOffset(months=6)
    elif range_mode == "1Y":
        start_ts = max_ts - pd.DateOffset(years=1)
    elif range_mode == "Custom":
        d1, d2 = st.columns(2)
        start_d = d1.date_input("Start Date", value=max(min_ts.date(), (max_ts - pd.DateOffset(years=1)).date()))
        end_d = d2.date_input("End Date", value=max_ts.date())
        if start_d > end_d:
            st.error("Start Date অবশ্যই End Date-এর আগে হতে হবে।")
            return
        start_ts, max_ts = pd.Timestamp(start_d), pd.Timestamp(end_d)
    else:
        start_ts = min_ts

    start_ts = max(min_ts, start_ts)
    end_ts = max_ts + pd.Timedelta(days=2)

    sub = view_df[(view_df["date"] >= start_ts) & (view_df["date"] <= end_ts)]
    if sub.empty:
        sub = view_df

    y_low = float(sub["low"].min())
    y_high = float(sub["high"].max())
    pad = (y_high - y_low) * 0.06 if y_high > y_low else max(1.0, y_high * 0.05)

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.04, row_heights=[0.78, 0.22])
    fig.add_trace(
        go.Candlestick(
            x=view_df["date"],
            open=view_df["open"],
            high=view_df["high"],
            low=view_df["low"],
            close=view_df["close"],
            name=symbol,
        ),
        row=1,
        col=1,
    )
    if "volume" in view_df.columns:
        fig.add_trace(
            go.Bar(x=view_df["date"], y=view_df["volume"].fillna(0), name="Volume"),
            row=2,
            col=1,
        )

    fig.update_layout(template="plotly_dark", height=760, dragmode="pan", showlegend=False)
    fig.update_xaxes(range=[start_ts, end_ts], rangeslider_visible=False)
    fig.update_yaxes(range=[max(0.0, y_low - pad), y_high + pad], autorange=False, row=1, col=1)
    fig.update_yaxes(autorange=True, row=2, col=1)

    st.plotly_chart(
        fig,
        config={"scrollZoom": True, "displaylogo": False},
        key=f"chart_{symbol}_{tf_mode}_{custom_days}_{range_mode}_{st.session_state[reset_key]}",
    )
