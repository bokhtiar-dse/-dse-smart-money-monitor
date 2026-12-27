import streamlit as st
import pandas as pd

from smc_core import run_standard_smc_core
from smc_backtest import run_smc_backtest
from storage import load_supabase_history, load_r2_history, get_active_share_symbols

st.set_page_config(page_title="Universal SMC Engine", page_icon="🧭", layout="wide")
st.title("🧭 Universal SMC Engine")
st.caption("একটি Standard SMC analysis core • Causal structure • Daily OHLCV")

st.info(
    "এই পেজে শুধু Universal SMC Core চালানো হবে। এখানে Custom SMC, Core 7/7 filter, "
    "Traditional-vs-Custom comparison বা আলাদা position-sizing engine নেই। "
    "Structure, FVG, Liquidity, Order Block এবং Premium/Discount আলাদাভাবে দেখানো হবে।"
)

@st.cache_data(ttl=300, show_spinner=False)
def load_symbol(symbol):
    errors = []
    for label, loader in (("Supabase", load_supabase_history), ("B2 archive", load_r2_history)):
        try:
            data = loader(symbol)
            if data is not None and not data.empty:
                return data.copy(), label, errors
        except Exception as exc:
            errors.append(f"{label}: {type(exc).__name__}: {exc}")
    return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"]), "None", errors

try:
    symbols = sorted(set(str(s).upper() for s in get_active_share_symbols() if s))
except Exception as exc:
    symbols = []
    st.error(f"DSE share registry load failed: {type(exc).__name__}: {exc}")

if not symbols:
    st.error("Active DSE share list পাওয়া যায়নি। Supabase share_universe registry পরীক্ষা করুন।")
    st.stop()

symbol = st.selectbox("DSE Share", symbols)
with st.expander("Universal SMC Core settings", expanded=True):
    c1, c2, c3 = st.columns(3)
    pivot_left = c1.number_input("Pivot left bars", min_value=1, max_value=10, value=3, step=1)
    pivot_right = c2.number_input("Pivot confirmation bars", min_value=1, max_value=10, value=3, step=1)
    liquidity_lookback = c3.number_input("Liquidity lookback", min_value=3, max_value=100, value=20, step=1)
    c4, c5, c6 = st.columns(3)
    equal_tolerance = c4.number_input("EQH/EQL tolerance (%)", min_value=0.01, max_value=2.0, value=0.15, step=0.01)
    ob_lookback = c5.number_input("Order Block lookback", min_value=1, max_value=50, value=12, step=1)
    dealing_lookback = c6.number_input("Dealing range lookback", min_value=5, max_value=200, value=50, step=5)
    st.caption("EQH/EQL tolerance ও rolling dealing-range lookback configurable research parameters; এগুলো Universal SMC-এর স্থায়ী/অনুমোদিত threshold দাবি করে না।")

if st.button("Run Universal SMC Engine", type="primary"):
    with st.spinner(f"{symbol} historical candles load ও analyze করা হচ্ছে..."):
        raw, source, errors = load_symbol(symbol)
        if raw.empty:
            st.error(f"{symbol}-এর historical OHLCV পাওয়া যায়নি।")
            for err in errors:
                st.warning(err)
            st.stop()

        data = raw.copy()
        data["Date"] = pd.to_datetime(data["Date"], errors="coerce", utc=True)
        for col in ["Open", "High", "Low", "Close", "Volume"]:
            data[col] = pd.to_numeric(data[col], errors="coerce")
        # Keep source rows for visibility; the core performs its own validation.
        data = data.dropna(subset=["Date"]).sort_values("Date").reset_index(drop=True)
        result = run_standard_smc_core(
            data,
            pivot_left=int(pivot_left),
            pivot_right=int(pivot_right),
            liquidity_lookback=int(liquidity_lookback),
            equal_level_tolerance_pct=float(equal_tolerance),
            ob_lookback=int(ob_lookback),
            dealing_range_lookback=int(dealing_lookback),
        )
        st.session_state["universal_smc_result"] = result
        st.session_state["universal_smc_meta"] = {
            "symbol": symbol, "source": source, "input_rows": len(data),
            "first_date": str(data["Date"].min().date()),
            "last_date": str(data["Date"].max().date()),
        }

result = st.session_state.get("universal_smc_result")
meta = st.session_state.get("universal_smc_meta", {})
if result and meta.get("symbol") == symbol:
    x = result["ohlcv"]
    structure = result["structure"]
    fvg = result["fvg"]
    liquidity = result["liquidity"]
    obs = result["order_blocks"]
    zones = result["supply_demand_zones"]
    demand_zones = zones.loc[zones["Zone Type"] == "Demand"] if not zones.empty else zones
    supply_zones = zones.loc[zones["Zone Type"] == "Supply"] if not zones.empty else zones
    qualified_7 = zones.loc[zones["Core Qualification"] == "7/7 Qualified"] if not zones.empty and "Core Qualification" in zones.columns else zones
    non_7 = zones.loc[zones["Core Qualification"] != "7/7 Qualified"] if not zones.empty and "Core Qualification" in zones.columns else zones
    pd_state = result["premium_discount"]

    # Compact first-screen summary: run status, dataset, counts and Premium/Discount together.
    st.success(f"Universal SMC analysis completed for {symbol}.")
    st.caption(
        f"Source: {meta.get('source')} · Input rows: {meta.get('input_rows'):,} · "
        f"Validated core candles: {len(x):,} · {meta.get('first_date')} to {meta.get('last_date')}"
    )

    st.subheader("Analysis Summary")
    st.markdown("**A. Market Structure & SMC Components**")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Confirmed Structure Bars", len(structure))
    m2.metric("BOS Events", int(structure["BOS"].sum()) if not structure.empty else 0)
    m3.metric("CHoCH Events", int(structure["CHoCH"].sum()) if not structure.empty else 0)
    m4.metric("FVGs", len(fvg))
    m5.metric("Order Blocks", len(obs))
    st.markdown("**B. Demand/Supply Zone Detection & 7/7 Qualification**")
    z1, z2, z3, z4 = st.columns(4)
    z1.metric("Demand Zones", len(demand_zones))
    z2.metric("Supply Zones", len(supply_zones))
    z3.metric("7/7 Qualified Zones", len(qualified_7))
    z4.metric("Non-7/7 Zones", len(non_7))

    st.markdown("**C. Historical 7/7 Backward–Forward Test Results**")
    st.info("**Entry/Exit Logic:** Standard SMC Entry Setup তৈরি করবে এবং Standard SMC Exit Rule অনুসরণ করবে। তবে Entry নেওয়ার আগে Zone-কে অবশ্যই Formation-এর সময় 7/7 Core Qualification পেতে হবে। Zone 7/7 না হলে Entry নেওয়া যাবে না। 7/7 হলো বাধ্যতামূলক qualification gate—এটি নিজে Entry Signal নয়।")
    st.caption("এই অংশে সব শনাক্ত Zone-এর মধ্যে 7/7 at Formation Zone-গুলোর পরবর্তী price movement-এর গড় দেখানো হয়; এটি trade return বা Win Rate নয়।")

    st.markdown("**C1. Historical SMC Trade Backtest — Formation-time 7/7 Gate**")
    st.caption("Standard SMC baseline-এর Entry/Exit setup অপরিবর্তিত। শুধু নির্বাচিত Bullish Order Block-টি যদি Formation-এর সময় 7/7 Demand Zone-এর Base-এর সঙ্গে মিলে, তবেই Entry অনুমোদিত হবে।")
    if st.button("Run Standard SMC + 7/7 Gate Backtest", type="primary"):
        qualified_demand = zones.loc[
            (zones["Zone Type"] == "Demand") &
            (pd.to_numeric(zones["Core Score"], errors="coerce") == 7)
        ].copy() if not zones.empty else pd.DataFrame()

        def formation_7of7_gate(signal_i, ob_i, candles):
            # Only zones already confirmed by the signal candle are eligible.
            signal_date = pd.Timestamp(candles["Date"].iloc[signal_i])
            ob_date = pd.Timestamp(candles["Date"].iloc[ob_i])
            eligible = qualified_demand[
                (pd.to_datetime(qualified_demand["Zone Date"], utc=True) <= signal_date) &
                (pd.to_datetime(qualified_demand["Base Start"], utc=True) <= ob_date) &
                (pd.to_datetime(qualified_demand["Base End"], utc=True) >= ob_date)
            ]
            return not eligible.empty

        with st.spinner("Standard SMC setup অপরিবর্তিত রেখে Formation-time 7/7 gate-সহ historical trade test চলছে..."):
            trade_result = run_smc_backtest(
                x,
                pivot_left=int(pivot_left),
                pivot_right=int(pivot_right),
                ob_lookback=int(ob_lookback),
                sweep_window=10,
                displacement_multiple=1.25,
                target_r=2.0,
                max_holding=30,
                fee_pct_per_side=0.40,
                entry_allowed=formation_7of7_gate,
            )
        st.session_state["universal_smc_7of7_trade_result"] = trade_result
        st.session_state["universal_smc_7of7_trade_symbol"] = symbol

    trade_result = st.session_state.get("universal_smc_7of7_trade_result")
    if trade_result and st.session_state.get("universal_smc_7of7_trade_symbol") == symbol:
        trade_summary = trade_result.get("summary", {})
        trade_rows = trade_result.get("trades", pd.DataFrame())
        diag = trade_result.get("signal_diagnostics", {})
        t1, t2, t3, t4 = st.columns(4)
        t1.metric("Raw SMC Setups", diag.get("raw_setup_signals", 0))
        t2.metric("Rejected: Not 7/7", diag.get("filter_rejected_signals", 0))
        t3.metric("7/7 Gate Passed", diag.get("filter_passed_signals", 0))
        t4.metric("Executed Trades", trade_summary.get("trade_count", 0))

        # Always display both key performance metrics; use an em dash when no trade sample exists.
        has_trades = not trade_rows.empty
        r1, r2, r3, r4, r5 = st.columns(5)
        r1.metric("Win Rate", f'{trade_summary.get("win_rate_pct", 0):.1f}%' if has_trades else "—")
        r2.metric("Profit Factor (PF)", f'{trade_summary.get("profit_factor", 0):.2f}' if has_trades else "—")
        r3.metric("Net Strategy Return", f'{trade_summary.get("net_equity_return_pct", 0):.2f}%' if has_trades else "—")
        r4.metric("Max Drawdown", f'{trade_summary.get("max_drawdown_pct", 0):.2f}%' if has_trades else "—")
        r5.metric("Average R", f'{trade_summary.get("average_r", 0):.2f}' if has_trades else "—")
        if has_trades:
            st.dataframe(trade_rows.sort_values("Entry Date", ascending=False), use_container_width=True, hide_index=True)
            st.download_button("Download 7/7-gated SMC Trade Log CSV", trade_rows.to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_smc_7of7_trade_log.csv", mime="text/csv")
        else:
            st.warning(trade_summary.get("warning", "এই ডেটায় Formation-time 7/7 gate পাস করা কোনো SMC trade পাওয়া যায়নি।"))
        st.caption("Backtest baseline: next-session-open entry; OB-low stop with existing buffer; 2R target; existing bearish-structure / max-holding exit; stop-first when SL and TP hit in the same daily candle; 0.40% fee per side; fixed 1% equity risk per trade. এটি research proxy, সম্পূর্ণ discretionary SMC execution নয়.")
        st.warning("7/7 gate-এর score বর্তমান Universal SMC zone detector-এর formation score থেকে এসেছে। Gap Theory-এর পূর্ণ অনুমোদিত formula এখনো detector-এ সম্পূর্ণ যুক্ত নয়; তাই এই ফলাফলকে চূড়ান্ত Rule Book validation বলা যাবে না।")

    a1, a2, a3, a4, a5 = st.columns(5)
    a1.metric("Total Zones Tested", len(zones))
    a2.metric("7/7 at Formation", len(qualified_7))
    a3.metric("7/7 Share", f"{(len(qualified_7) / len(zones) * 100):.1f}%" if len(zones) else "—")
    a4.metric("7/7 Avg. Favorable Move", f'{qualified_7["Forward Max Favorable Move %"].mean():.2f}%' if not qualified_7.empty and qualified_7["Forward Max Favorable Move %"].notna().any() else "—")
    a5.metric("7/7 Avg. Adverse Move", f'{qualified_7["Forward Max Adverse Move %"].mean():.2f}%' if not qualified_7.empty and qualified_7["Forward Max Adverse Move %"].notna().any() else "—")

    st.markdown("**Premium / Discount**")
    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Range High", f"{pd_state['Range High']:,.2f}" if pd_state["Range High"] is not None else "—")
    p2.metric("Equilibrium", f"{pd_state['Equilibrium']:,.2f}" if pd_state["Equilibrium"] is not None else "—")
    p3.metric("Range Low", f"{pd_state['Range Low']:,.2f}" if pd_state["Range Low"] is not None else "—")
    p4.metric("Latest Location", pd_state["Location"])

    st.divider()
    st.subheader("1. Latest Market Structure")
    if not structure.empty:
        st.dataframe(structure.tail(100).sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("পর্যাপ্ত candle না থাকায় structure পাওয়া যায়নি।")

    st.subheader("2. Fair Value Gaps")
    if not fvg.empty:
        st.dataframe(fvg.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("কোনো FVG শনাক্ত হয়নি।")

    st.subheader("3. Liquidity Pools — EQH / EQL")
    if not liquidity.empty:
        st.dataframe(liquidity.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("নির্বাচিত lookback ও tolerance-এ EQH/EQL pool পাওয়া যায়নি।")

    st.subheader("4. Order Blocks")
    if not obs.empty:
        st.dataframe(obs.sort_values("Break Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("নির্বাচিত lookback-এ confirmed structure break-এর আগে বিপরীত রঙের candle পাওয়া যায়নি।")

    st.subheader("5. Demand Zones")
    if not demand_zones.empty:
        st.dataframe(demand_zones.sort_values("Zone Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("এই ডেটায় অনুমোদিত DBR/RBR formation criteria অনুযায়ী কোনো Demand Zone পাওয়া যায়নি।")

    st.subheader("6. Supply Zones")
    if not supply_zones.empty:
        st.dataframe(supply_zones.sort_values("Zone Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("এই ডেটায় অনুমোদিত RBD/DBD formation criteria অনুযায়ী কোনো Supply Zone পাওয়া যায়নি।")

    st.subheader("7. Historical Backward–Forward 7/7 Test")
    st.caption("Backward score is calculated at each zone confirmation date using only information available by that close. Forward columns count completed proximal-touch-and-exit tests after confirmation; they are zone-behaviour observations, not trade Win Rate or Profit Factor.")
    if not zones.empty:
        score_cols = ["Zone Type", "Pattern", "Zone Date", "Base Candle Count", "Freshness Score", "Strength Score", "Time at Base Score", "Core Score", "Core Qualification", "Forward Test Count", "Test Status", "Forward Max Favorable Move %", "Forward Max Adverse Move %", "Last Test Date"]
        st.dataframe(zones[score_cols].sort_values("Zone Date", ascending=False), use_container_width=True, hide_index=True)
        st.download_button("Download Backward–Forward Zone Test CSV", zones[score_cols].to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_zone_7of7_backward_forward.csv", mime="text/csv")
    else:
        st.info("এই শেয়ারে পরীক্ষার জন্য কোনো Demand/Supply Zone পাওয়া যায়নি।")

    st.subheader("8. Close Price")
    if not x.empty:
        st.line_chart(x.set_index("Date")["Close"])

    st.download_button(
        "Download Structure CSV", structure.to_csv(index=False).encode("utf-8"),
        file_name=f"{symbol}_universal_smc_structure.csv", mime="text/csv"
    )
    st.caption(
        "7/7 গবেষণার সীমাবদ্ধতা: Freshness 3/3 এবং Time-at-Base score প্রয়োগ করা হয়েছে; Strength 2/2 পেতে base-এর পরপর দুইটি একই দিকের exciting candle দিয়ে confirmation ধরা হয়েছে। Gap-ভিত্তিক Strength 2/2 এখনো বাদ, কারণ Gap Theory start formula আলাদাভাবে সম্পূর্ণভাবে যুক্ত হয়নি। অতএব এটি পূর্ণ Rule Book-এর চূড়ান্ত validation নয়। Forward test এখনো zone retest behaviour; Trade Win Rate/PF কেবল C1 Historical SMC Trade Backtest চালানোর পর গণনা করা হয়; Zone Forward Movement থেকে Win Rate/PF গণনা করা হয় না.\n\nগুরুত্বপূর্ণ সীমাবদ্ধতা: এটি Standard SMC diagnostic core। EQH/EQL ও Premium/Discount-এর "
        "কিছু threshold গবেষণামূলক parameter। এটি নিজে থেকে validated buy/sell signal বা লাভের নিশ্চয়তা দেয় না।"
    )
else:
    st.caption("একটি শেয়ার নির্বাচন করে Run Universal SMC Engine চাপুন।")
