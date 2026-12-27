import streamlit as st
import pandas as pd

from smc_luxalgo_engine import EngineConfig, run_luxalgo_smc_engine
from smc_core import identify_supply_demand_zones
from smc_luxalgo_backtest import run_luxalgo_smc_backtest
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

with st.expander("Causal SMC Backtest settings", expanded=True):
    b1, b2, b3 = st.columns(3)
    sweep_window = b1.number_input("Recent bullish sweep window", min_value=1, max_value=50, value=10, step=1)
    displacement_multiple = b2.number_input("Displacement range multiple", min_value=0.5, max_value=5.0, value=1.25, step=0.05)
    target_r = b3.number_input("Target (R multiple)", min_value=0.5, max_value=10.0, value=2.0, step=0.5)
    b4, b5 = st.columns(2)
    max_holding = b4.number_input("Maximum holding candles", min_value=1, max_value=200, value=30, step=1)
    fee_pct_per_side = b5.number_input("Fee per side (%)", min_value=0.0, max_value=5.0, value=0.40, step=0.05)
    st.caption("Long-only: confirmed bullish swing-liquidity sweep + bullish internal BOS/CHoCH + displacement + engine-linked bullish Internal OB. Entry next session open; stop below OB; target by selected R. Same entry/exit rules in both tests.")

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
        backtest = run_luxalgo_smc_backtest(
            result["ohlcv"], result, zones,
            sweep_window=int(sweep_window),
            displacement_multiple=float(displacement_multiple),
            target_r=float(target_r),
            max_holding=int(max_holding),
            fee_pct_per_side=float(fee_pct_per_side),
        )
        st.session_state["luxalgo_lab_result"] = result
        st.session_state["luxalgo_lab_zones"] = zones
        st.session_state["luxalgo_lab_backtest"] = backtest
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
    backtest = st.session_state.get("luxalgo_lab_backtest", {})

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
    baseline = backtest.get("baseline", {})
    gated = backtest.get("gated", {})
    base_summary = baseline.get("summary", {})
    gate_summary = gated.get("summary", {})
    base_trades = baseline.get("trades", pd.DataFrame())
    gate_trades = gated.get("trades", pd.DataFrame())
    base_diag = baseline.get("signal_diagnostics", {})
    gate_diag = gated.get("signal_diagnostics", {})

    st.markdown("**D. Final Performance Comparison — All Zones vs Demand 7/7 Qualification**")
    def _metric(summary, key, suffix="", digits=2):
        value = summary.get(key)
        if value is None:
            return "—"
        if isinstance(value, float) and pd.isna(value):
            return "—"
        if key == "profit_factor" and value == float("inf"):
            return "∞"
        return f"{value:.{digits}f}{suffix}" if isinstance(value, (int, float)) else str(value)

    def _win_loss_counts(trades):
        if trades is None or trades.empty or "Net Return %" not in trades.columns:
            return 0, 0
        returns = pd.to_numeric(trades["Net Return %"], errors="coerce").dropna()
        return int((returns > 0).sum()), int((returns <= 0).sum())

    base_wins, base_losses = _win_loss_counts(base_trades)
    gate_wins, gate_losses = _win_loss_counts(gate_trades)
    total_zones = int(len(zones))
    comparison = pd.DataFrame([
        {"Performance": "Total Identified Zones", "LuxAlgo-style SMC Engine": total_zones, "LuxAlgo-style SMC + Demand 7/7": total_zones},
        {"Performance": "Demand Zones Selected", "LuxAlgo-style SMC Engine": int(len(demand)), "LuxAlgo-style SMC + Demand 7/7": int(len(qualified_demand))},
        {"Performance": "Supply Zones Selected", "LuxAlgo-style SMC Engine": int(len(supply)), "LuxAlgo-style SMC + Demand 7/7": int(len(supply))},
        {"Performance": "Total Trades", "LuxAlgo-style SMC Engine": int(base_summary.get("trade_count", len(base_trades))), "LuxAlgo-style SMC + Demand 7/7": int(gate_summary.get("trade_count", len(gate_trades)))},
        {"Performance": "Winning Trades", "LuxAlgo-style SMC Engine": base_wins, "LuxAlgo-style SMC + Demand 7/7": gate_wins},
        {"Performance": "Losing Trades", "LuxAlgo-style SMC Engine": base_losses, "LuxAlgo-style SMC + Demand 7/7": gate_losses},
        {"Performance": "Win Rate", "LuxAlgo-style SMC Engine": _metric(base_summary, "win_rate_pct", "%", 1), "LuxAlgo-style SMC + Demand 7/7": _metric(gate_summary, "win_rate_pct", "%", 1)},
        {"Performance": "Profit Factor", "LuxAlgo-style SMC Engine": _metric(base_summary, "profit_factor"), "LuxAlgo-style SMC + Demand 7/7": _metric(gate_summary, "profit_factor")},
        {"Performance": "Net Return", "LuxAlgo-style SMC Engine": _metric(base_summary, "net_equity_return_pct", "%"), "LuxAlgo-style SMC + Demand 7/7": _metric(gate_summary, "net_equity_return_pct", "%")},
        {"Performance": "Max Drawdown", "LuxAlgo-style SMC Engine": _metric(base_summary, "max_drawdown_pct", "%"), "LuxAlgo-style SMC + Demand 7/7": _metric(gate_summary, "max_drawdown_pct", "%")},
    ])
    st.dataframe(comparison, use_container_width=True, hide_index=True)
    st.caption("দুই কলামেই Total Identified Zones একই: সব শনাক্ত Demand + Supply Zone। Engine B-তে Demand selection শুধু 7/7 Qualified; Supply selection Engine A-এর মতোই সব Supply Zone—Supply-এর জন্য 7/7 বাধ্যতামূলক নয়। Trade execution-এ একই confirmed SMC signals, OB, next-session entry, stop, target, holding limit, fees ও risk sizing ব্যবহৃত হয়; 7/7 gate কেবল Demand-linked setup-এ প্রযোজ্য। Winning/Losing Trades Net Return % থেকে গণনা করা হয়েছে।")

    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Baseline Signals", base_diag.get("raw_setup_signals", 0))
    d2.metric("7/7 Accepted", gate_diag.get("filter_passed_signals", 0))
    d3.metric("7/7 Rejected", gate_diag.get("filter_rejected_signals", 0))
    d4.metric("Demand 7/7 Zones", len(qualified_demand))

    if not base_trades.empty:
        st.markdown("**Traditional SMC — All Setup Trade Log**")
        st.dataframe(base_trades.sort_values("Entry Date", ascending=False), use_container_width=True, hide_index=True)
        st.download_button("Download Traditional SMC Trade Log", base_trades.to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_luxalgo_smc_traditional_trades.csv", mime="text/csv")
    else:
        st.info("Traditional SMC baseline-এ এই sample/configuration-এ কোনো executable trade পাওয়া যায়নি।")
    if not gate_trades.empty:
        st.markdown("**Same SMC + 7/7 Demand Gate Trade Log**")
        st.dataframe(gate_trades.sort_values("Entry Date", ascending=False), use_container_width=True, hide_index=True)
        st.download_button("Download 7/7-Gated Trade Log", gate_trades.to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_luxalgo_smc_7of7_trades.csv", mime="text/csv")
    else:
        st.info("7/7 Demand Gate পাস করে এই sample/configuration-এ কোনো executable trade পাওয়া যায়নি।")

    signal_audit = backtest.get("zone_audit", pd.DataFrame())
    if not signal_audit.empty:
        with st.expander("SMC Signal-to-Demand Zone Matching Audit"):
            st.dataframe(signal_audit, use_container_width=True, hide_index=True)
            st.download_button("Download Signal / Zone Matching Audit", signal_audit.to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_smc_signal_zone_audit.csv", mime="text/csv")

    st.warning("Backtest limitations: long-only; bullish swing sweep + bullish internal BOS/CHoCH + displacement + internal bullish OB. OB-to-Demand matching uses price-range overlap and prior Zone Date; it is an explicit operational association, not proof that every OB and DBR/RBR zone are the same object. Entry next session open, stop below OB, fixed 1% equity risk, stop-first if stop/target hit in same candle. No shorts, slippage, circuit-lock/queue simulation or intraday fill path. Use as research result, not validated live performance.")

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
