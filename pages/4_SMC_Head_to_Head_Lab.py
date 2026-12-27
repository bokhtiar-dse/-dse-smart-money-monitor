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

# Standalone historical-data loader: the Lab can load a stored share without
# requiring the user to visit the main dashboard first.
from storage import (
    storage_status,
    get_symbols_with_history,
    load_supabase_history,
    load_r2_history,
)
from data_quality import prepare_analysis_data
from corporate_action_engine import adjust_ohlcv
import json
import streamlit.components.v1 as components


def render_table_copy_button(dataframe, key):
    """Render a per-table CSV copy button below a displayed result table."""
    if dataframe is None or dataframe.empty:
        return
    csv_text = dataframe.to_csv(index=False)
    payload = json.dumps(csv_text)
    html = f"""
    <div style="display:flex;justify-content:flex-start;margin:2px 0 8px 0;">
      <button id="copy-{key}" style="padding:6px 14px;border:1px solid #888;border-radius:6px;background:transparent;cursor:pointer;font-size:14px;">
        📋 Copy table
      </button>
      <span id="status-{key}" style="margin-left:10px;font-size:13px;align-self:center;"></span>
    </div>
    <script>
    const csv = {payload};
    const btn = document.getElementById("copy-{key}");
    const status = document.getElementById("status-{key}");
    btn.addEventListener("click", async () => {{
      try {{
        if (navigator.clipboard && window.isSecureContext) {{
          await navigator.clipboard.writeText(csv);
        }} else {{
          const area = document.createElement("textarea");
          area.value = csv;
          area.style.position = "fixed";
          area.style.opacity = "0";
          document.body.appendChild(area);
          area.select();
          const copied = document.execCommand("copy");
          area.remove();
          if (!copied) throw new Error("copy command unavailable");
        }}
        status.textContent = "Copied!";
      }} catch (err) {{ status.textContent = "Copy failed — browser permission needed."; }}
    }});
    </script>
    """
    components.html(html, height=42)

_current_df = st.session_state.get("historical_data")
if not isinstance(_current_df, pd.DataFrame):
    _current_df = pd.DataFrame()
_current_symbol = str(st.session_state.get("selected_symbol", "") or "")

st.subheader("📥 Load Share Historical Data")
st.caption(
    "এই Lab থেকেই Supabase / Backblaze B2-তে সংরক্ষিত শেয়ারের Historical Data "
    "নির্বাচন করে Load করতে পারবেন। Main Dashboard-এ যাওয়ার প্রয়োজন নেই।"
)

try:
    _storage_status = storage_status()
    _stored_symbols = sorted(set(get_symbols_with_history())) if _storage_status.get("supabase") else []
    if not _stored_symbols and _storage_status.get("r2"):
        st.info("Supabase-এ stored-symbol তালিকা পাওয়া যায়নি। Backblaze B2 থেকে load করতে Trading Code লিখুন।")
except Exception as _list_error:
    _stored_symbols = []
    st.warning(f"Stored share list load করা যায়নি: {_list_error}")

if _current_symbol and _current_symbol not in _stored_symbols:
    _stored_symbols = sorted(set(_stored_symbols + [_current_symbol]))

_load_col1, _load_col2 = st.columns([2, 1])
with _load_col1:
    if _stored_symbols:
        _default_index = _stored_symbols.index(_current_symbol) if _current_symbol in _stored_symbols else 0
        _lab_symbol_choice = st.selectbox(
            "Share / Trading Code",
            _stored_symbols,
            index=_default_index,
            key="bos_lab_share_selector",
        )
    else:
        _lab_symbol_choice = st.text_input(
            "Share / Trading Code",
            value=_current_symbol or "1JANATAMF",
            key="bos_lab_share_manual",
        ).strip().upper()
with _load_col2:
    st.write("")
    _load_lab_history = st.button(
        "📥 Load Historical Data",
        type="primary",
        use_container_width=True,
        key="bos_lab_load_history",
    )

if _load_lab_history:
    _requested_symbol = str(_lab_symbol_choice).strip().upper()
    if not _requested_symbol:
        st.error("একটি Share Trading Code নির্বাচন / লিখুন।")
    else:
        try:
            with st.spinner(f"{_requested_symbol}: stored Historical Data load হচ্ছে..."):
                _history = pd.DataFrame()
                _loaded_source = None
                if _storage_status.get("supabase"):
                    _history = load_supabase_history(_requested_symbol)
                    if not _history.empty:
                        _loaded_source = "Supabase"
                if _history.empty and _storage_status.get("r2"):
                    _history = load_r2_history(_requested_symbol)
                    if not _history.empty:
                        _loaded_source = "Backblaze B2"

                if _history.empty:
                    st.error(
                        f"{_requested_symbol}: Supabase / Backblaze B2-তে Historical Data পাওয়া যায়নি। "
                        "এই Lab loader বর্তমানে StockNow থেকে নতুন করে download করে না।"
                    )
                else:
                    _history = _history.copy()
                    _history["Date"] = pd.to_datetime(_history["Date"], utc=True, errors="coerce")
                    for _column in ["Open", "High", "Low", "Close", "Volume"]:
                        _history[_column] = pd.to_numeric(_history[_column], errors="coerce")

                    _required = ["Date", "Open", "High", "Low", "Close", "Volume"]
                    if _history[_required].isna().any().any():
                        raise ValueError("Stored data-তে missing / non-numeric OHLCV value আছে; data silently বাদ বা সংশোধন করা হয়নি।")
                    if _history["Date"].duplicated().any():
                        raise ValueError("Stored data-তে duplicate Date পাওয়া গেছে; আগে audit প্রয়োজন।")
                    _history = _history.sort_values("Date").reset_index(drop=True)
                    if (_history["Volume"] < 0).any():
                        raise ValueError("Stored data-তে negative Volume পাওয়া গেছে।")

                    _invalid_mask = (
                        (_history["High"] < _history[["Open", "Low", "Close"]].max(axis=1))
                        | (_history["Low"] > _history[["Open", "High", "Close"]].min(axis=1))
                        | (_history["High"] < _history["Low"])
                        | (_history[["Open", "High", "Low", "Close"]] <= 0).any(axis=1)
                    )
                    _invalid_rows = _history.loc[_invalid_mask].copy().reset_index(drop=True)
                    _valid_history = _history.loc[~_invalid_mask].copy().reset_index(drop=True)
                    if _valid_history.empty:
                        raise ValueError("কোনো structurally valid OHLCV candle পাওয়া যায়নি।")

                    _valid_history, _metadata_audit = prepare_analysis_data(
                        _valid_history,
                        _requested_symbol,
                        corporate_actions=None,
                        suspensions="data/suspensions.csv",
                        date_col="Date",
                    )
                    _valid_history, _corporate_audit = adjust_ohlcv(
                        _valid_history,
                        _requested_symbol,
                        events="data/corporate_action_events.csv",
                        date_col="Date",
                        close_col="Close",
                    )
                    if _valid_history.empty:
                        raise ValueError("Verified metadata rules প্রয়োগের পর কোনো valid candle অবশিষ্ট নেই।")

                    st.session_state.raw_historical_data = _history.copy()
                    st.session_state.historical_data = _valid_history.copy()
                    st.session_state.invalid_ohlc_data = _invalid_rows
                    st.session_state.selected_symbol = _requested_symbol
                    st.session_state.pop("bos_choch_lab_result", None)
                    st.session_state.pop("bos_choch_lab_symbol", None)
                    st.success(
                        f"{_requested_symbol}: {_loaded_source} থেকে "
                        f"{len(_valid_history):,} valid candles load হয়েছে।"
                    )
                    st.caption(
                        f"Source rows: {len(_history):,} | "
                        f"Structurally invalid rows excluded: {len(_invalid_rows):,} | "
                        f"Date range: {_valid_history['Date'].min().date()} to {_valid_history['Date'].max().date()}"
                    )
                    if not _invalid_rows.empty:
                        st.warning(
                            f"{len(_invalid_rows):,}টি invalid source candle সংশোধন করা হয়নি; "
                            "শুধু analysis থেকে বাদ রাখা হয়েছে। নিচে audit দেখুন।"
                        )
                        with st.expander("Excluded invalid source candles", expanded=False):
                            st.dataframe(_invalid_rows, use_container_width=True, hide_index=True)
        except Exception as _load_error:
            st.error(f"Historical Data load failed: {_load_error}")

df = st.session_state.get("historical_data")
symbol = str(st.session_state.get("selected_symbol", "DSE"))

if df is None or not isinstance(df, pd.DataFrame) or df.empty:
    st.info("উপরের Share নির্বাচন করে **Load Historical Data** চাপুন।")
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
    render_table_copy_button(comparison, "performance-comparison")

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
    render_table_copy_button(pd.DataFrame(diag_rows, columns=["Audit Item", "Count"]), "setup-audit-summary")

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
            render_table_copy_button(trades, f"trades-{suffix if (suffix := ("traditional" if label.startswith("Traditional") else "demand_7of7")) else "trades"}-{symbol}")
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
            render_table_copy_button(setup_audit, f"setup-audit-{symbol}")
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
