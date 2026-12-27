import streamlit as st
import pandas as pd

from smc_luxalgo_engine import EngineConfig, run_luxalgo_smc_engine
from smc_core import identify_supply_demand_zones
from smc_luxalgo_backtest import run_luxalgo_smc_backtest
from smc_signal_rejection_audit import build_signal_rejection_audit
from storage import load_supabase_history, load_r2_history, get_active_share_symbols

st.set_page_config(page_title="SMC Signal Rejection Audit", page_icon="🔎", layout="wide")
st.title("🔎 SMC Signal Rejection Audit")
st.caption("একই LuxAlgo-style SMC settings ও causal backtest rules ব্যবহার করে প্রতিটি bullish BOS/CHoCH কোন ধাপে বাদ পড়েছে তা দেখায়।")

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

default_symbol = "1JANATAMF" if "1JANATAMF" in symbols else symbols[0]
symbol = st.selectbox("DSE Share", symbols, index=symbols.index(default_symbol))

with st.expander("SMC / Backtest settings — Head-to-Head Lab defaults", expanded=True):
    c1, c2, c3 = st.columns(3)
    internal_length = c1.number_input("Internal structure length", 2, 20, 5, 1)
    swing_length = c2.number_input("Swing structure length", 5, 100, 50, 1)
    ob_lookback = c3.number_input("Order Block lookback", 1, 100, 30, 1)
    c4, c5, c6 = st.columns(3)
    sweep_window = c4.number_input("Recent bullish sweep window", 1, 50, 10, 1)
    displacement_multiple = c5.number_input("Displacement range multiple", 0.5, 5.0, 1.25, 0.05)
    target_r = c6.number_input("Target (R multiple)", 0.5, 10.0, 2.0, 0.5)
    c7, c8 = st.columns(2)
    max_holding = c7.number_input("Maximum holding candles", 1, 200, 30, 1)
    fee_pct_per_side = c8.number_input("Fee per side (%)", 0.0, 5.0, 0.40, 0.05)

if st.button("Run Signal Rejection Audit", type="primary"):
    with st.spinner(f"{symbol} historical candles load ও audit করা হচ্ছে..."):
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
            ob_lookback=int(ob_lookback),
            ob_mitigation="Wick",
            show_internal=True,
            show_swing=True,
            confluence_filter=False,
        )
        engine = run_luxalgo_smc_engine(data, config)
        zones = identify_supply_demand_zones(engine["ohlcv"])
        audit, counts = build_signal_rejection_audit(
            engine, zones,
            sweep_window=int(sweep_window),
            displacement_multiple=float(displacement_multiple),
        )
        backtest = run_luxalgo_smc_backtest(
            engine["ohlcv"], engine, zones,
            sweep_window=int(sweep_window),
            displacement_multiple=float(displacement_multiple),
            target_r=float(target_r),
            max_holding=int(max_holding),
            fee_pct_per_side=float(fee_pct_per_side),
        )
        st.session_state["smc_rejection_audit_result"] = {
            "symbol": symbol, "source": source, "audit": audit,
            "counts": counts, "backtest": backtest,
            "rows": len(data), "valid_rows": engine["data_audit"].get("valid_rows", 0),
            "first_date": str(engine["ohlcv"]["Date"].min().date()) if not engine["ohlcv"].empty else "—",
            "last_date": str(engine["ohlcv"]["Date"].max().date()) if not engine["ohlcv"].empty else "—",
        }

result = st.session_state.get("smc_rejection_audit_result")
if result and result.get("symbol") == symbol:
    counts = result["counts"]
    audit = result["audit"]
    baseline = result["backtest"].get("baseline", {})
    gated = result["backtest"].get("gated", {})
    baseline_trades = baseline.get("trades", pd.DataFrame())
    gated_trades = gated.get("trades", pd.DataFrame())
    complete = int(counts.get("complete_smc_setups", 0))
    executed = int(len(baseline_trades))
    not_executed = max(0, complete - executed)

    st.success(f"Signal Rejection Audit completed for {symbol}.")
    st.caption(
        f"Source: {result['source']} · Input rows: {result['rows']:,} · "
        f"Validated candles: {result['valid_rows']:,} · "
        f"{result['first_date']} to {result['last_date']}"
    )

    st.subheader("1. Stage-by-stage Signal Funnel")
    funnel = pd.DataFrame([
        {"Stage": "Bullish Internal BOS / CHoCH", "Signals": counts["bullish_structure_events"]},
        {"Stage": "Displacement passed", "Signals": counts["displacement_pass"]},
        {"Stage": "Recent bullish sweep passed", "Signals": counts["recent_sweep_pass"]},
        {"Stage": "Bullish Internal OB found", "Signals": counts["bullish_internal_ob_pass"]},
        {"Stage": "Complete SMC setup", "Signals": counts["complete_smc_setups"]},
        {"Stage": "7/7 Demand overlap", "Signals": counts["demand_7of7_match"]},
        {"Stage": "No next-session candle", "Signals": counts["no_next_session"]},
        {"Stage": "Traditional baseline trades executed", "Signals": executed},
        {"Stage": "7/7-gated trades executed", "Signals": len(gated_trades)},
        {"Stage": "Complete setups not executed by simulator", "Signals": not_executed},
    ])
    st.dataframe(funnel, use_container_width=True, hide_index=True)

    st.subheader("2. Rejection Reason Summary")
    if not audit.empty:
        rejection = (
            audit.loc[audit["First Rejection Stage"].ne("Passed SMC setup filters")]
            .groupby(["First Rejection Stage", "Rejection Reason"], dropna=False)
            .size().reset_index(name="Count")
            .sort_values("Count", ascending=False)
        )
        if rejection.empty:
            st.info("কোনো Bullish BOS/CHoCH stage filter-এ reject হয়নি।")
        else:
            st.dataframe(rejection, use_container_width=True, hide_index=True)
    else:
        st.info("এই configuration-এ কোনো Bullish Internal BOS/CHoCH পাওয়া যায়নি।")

    st.subheader("3. Event-level Audit — প্রতিটি Bullish BOS/CHoCH")
    if not audit.empty:
        st.dataframe(audit.sort_values("Signal Date", ascending=False), use_container_width=True, hide_index=True)
        st.download_button(
            "Download Full Signal Rejection Audit CSV",
            audit.to_csv(index=False).encode("utf-8"),
            file_name=f"{symbol}_smc_signal_rejection_audit.csv",
            mime="text/csv",
        )

    st.subheader("4. Actual Trade Execution Cross-check")
    st.write(
        f"Complete SMC setups: **{complete}** · Executed baseline trades: **{executed}** · "
        f"Not executed after setup filters: **{not_executed}**"
    )
    st.caption(
        "শেষের পার্থক্যটি একা Position Occupied প্রমাণ করে না। বর্তমান backtest-এ entry-price/risk validation "
        "এবং আগের position-এর exit পর্যন্ত নতুন entry block—দুই কারণেই setup বাদ পড়তে পারে। "
        "এই দুই কারণ আলাদা করে নিশ্চিত করতে execution-level rejection logging প্রয়োজন; অনুমান করে Position Occupied সংখ্যা দেখানো হচ্ছে না।"
    )
    if not baseline_trades.empty:
        st.markdown("**Executed Traditional SMC Trades**")
        st.dataframe(baseline_trades, use_container_width=True, hide_index=True)
    if not gated_trades.empty:
        st.markdown("**Executed Demand 7/7 Trades**")
        st.dataframe(gated_trades, use_container_width=True, hide_index=True)

    st.warning(
        "Audit scope: confirmed bullish Internal BOS/CHoCH only. It does not count bearish signals because the current "
        "backtest is long-only. Stage filters are reported in order; later-stage counts are conditional on passing earlier stages. "
        "No entry/exit rule is changed by this audit."
    )
else:
    st.info("একটি DSE share নির্বাচন করে Run Signal Rejection Audit চাপুন।")
