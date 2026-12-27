import streamlit as st
st.set_page_config(page_title="SMC_Head_to_Head_Lab", page_icon="🧪", layout="wide")

import streamlit as st
import pandas as pd

from smc_luxalgo_engine import EngineConfig, run_luxalgo_smc_engine
from smc_core import identify_supply_demand_zones
from smc_bos_choch_head_to_head import run_bos_choch_head_to_head


st.title("🧪 SMC_Head_to_Head_Lab")
st.caption(
    "Traditional BOS/CHoCH SMC বনাম BOS/CHoCH SMC + Demand 7/7 — "
    "একই setup ও একই entry/exit logic দিয়ে পাশাপাশি পরীক্ষা।"
)

df = st.session_state.get("historical_data")
symbol = str(st.session_state.get("selected_symbol", "DSE"))

if df is None or not isinstance(df, pd.DataFrame) or df.empty:
    st.warning(
        "এই Lab চালাতে আগে মূল DSE Smart Money Monitor পেজে গিয়ে "
        "একটি Share-এর Historical Data Load করুন। তারপর এই পেজে ফিরে আসুন।"
    )
    st.stop()

st.subheader(f"Selected Share: {symbol}")
st.caption(
    "Engine A: সব valid Demand + সব Supply setup। "
    "Engine B: Demand কেবল Entry-এর সময় ঠিক 7/7 হলে; Supply unfiltered। "
    "দুই Engine-এ confirmed BOS/CHoCH + linked Order Block logic একই। "
    "Displacement বা Liquidity Sweep বাধ্যতামূলক filter নয়।"
)

lab_col1, lab_col2, lab_col3, lab_col4 = st.columns(4)
with lab_col1:
    lab_internal_length = st.number_input(
        "Internal Pivot Length", min_value=2, max_value=20, value=5, step=1,
        key="bos_lab_internal_length"
    )
with lab_col2:
    lab_ob_lookback = st.number_input(
        "OB Search Lookback", min_value=3, max_value=60, value=30, step=1,
        key="bos_lab_ob_lookback"
    )
with lab_col3:
    lab_target_r = st.number_input(
        "Target R Multiple", min_value=1.0, max_value=5.0, value=2.0, step=0.25,
        key="bos_lab_target_r"
    )
with lab_col4:
    lab_max_holding = st.number_input(
        "Maximum Holding Sessions", min_value=1, max_value=120, value=30, step=1,
        key="bos_lab_max_holding"
    )

lab_fee = st.number_input(
    "Brokerage + Fees per Side (%)", min_value=0.0, max_value=2.0,
    value=0.40, step=0.05, key="bos_lab_fee",
    help="Default 0.40% per side, matching the existing SMC adapter assumption."
)

if st.button("▶ Run BOS/CHoCH Head-to-Head Test", key="run_bos_choch_head_to_head", type="primary"):
    try:
        with st.spinner(
            f"{symbol}: BOS/CHoCH structure, OB, Demand/Supply zones ও দুই Engine পরীক্ষা হচ্ছে..."
        ):
            lab_config = EngineConfig(
                internal_length=int(lab_internal_length),
                ob_lookback=int(lab_ob_lookback),
                ob_mitigation="Wick",
                show_internal=True,
                show_swing=False,
                confluence_filter=False,
            )
            lab_engine = run_luxalgo_smc_engine(df, lab_config)
            lab_zones = identify_supply_demand_zones(df)
            lab_result = run_bos_choch_head_to_head(
                df, lab_engine, lab_zones,
                target_r=float(lab_target_r),
                max_holding=int(lab_max_holding),
                fee_pct_per_side=float(lab_fee),
            )
        st.session_state["bos_choch_lab_result"] = lab_result
        st.session_state["bos_choch_lab_symbol"] = str(symbol)
        st.success("BOS/CHoCH Head-to-Head Test সম্পন্ন হয়েছে।")
    except Exception as lab_error:
        st.exception(lab_error)

lab_result = st.session_state.get("bos_choch_lab_result")
lab_result_symbol = st.session_state.get("bos_choch_lab_symbol")

if lab_result is not None and lab_result_symbol == str(symbol):
    traditional = lab_result.get("traditional", {})
    gated = lab_result.get("demand_7of7", {})
    trad_summary = traditional.get("summary", {})
    gate_summary = gated.get("summary", {})

    st.subheader(f"📊 {symbol} — Final Performance Comparison")
    comparison = pd.DataFrame([
        {"Performance": "Total Executed Trades",
         "Traditional SMC": trad_summary.get("trade_count", 0),
         "SMC + Demand 7/7": gate_summary.get("trade_count", 0)},
        {"Performance": "Win Rate (%)",
         "Traditional SMC": trad_summary.get("win_rate_pct"),
         "SMC + Demand 7/7": gate_summary.get("win_rate_pct")},
        {"Performance": "Profit Factor",
         "Traditional SMC": trad_summary.get("profit_factor"),
         "SMC + Demand 7/7": gate_summary.get("profit_factor")},
        {"Performance": "Net Equity Return (%)",
         "Traditional SMC": trad_summary.get("net_equity_return_pct", 0),
         "SMC + Demand 7/7": gate_summary.get("net_equity_return_pct", 0)},
        {"Performance": "Maximum Drawdown (%)",
         "Traditional SMC": trad_summary.get("max_drawdown_pct"),
         "SMC + Demand 7/7": gate_summary.get("max_drawdown_pct")},
        {"Performance": "Average R",
         "Traditional SMC": trad_summary.get("average_r"),
         "SMC + Demand 7/7": gate_summary.get("average_r")},
    ])
    st.dataframe(comparison, use_container_width=True, hide_index=True)

    diag = lab_result.get("diagnostics", {})
    st.subheader("🔍 Setup & 7/7 Audit")
    diag_rows = [
        ("Validated OHLCV Candles", diag.get("validated_candles", 0)),
        ("Confirmed BOS/CHoCH Events", diag.get("bos_choch_events", 0)),
        ("Events without linked OB", diag.get("events_without_linked_ob", 0)),
        ("Events without matching zone", diag.get("events_without_matching_zone", 0)),
        ("Matched Demand Setups", diag.get("matched_demand_setups", 0)),
        ("Matched Supply Setups (7/7 not applied)", diag.get("matched_supply_setups", 0)),
        ("Demand 7/7 at Entry", diag.get("demand_7of7_at_entry", 0)),
        ("Demand not 7/7 at Entry", diag.get("demand_not_7of7_at_entry", 0)),
        ("Traditional Executed Trades", diag.get("traditional_executed_trades", 0)),
        ("Demand 7/7 Executed Trades", diag.get("demand_7of7_executed_trades", 0)),
    ]
    st.dataframe(
        pd.DataFrame(diag_rows, columns=["Audit Item", "Count"]),
        use_container_width=True, hide_index=True
    )

    for label, result_set in (
        ("Traditional SMC — All Zones", traditional),
        ("SMC + Demand 7/7", gated),
    ):
        st.markdown(f"**{label}**")
        skipped = result_set.get("diagnostics", {})
        st.caption(
            f"7/7 gate rejected: {skipped.get('skipped_7of7_gate', 0)} | "
            f"Skipped: overlapping open trade {skipped.get('skipped_open_position', 0)} | "
            f"Invalid risk {skipped.get('skipped_invalid_risk', 0)}"
        )
        trades = result_set.get("trades", pd.DataFrame())
        if trades is not None and not trades.empty:
            st.dataframe(trades, use_container_width=True, hide_index=True)
            suffix = "traditional" if label.startswith("Traditional") else "demand_7of7"
            st.download_button(
                f"Download {label} Trades CSV",
                trades.to_csv(index=False).encode("utf-8"),
                file_name=f"{symbol}_{suffix}_trades.csv",
                mime="text/csv",
                key=f"download_{suffix}_{symbol}",
            )
        else:
            st.info("এই Engine-এ কোনো Executed Trade পাওয়া যায়নি। উপরের Audit-এ কারণ দেখুন।")

    setup_audit = lab_result.get("setup_audit", pd.DataFrame())
    with st.expander("All matched BOS/CHoCH setup audit", expanded=False):
        if setup_audit is not None and not setup_audit.empty:
            st.dataframe(setup_audit, use_container_width=True, hide_index=True)
            st.download_button(
                "Download Setup Audit CSV",
                setup_audit.to_csv(index=False).encode("utf-8"),
                file_name=f"{symbol}_bos_choch_setup_audit.csv",
                mime="text/csv",
                key=f"download_bos_setup_audit_{symbol}",
            )
        else:
            st.info("কোনো matched setup audit row নেই।")
elif lab_result is not None:
    st.info("আগের Test অন্য symbol-এর ছিল। বর্তমান symbol-এর জন্য আবার Run চাপুন।")
else:
    st.info("উপরের parameter যাচাই করে Run BOS/CHoCH Head-to-Head Test চাপুন।")
