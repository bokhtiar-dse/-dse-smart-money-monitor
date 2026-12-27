import streamlit as st
import pandas as pd

from smc_luxalgo_engine import EngineConfig, run_luxalgo_smc_engine
from smc_core import identify_supply_demand_zones
from storage import load_supabase_history, load_r2_history, get_active_share_symbols

st.set_page_config(page_title="SMC Head-to-Head Lab", page_icon="🧭", layout="wide")
st.title("⚖️ LuxAlgo-style SMC Engine + Demand 7/7 Qualification")
st.caption("একটি SMC structure engine • একই DSE Daily OHLCV • Demand-এর জন্য আলাদা 7/7 qualification")

st.info(
    "এই পেজে পুরোনো Standard SMC Proxy / Backtest Engine সরানো হয়েছে। "
    "এখন একমাত্র structure engine হলো smc_luxalgo_engine। "
    "আপনার custom Supply/Demand formation ও 7/7 score আলাদা qualification module হিসেবে রাখা হয়েছে; "
    "এটি দ্বিতীয় SMC structure engine নয়। 7/7 gate শুধু Demand Zone-এর জন্য—Supply Zone-এ নয়।"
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

with st.expander("LuxAlgo-style SMC Engine settings", expanded=True):
    c1, c2, c3 = st.columns(3)
    internal_length = c1.number_input("Internal structure length", min_value=2, max_value=20, value=5, step=1)
    swing_length = c2.number_input("Swing structure length", min_value=5, max_value=100, value=50, step=1)
    ob_lookback = c3.number_input("Order Block lookback", min_value=1, max_value=100, value=30, step=1)
    c4, c5, c6 = st.columns(3)
    eq_atr = c4.number_input("EQH/EQL ATR tolerance", min_value=0.01, max_value=1.0, value=0.10, step=0.01)
    eq_bars = c5.number_input("EQH/EQL confirmation bars", min_value=1, max_value=20, value=3, step=1)
    fvg_fraction = c6.number_input("FVG ATR threshold fraction", min_value=0.0, max_value=1.0, value=0.05, step=0.01)
    c7, c8, c9 = st.columns(3)
    ob_mitigation = c7.selectbox("Order Block mitigation", ["Wick", "Close", "Average"])
    show_internal = c8.checkbox("Show Internal Structure", value=True)
    show_swing = c9.checkbox("Show Swing Structure", value=True)
    fvg_auto = st.checkbox("FVG Auto Threshold", value=True)
    confluence = st.checkbox("Internal Confluence Filter", value=False)
    st.caption("এগুলো configurable research settings। Confluence Filter একটি transparent heuristic; proprietary LuxAlgo source-code parity নয়।")

if st.button("Run LuxAlgo-style SMC Engine", type="primary"):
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
        data = data.dropna(subset=["Date"]).sort_values("Date").reset_index(drop=True)

        config = EngineConfig(
            internal_length=int(internal_length),
            swing_length=int(swing_length),
            equal_level_atr_tolerance=float(eq_atr),
            equal_level_confirmation_bars=int(eq_bars),
            fvg_auto_threshold=bool(fvg_auto),
            fvg_atr_fraction=float(fvg_fraction),
            ob_lookback=int(ob_lookback),
            ob_mitigation=str(ob_mitigation),
            show_internal=bool(show_internal),
            show_swing=bool(show_swing),
            confluence_filter=bool(confluence),
        )
        result = run_luxalgo_smc_engine(data, config)
        # Custom Demand/Supply formation scoring remains a separate qualification
        # module; it does not generate BOS/CHoCH, OB, FVG or liquidity signals.
        zones = identify_supply_demand_zones(result["ohlcv"])
        st.session_state["luxalgo_lab_result"] = result
        st.session_state["luxalgo_lab_zones"] = zones
        st.session_state["luxalgo_lab_meta"] = {
            "symbol": symbol, "source": source,
            "input_rows": len(data),
            "first_date": str(data["Date"].min().date()) if not data.empty else "—",
            "last_date": str(data["Date"].max().date()) if not data.empty else "—",
        }

result = st.session_state.get("luxalgo_lab_result")
zones = st.session_state.get("luxalgo_lab_zones", pd.DataFrame())
meta = st.session_state.get("luxalgo_lab_meta", {})

if result and meta.get("symbol") == symbol:
    x = result["ohlcv"]
    internal = result["internal_structure"]
    swing = result["swing_structure"]
    internal_obs = result["internal_order_blocks"]
    swing_obs = result["swing_order_blocks"]
    fvg = result["fvg"]
    equal_levels = result["equal_levels"]
    sweeps = result["liquidity_sweeps"]
    previous_levels = result["previous_period_levels"]
    pd_state = result["premium_discount"]

    demand = zones.loc[zones["Zone Type"].eq("Demand")].copy() if not zones.empty else zones
    supply = zones.loc[zones["Zone Type"].eq("Supply")].copy() if not zones.empty else zones
    qualified_demand = demand.loc[demand["Core Qualification"].eq("7/7 Qualified")].copy() if not demand.empty else demand
    nonqualified_demand = demand.loc[~demand["Core Qualification"].eq("7/7 Qualified")].copy() if not demand.empty else demand

    st.success(f"LuxAlgo-style SMC Engine analysis completed for {symbol}.")
    audit = result["data_audit"]
    st.caption(
        f"Source: {meta['source']} · Input rows: {audit.get('input_rows', 0):,} · "
        f"Validated candles: {audit.get('valid_rows', 0):,} · Invalid rows: {audit.get('invalid_rows', 0):,} · "
        f"Duplicate dates: {audit.get('duplicate_dates', 0):,} · {meta['first_date']} to {meta['last_date']}"
    )

    st.subheader("Analysis Summary")
    st.markdown("**A. LuxAlgo-style SMC Structure Engine**")
    a1, a2, a3, a4, a5, a6 = st.columns(6)
    a1.metric("Internal Structure Events", len(internal))
    a2.metric("Swing Structure Events", len(swing))
    a3.metric("Internal OBs", len(internal_obs))
    a4.metric("Swing OBs", len(swing_obs))
    a5.metric("FVGs", len(fvg))
    a6.metric("Liquidity Sweeps", len(sweeps))

    st.markdown("**B. Custom Demand/Supply Qualification (separate module)**")
    z1, z2, z3, z4 = st.columns(4)
    z1.metric("Demand Zones", len(demand))
    z2.metric("Supply Zones", len(supply))
    z3.metric("7/7 Demand Zones", len(qualified_demand))
    z4.metric("Non-7/7 Demand Zones", len(nonqualified_demand))
    st.caption("Demand-এর 7/7 qualification gate। Supply Zone-এ 7/7 score প্রয়োগ করা হয় না; সব শনাক্ত Supply Zone অপরিবর্তিত থাকে।")

    st.markdown("**C. Engine A / Engine B Qualification View**")
    st.dataframe(pd.DataFrame([
        {"View": "Engine A — LuxAlgo-style SMC", "Structure Engine": "LuxAlgo-style SMC", "Demand selection": "All identified Demand Zones", "Supply selection": "All identified Supply Zones", "7/7 required": "No"},
        {"View": "Engine B — Same SMC + Demand 7/7 Gate", "Structure Engine": "Same LuxAlgo-style SMC", "Demand selection": "Only 7/7-qualified Demand Zones", "Supply selection": "All identified Supply Zones", "7/7 required": "Demand only"},
    ]), use_container_width=True, hide_index=True)
    st.info(
        "গুরুত্বপূর্ণ: এই সংস্করণে Engine A/B-এর structure source একই রাখা হয়েছে এবং Demand 7/7 filter আলাদা দেখানো হচ্ছে। "
        "LuxAlgo engine-এর event/OB-ভিত্তিক causal Entry/Exit backtest adapter এখনো যুক্ত হয়নি। "
        "তাই এখানে Win Rate, Profit Factor, Net Return বা Max Drawdown দেখানো হচ্ছে না—পুরোনো Proxy Backtest-এর ফল নতুন Engine-এর নামে দেখানো হবে না।"
    )

    st.markdown("**D. Premium / Discount**")
    st.json(pd_state)

    st.divider()
    st.subheader("1. Internal Structure — BOS / CHoCH")
    if not internal.empty:
        st.dataframe(internal.tail(200).sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("Internal Structure data পাওয়া যায়নি অথবা setting বন্ধ।")

    st.subheader("2. Swing Structure — BOS / CHoCH")
    if not swing.empty:
        st.dataframe(swing.tail(200).sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("Swing Structure data পাওয়া যায়নি অথবা setting বন্ধ।")

    st.subheader("3. Internal Order Blocks")
    if not internal_obs.empty:
        st.dataframe(internal_obs.sort_values("Break Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("Internal Order Block পাওয়া যায়নি।")

    st.subheader("4. Swing Order Blocks")
    if not swing_obs.empty:
        st.dataframe(swing_obs.sort_values("Break Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("Swing Order Block পাওয়া যায়নি।")

    st.subheader("5. Fair Value Gaps")
    if not fvg.empty:
        st.dataframe(fvg.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("কোনো FVG শনাক্ত হয়নি।")

    st.subheader("6. Equal Highs / Equal Lows")
    if not equal_levels.empty:
        st.dataframe(equal_levels.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("EQH/EQL পাওয়া যায়নি।")

    st.subheader("7. Liquidity Sweeps")
    if not sweeps.empty:
        st.dataframe(sweeps.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("কোনো confirmed liquidity sweep পাওয়া যায়নি।")

    st.subheader("8. Previous Daily / Weekly / Monthly High-Low")
    if not previous_levels.empty:
        st.dataframe(previous_levels.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("Previous-period levels পাওয়া যায়নি।")

    st.subheader("9. Demand Zones — 7/7 Qualification")
    if not demand.empty:
        st.dataframe(demand.sort_values("Zone Date", ascending=False), use_container_width=True, hide_index=True)
        st.download_button("Download Demand Zone CSV", demand.to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_demand_zones.csv", mime="text/csv")
    else:
        st.info("কোনো Demand Zone পাওয়া যায়নি।")

    st.subheader("10. Supply Zones — No 7/7 Gate")
    if not supply.empty:
        st.dataframe(supply.sort_values("Zone Date", ascending=False), use_container_width=True, hide_index=True)
        st.download_button("Download Supply Zone CSV", supply.to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_supply_zones.csv", mime="text/csv")
    else:
        st.info("কোনো Supply Zone পাওয়া যায়নি।")

    st.subheader("11. Historical Demand 7/7 Backward–Forward Qualification")
    if not zones.empty:
        score_cols = [c for c in [
            "Zone Type", "Pattern", "Zone Date", "Base Candle Count",
            "Freshness Score", "Strength Score", "Time at Base Score",
            "Core Score", "Core Qualification", "Forward Test Count",
            "Test Status", "Forward Max Favorable Move %", "Forward Max Adverse Move %",
            "Last Test Date"
        ] if c in zones.columns]
        st.dataframe(zones[score_cols].sort_values("Zone Date", ascending=False), use_container_width=True, hide_index=True)
        st.download_button("Download Backward–Forward Zone Test CSV", zones[score_cols].to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_zone_7of7_backward_forward.csv", mime="text/csv")

    if not x.empty:
        st.subheader("12. Close Price")
        st.line_chart(x.set_index("Date")["Close"])

    st.caption(
        "Engine implementation note: এটি publicly documented LuxAlgo SMC concepts-এর independent approximation; "
        "LuxAlgo proprietary source-code parity নয়। Confluence Filter heuristic। Strong/Weak High-Low chart layer, "
        "Breaker Block, MTF FVG/Structure, chart drawings, alerts এবং DSE-data no-lookahead validation এখনো অসম্পূর্ণ। "
        "Custom Demand/Supply zone score module আলাদা; Gap Theory-এর সম্পূর্ণ approved formula না থাকায় 7/7 score-কে final Rule Book validation বলা যাবে না।"
    )
else:
    st.caption("একটি DSE share নির্বাচন করে Run LuxAlgo-style SMC Engine চাপুন।")
