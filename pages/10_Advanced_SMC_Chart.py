import streamlit as st

from smc_dashboard_inline import (
    get_dse_current_trading_codes,
    render_advanced_smc_chart_only,
)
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
    default_symbol = "SQURPHARMA" if "SQURPHARMA" in share_options else share_options[0]
    selected_symbol = st.selectbox(
        "Select Share",
        options=share_options,
        index=share_options.index(default_symbol),
        key="advanced_chart_selected_share",
    )
    st.subheader(f"{selected_symbol} — Advanced SMC Chart")
    @st.fragment(run_every=300)
    def refresh_selected_chart(symbol):
        render_advanced_smc_chart_only(symbol)

    refresh_selected_chart(selected_symbol)
