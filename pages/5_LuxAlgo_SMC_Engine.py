import streamlit as st
import pandas as pd

from smc_luxalgo_engine import EngineConfig, run_luxalgo_smc_engine
from storage import load_supabase_history, load_r2_history, get_active_share_symbols

st.set_page_config(page_title="LuxAlgo-inspired SMC Engine", page_icon="🧭", layout="wide")
st.title("🧭 DSE Traditional SMC Engine — LuxAlgo-inspired")
st.caption("Independent implementation of publicly documented LuxAlgo SMC concepts • causal daily OHLCV analysis")

st.info(
    "এই পেজে Traditional SMC foundation আলাদা রাখা হয়েছে: Internal/Swing Structure, BOS/CHoCH, "
    "Internal/Swing Order Blocks, EQH/EQL, Liquidity Sweeps, FVG, Previous Period High/Low, "
    "Premium/Discount। Custom Supply/Demand Rule Book এবং Demand-only 7/7 gate এখানে মেশানো হয়নি।"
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
with st.expander("LuxAlgo-inspired SMC settings", expanded=True):
    a, b, c = st.columns(3)
    internal_length = a.number_input("Internal structure length", 2, 49, 5, 1)
    swing_length = b.number_input("Swing structure length", 10, 100, 50, 1)
    ob_lookback = c.number_input("Order Block search lookback", 1, 100, 30, 1)
    d, e, f = st.columns(3)
    eq_tolerance = d.number_input("EQH/EQL tolerance (ATR)", 0.01, 1.0, 0.10, 0.01)
    eq_confirm = e.number_input("EQH/EQL confirmation bars", 1, 20, 3, 1)
    fvg_fraction = f.number_input("FVG minimum size (ATR fraction)", 0.0, 1.0, 0.05, 0.01)
    g, h, i = st.columns(3)
    ob_mitigation = g.selectbox("OB mitigation method", ["Wick", "Close", "Average"])
    fvg_auto = h.checkbox("FVG auto threshold", value=True)
    confluence = i.checkbox("Internal confluence filter", value=False)
    st.caption("Internal/Swing lengths follow the documented concept of shorter vs longer pivots. Exact proprietary indicator parity is not claimed.")

if st.button("Run LuxAlgo-inspired SMC Engine", type="primary"):
    with st.spinner(f"{symbol} historical OHLCV load ও analyze করা হচ্ছে..."):
        raw, source, errors = load_symbol(symbol)
        if raw.empty:
            st.error(f"{symbol}-এর historical OHLCV পাওয়া যায়নি।")
            for err in errors:
                st.warning(err)
            st.stop()
        cfg = EngineConfig(
            internal_length=int(internal_length),
            swing_length=int(swing_length),
            equal_level_atr_tolerance=float(eq_tolerance),
            equal_level_confirmation_bars=int(eq_confirm),
            fvg_auto_threshold=bool(fvg_auto),
            fvg_atr_fraction=float(fvg_fraction),
            ob_lookback=int(ob_lookback),
            ob_mitigation=ob_mitigation,
            confluence_filter=bool(confluence),
        )
        result = run_luxalgo_smc_engine(raw, cfg)
        st.session_state["luxalgo_smc_engine_result"] = result
        st.session_state["luxalgo_smc_engine_meta"] = {
            "symbol": symbol, "source": source, "input_rows": len(raw),
            "errors": errors,
        }

result = st.session_state.get("luxalgo_smc_engine_result")
meta = st.session_state.get("luxalgo_smc_engine_meta", {})
if result and meta.get("symbol") == symbol:
    x = result["ohlcv"]
    internal = result["internal_structure"]
    swing = result["swing_structure"]
    iob = result["internal_order_blocks"]
    sob = result["swing_order_blocks"]
    fvg = result["fvg"]
    eq = result["equal_levels"]
    sweeps = result["liquidity_sweeps"]
    previous = result["previous_period_levels"]
    pd_state = result["premium_discount"]

    st.success(f"SMC analysis executed for {symbol}.")
    st.caption(
        f"Source: {meta.get('source')} · Input rows: {result['data_audit']['input_rows']:,} · "
        f"Valid candles: {result['data_audit']['valid_rows']:,} · "
        f"Invalid rows excluded: {result['data_audit']['invalid_rows']:,} · "
        f"Duplicate dates: {result['data_audit']['duplicate_dates']:,}"
    )
    st.subheader("Analysis Summary")
    a, b, c, d, e = st.columns(5)
    a.metric("Internal BOS/CHoCH", int(internal["Structure"].isin(["BOS", "CHoCH"]).sum()) if not internal.empty else 0)
    b.metric("Swing BOS/CHoCH", int(swing["Structure"].isin(["BOS", "CHoCH"]).sum()) if not swing.empty else 0)
    c.metric("Internal OB", len(iob))
    d.metric("Swing OB", len(sob))
    e.metric("FVG", len(fvg))
    a, b, c, d = st.columns(4)
    a.metric("EQH/EQL", len(eq))
    b.metric("Liquidity Sweeps", len(sweeps))
    c.metric("Previous Period Levels", len(previous))
    d.metric("Latest Location", pd_state.get("Location", "—"))

    st.markdown("**Premium / Discount**")
    p1, p2, p3 = st.columns(3)
    p1.metric("Range High", f"{pd_state['Range High']:,.2f}" if pd_state.get("Range High") is not None else "—")
    p2.metric("Equilibrium", f"{pd_state['Equilibrium']:,.2f}" if pd_state.get("Equilibrium") is not None else "—")
    p3.metric("Range Low", f"{pd_state['Range Low']:,.2f}" if pd_state.get("Range Low") is not None else "—")

    tables = [
        ("1. Internal Market Structure", internal),
        ("2. Swing Market Structure", swing),
        ("3. Internal Order Blocks", iob),
        ("4. Swing Order Blocks", sob),
        ("5. Equal Highs / Equal Lows", eq),
        ("6. Liquidity Sweeps", sweeps),
        ("7. Fair Value Gaps", fvg),
        ("8. Previous Daily / Weekly / Monthly High-Low", previous),
    ]
    for heading, frame in tables:
        st.subheader(heading)
        if frame is not None and not frame.empty:
            st.dataframe(frame.tail(300), use_container_width=True, hide_index=True)
        else:
            st.info("এই ডেটা ও নির্বাচিত settings-এ কোনো event পাওয়া যায়নি।")

    st.subheader("Engine Limitations / Validation Status")
    for item in result.get("limitations", []):
        st.warning(item)
    st.caption(
        "এটি এখনো chart drawing/alerts ও trade backtest যুক্ত production release নয়। "
        "প্রথমে module-level ফলাফল, no-lookahead behaviour এবং DSE historical data-তে validation করতে হবে। "
        "Custom Supply/Demand Rule Book এবং 7/7 Demand qualification আলাদা থাকবে।"
    )
    st.download_button(
        "Download Engine Summary JSON",
        pd.Series({
            "symbol": symbol,
            "data_audit": result["data_audit"],
            "internal_structure_events": int(internal["Structure"].isin(["BOS", "CHoCH"]).sum()) if not internal.empty else 0,
            "swing_structure_events": int(swing["Structure"].isin(["BOS", "CHoCH"]).sum()) if not swing.empty else 0,
            "internal_order_blocks": len(iob), "swing_order_blocks": len(sob),
            "equal_levels": len(eq), "liquidity_sweeps": len(sweeps), "fvg": len(fvg),
            "premium_discount": pd_state,
            "limitations": result.get("limitations", []),
        }).to_json(indent=2).encode("utf-8"),
        file_name=f"{symbol}_luxalgo_smc_engine_summary.json",
        mime="application/json",
    )
else:
    st.caption("একটি DSE share নির্বাচন করে Run LuxAlgo-inspired SMC Engine চাপুন।")
