import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="DSE Smart Money Monitor",
    page_icon="📈",
    layout="wide"
)

st.title("🇧🇩 DSE Smart Money Monitor")
st.caption("Advanced Smart Money Concepts & Market Structure Analysis | Version 6.7")

st.info(
    "Data Source: DSE market data and StockNow historical OHLCV. "
    "Data availability and publication delay depend on the source."
)

@st.cache_data(ttl=60, show_spinner=False)
def get_current_trade_data():
    try:
        from bdshare import get_current_trade_data as dse_current_data
        data = dse_current_data()
        if data is None:
            return pd.DataFrame()
        if not isinstance(data, pd.DataFrame):
            data = pd.DataFrame(data)
        return data
    except Exception:
        return pd.DataFrame()

st.divider()
st.header("📊 DSE Market Overview")

market_data = get_current_trade_data()

if not market_data.empty:
    st.success(
        f"Market data loaded successfully. Total securities: {len(market_data)}"
    )
else:
    st.warning(
        "DSE market data পাওয়া যাচ্ছে না। "
        "Source availability অথবা connection পরীক্ষা করুন।"
    )
