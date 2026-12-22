import streamlit as st
import pandas as pd
import numpy as np
from smc_backtest import run_smc_backtest

st.set_page_config(page_title="DSE SMC Backtest", page_icon="🧪", layout="wide")
st.title("🧪 DSE Smart Money Backtest")
st.caption("Causal, long-only SMC research test | Daily OHLCV | No look-ahead by confirmed pivots")

data = st.session_state.get("historical_data", pd.DataFrame())
if data is None or data.empty:
    data = st.session_state.get("raw_historical_data", pd.DataFrame())

if data is None or data.empty:
    st.warning("প্রথমে মূল DSE Smart Money Monitor পেজে গিয়ে একটি শেয়ারের Historical Market Data load করুন। তারপর এই পেজে আসুন।")
    st.stop()

symbol = st.session_state.get("selected_symbol", "Selected Share")
st.write(f"**Selected Security:** {symbol} | **Valid rows loaded:** {len(data):,}")

with st.expander("SMC Backtest Settings", expanded=True):
    c1,c2,c3 = st.columns(3)
    left = c1.number_input("Pivot left bars", min_value=2, max_value=10, value=3, step=1)
    right = c2.number_input("Pivot right confirmation bars", min_value=2, max_value=10, value=3, step=1)
    ob = c3.number_input("Order Block lookback", min_value=3, max_value=30, value=12, step=1)
    c4,c5,c6 = st.columns(3)
    sweep = c4.number_input("Sweep validity window (bars)", min_value=2, max_value=30, value=10, step=1)
    disp = c5.number_input("Displacement range multiple", min_value=1.0, max_value=3.0, value=1.25, step=0.05)
    target = c6.number_input("Target (R multiple)", min_value=1.0, max_value=5.0, value=2.0, step=0.25)
    c7,c8 = st.columns(2)
    holding = c7.number_input("Maximum holding (sessions)", min_value=5, max_value=90, value=30, step=5)
    fee = c8.number_input("Brokerage + fees per side (%)", min_value=0.0, max_value=2.0, value=0.40, step=0.05,
                          help="Default 0.40% is an illustrative assumption. Replace with your actual total cost per side.")

st.info("Entry rule: confirmed bullish liquidity sweep + bullish BOS/CHoCH + displacement + prior bearish-candle Order Block as the stop reference. Entry is next session open after the confirmed signal; this version does not wait for an OB retest. Long-only. This is a simplified mechanical SMC definition.")
if st.button("Run Causal SMC Backtest", type="primary"):
    with st.spinner("Recomputing confirmed pivots, sweeps, structure breaks and OBs through historical candles..."):
        result = run_smc_backtest(data, pivot_left=left, pivot_right=right,
            ob_lookback=ob, sweep_window=sweep, displacement_multiple=disp,
            target_r=target, max_holding=holding, fee_pct_per_side=fee)
    summary = result.get("summary", {})
    trades = result.get("trades", pd.DataFrame())
    st.session_state["smc_backtest_result"] = result
    if trades.empty:
        st.warning(summary.get("warning", "No qualifying SMC setups found."))
    else:
        st.success(f"SMC Backtest completed: {len(trades)} trades.")
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Win Rate", f'{summary.get("win_rate_pct",0):.1f}%')
        m2.metric("Profit Factor", f'{summary.get("profit_factor",0):.2f}')
        m3.metric("Net Strategy Return", f'{summary.get("net_equity_return_pct",0):.2f}%')
        m4.metric("Max Drawdown", f'{summary.get("max_drawdown_pct",0):.2f}%')
        m5,m6,m7,m8 = st.columns(4)
        m5.metric("Average R", f'{summary.get("average_r",0):.2f}')
        m6.metric("Average Holding", f'{summary.get("average_holding_candles",0):.1f} sessions')
        m7.metric("Trades", str(summary.get("trade_count",0)))
        m8.metric("Fee per side", f'{summary.get("fee_pct_per_side",0):.2f}%')
        st.caption(f'Sample: {summary.get("sample_start")} to {summary.get("sample_end")}. {summary.get("warning","")}')
        st.dataframe(trades.sort_values("Entry Date", ascending=False), use_container_width=True, hide_index=True)
        if not result.get("equity", pd.DataFrame()).empty:
            st.line_chart(result["equity"].set_index("Date")["Equity"])
        st.download_button("Download SMC Backtest CSV", trades.to_csv(index=False).encode("utf-8"),
            file_name=f"{symbol}_smc_backtest.csv", mime="text/csv")
else:
    previous = st.session_state.get("smc_backtest_result")
    if previous and not previous.get("trades", pd.DataFrame()).empty:
        st.caption("Last completed SMC backtest result")
        st.dataframe(previous["trades"].sort_values("Entry Date", ascending=False), use_container_width=True, hide_index=True)

st.warning("গুরুত্বপূর্ণ সীমাবদ্ধতা: এটি সম্পূর্ণ discretionary SMC নয়; নিয়মভিত্তিক proxy। Daily OHLC দিয়ে intraday execution, circuit-lock queue, partial fills, price bands, corporate-action adjustment ও survivorship bias পুরোপুরি model করা হয়নি। ফলাফল বাস্তব ট্রেডিংয়ের নিশ্চয়তা নয়।")
