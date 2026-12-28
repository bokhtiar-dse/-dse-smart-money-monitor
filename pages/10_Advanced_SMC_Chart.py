import streamlit as st

from smc_dashboard_inline import (
    get_dse_current_trading_codes,
    render_advanced_smc_chart_only,
)
from market_data_sync import get_live_daily_candle
from storage import get_share_universe, get_symbols_with_history

st.set_page_config(page_title="Advanced SMC Chart", page_icon="📈", layout="wide")
st.title("📈 Complete Smart Money Concepts Dashboard")
st.caption(
    "এখানে শুধু Advanced SMC Chart ও Chart Controls থাকবে। "
    "সম্পূর্ণ SMC Analysis-এর জন্য Main App-এর Run SMC ব্যবহার করুন।"
)


@st.cache_data(ttl=3600, show_spinner=False)
def load_dse_share_options():
    symbols = set()
    try:
        symbols.update(get_dse_current_trading_codes() or [])
    except Exception:
        pass
    try:
        symbols.update(get_symbols_with_history() or [])
    except Exception:
        pass
    try:
        universe = get_share_universe() or []
        symbols.update(
            str(row.get("symbol", "")).strip().upper()
            for row in universe
        )
    except Exception:
        pass
    return sorted(symbol for symbol in symbols if symbol)


with st.spinner("DSE Share List Load হচ্ছে..."):
    share_options = load_dse_share_options()

if not share_options:
    st.error(
        "DSE Share List পাওয়া যায়নি। DSE source বা Supabase Share Universe যাচাই করুন।"
    )
else:
    from datetime import datetime
    import pandas as pd

    default_symbol = "SQURPHARMA" if "SQURPHARMA" in share_options else share_options[0]
    active_symbol = st.session_state.get("advanced_chart_selected_share", default_symbol)

    if "advanced_chart_selected_share" not in st.session_state:
        st.session_state["advanced_chart_selected_share"] = default_symbol
    active_symbol = st.session_state["advanced_chart_selected_share"]

    # Main chart occupies the left; the persistent share-selection panel stays on the right.
    chart_left, chart_right = st.columns([5, 1.3], gap="small")

    with chart_left:
        timeframe_label = st.radio(
            "Timeframe",
            options=["D", "W", "M", "6M"],
            horizontal=True,
            index=0,
            key="advanced_chart_timeframe_selector",
            format_func=lambda value: {
                "D": "D · Daily",
                "W": "W · Weekly",
                "M": "M · Monthly",
                "6M": "6M · Half-Yearly",
            }[value],
        )
        timeframe_map = {
            "D": "Daily",
            "W": "Weekly",
            "M": "Monthly",
            "6M": "Half-Yearly",
        }
        selected_timeframe = timeframe_map[timeframe_label]
        selected_symbol = st.session_state["advanced_chart_selected_share"]
        st.subheader(f"{selected_symbol} — Advanced SMC Chart")
        chart_slot = st.empty()

    with chart_right:
        st.markdown("### All Shares")
        st.caption(f"{len(share_options)} Shares")
        share_event = st.dataframe(
            pd.DataFrame({"Code": share_options}),
            hide_index=True,
            height=690,
            use_container_width=True,
            on_select="rerun",
            selection_mode="single-row",
            key="advanced_chart_all_shares_table",
        )
        selected_rows = share_event.selection.rows if share_event is not None else []
        if selected_rows:
            chosen = share_options[selected_rows[0]]
            if chosen != active_symbol:
                st.session_state["advanced_chart_selected_share"] = chosen
                st.rerun()

    @st.fragment(run_every=5)
    def refresh_selected_chart(symbol, chart_timeframe):
        """Poll only the selected symbol and redraw only on a quote/timeframe change."""
        try:
            live_candle = get_live_daily_candle(symbol)
            if live_candle is not None and not live_candle.empty:
                row = live_candle.iloc[-1]
                quote_signature = (
                    str(row.get("Date")),
                    float(row["Open"]),
                    float(row["High"]),
                    float(row["Low"]),
                    float(row["Close"]),
                    float(row["Volume"]),
                )
            else:
                quote_signature = ("NO_FRESH_QUOTE",)

            previous_symbol = st.session_state.get("_live_chart_active_symbol")
            previous_timeframe = st.session_state.get("_live_chart_active_timeframe")
            signature_key = f"_live_chart_signature_{symbol}"
            previous_signature = st.session_state.get(signature_key)

            if (
                previous_symbol != symbol
                or previous_timeframe != chart_timeframe
                or previous_signature != quote_signature
            ):
                st.session_state["_live_chart_active_symbol"] = symbol
                st.session_state["_live_chart_active_timeframe"] = chart_timeframe
                st.session_state[signature_key] = quote_signature
                with chart_slot.container():
                    render_advanced_smc_chart_only(
                        symbol, live_candle=live_candle, timeframe=chart_timeframe
                    )
                st.caption(
                    f"{symbol}: Live Feed পরীক্ষা সম্পন্ন · Candle পরিবর্তন হলে Chart Update হবে"
                )
            else:
                st.caption(
                    f"{symbol}: নতুন OHLCV পরিবর্তন পাওয়া যায়নি · আগের Chart অপরিবর্তিত"
                )
        except Exception as live_error:
            st.warning(f"{symbol}: Live Feed পাওয়া যায়নি — {live_error}")

    with chart_left:
        refresh_selected_chart(selected_symbol, selected_timeframe)
