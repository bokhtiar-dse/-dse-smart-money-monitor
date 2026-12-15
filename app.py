
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="DSE Smart Money Monitor",
    page_icon="📈",
    layout="wide"
)

st.title("🇧🇩 DSE Smart Money Monitor")
st.caption("Bangladesh Stock Market Analytics")

st.warning(
    "DEMO MODE: নিচের তথ্য কাল্পনিক। "
    "এগুলো বাস্তব DSE Market Price নয়।"
)

st.subheader("Market Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Market Index", "Demo", "—")
c2.metric("Market Status", "Demo")
c3.metric("Data Source", "Sample Data")

st.divider()

st.subheader("My Share Watchlist")

data = {
    "Company": ["Company A", "Company B", "Company C"],
    "Trading Code": ["DEMO1", "DEMO2", "DEMO3"],
    "Price (৳)": [100, 125, 80],
    "Change (%)": [2.5, -1.2, 0.8],
    "Volume": [50000, 32000, 45000]
}

df = pd.DataFrame(data)

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)

st.subheader("Price Analysis")

selected = st.selectbox(
    "Select Demo Company",
    df["Trading Code"]
)

company_data = df[df["Trading Code"] == selected]

st.metric(
    "Demo Share Price",
    f"৳{company_data['Price (৳)'].iloc[0]}"
)

st.subheader("Smart Money Concept (SMC)")

st.info(
    "SMC Engine will be added in the next development stage."
)

st.write("Planned features:")
st.write("- Break of Structure (BOS)")
st.write("- Change of Character (CHoCH)")
st.write("- Order Blocks")
st.write("- Fair Value Gaps (FVG)")
st.write("- Liquidity Sweep")

st.divider()

st.caption(
    "DSE Smart Money Monitor | Development Version 1.0"
)
