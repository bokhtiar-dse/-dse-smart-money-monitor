import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Google Sheets Logic",
    page_icon="📋",
    layout="wide",
)

st.title("📋 Google Sheets Logic")
st.caption(
    "আপনার দেওয়া Google Apps Script থেকে পাওয়া Function ও Calculation Logic-এর তালিকা। "
    "এটি শুধু Logic Reference Table; এখানে কোনো live API call চালানো হয় না।"
)

logic_rows = [
    {
        "ক্রম": 1,
        "Function": "GET_DSE_PRICE(ticker)",
        "কাজ": "DSE Old Site-এর scroll page থেকে নির্দিষ্ট শেয়ারের LTP বের করে।",
        "ডেটা সোর্স": "old.dsebd.org",
        "Output": "সংখ্যাসূচক LTP / HTTP Error / N/A",
    },
    {
        "ক্রম": 2,
        "Function": "DSE_PRICE(ticker)",
        "কাজ": "GET_DSE_PRICE-এর Alias হিসেবে একই LTP ফেরত দেয়।",
        "ডেটা সোর্স": "GET_DSE_PRICE",
        "Output": "LTP",
    },
    {
        "ক্রম": 3,
        "Function": "GET_DSE_CATEGORY(ticker) — AmarStock",
        "কাজ": "API response-এর MarketClass field থেকে Market Category নেয়।",
        "ডেটা সোর্স": "cloud.amarstock.com",
        "Output": "A / B / N / Z অথবা Busy / N/A / Error",
    },
    {
        "ক্রম": 4,
        "Function": "GET_DSE_CATEGORY(ticker) — DSE",
        "কাজ": "DSE Company page-এর HTML থেকে Market Category খোঁজে।",
        "ডেটা সোর্স": "dsebd.org",
        "Output": "Market Category / N/A / Error",
    },
    {
        "ক্রম": 5,
        "Function": "GET_DSE_SECTOR(ticker)",
        "কাজ": "প্রথমে hardcoded Sector Map-এ Trading Code খোঁজে; না পেলে AmarStock API-তে SectorName খোঁজে।",
        "ডেটা সোর্স": "Script-এর Sector Map + api.amarstock.com",
        "Output": "Sector Name / Not Found",
    },
    {
        "ক্রম": 6,
        "Function": "GET_DSE_LIVE(stockSymbol, dataType)",
        "কাজ": "Live Price, Change, Volume, High ও Low ফেরত দেওয়ার চেষ্টা করে; Price না পেলে scroll-page fallback আছে।",
        "ডেটা সোর্স": "DSE AJAX + DSE scroll page",
        "Output": "Price / Change / Volume / High / Low",
    },
    {
        "ক্রম": 7,
        "Function": "GET_TECHNICAL_INDICATOR(symbol, type)",
        "কাজ": "Historical daily Close Price দিয়ে EMA20, RSI14, Trend ও EMA50/EMA200 Crossover হিসাব করে।",
        "ডেটা সোর্স": "cloud.amarstock.com candle API",
        "Output": "একটি নির্বাচিত Indicator",
    },
    {
        "ক্রম": 8,
        "Function": "GET_ALL_INDICATORS(symbol)",
        "কাজ": "একই candle data থেকে EMA20, RSI14, Trend ও Crossover একসঙ্গে ফেরত দেয়।",
        "ডেটা সোর্স": "cloud.amarstock.com candle API",
        "Output": "চারটি Indicator-এর এক সারির Array",
    },
]

logic_df = pd.DataFrame(logic_rows)
st.subheader("১. মূল Function তালিকা")
st.dataframe(logic_df, use_container_width=True, hide_index=True)
st.download_button(
    "⬇️ Download Function Table (CSV)",
    data=logic_df.to_csv(index=False).encode("utf-8-sig"),
    file_name="google_sheets_logic_functions.csv",
    mime="text/csv",
    use_container_width=False,
)

indicator_rows = [
    {"Indicator": "EMA 20", "Script-এ ব্যবহৃত নিয়ম": "প্রথম ২০টি Close দিয়ে SMA seed; এরপর EMA smoothing।", "Output": "EMA value"},
    {"Indicator": "RSI 14", "Script-এ ব্যবহৃত নিয়ম": "প্রথম ১৪টি Close-to-Close change দিয়ে average gain/loss; এরপর 13-period smoothing।", "Output": "0–100 RSI value"},
    {"Indicator": "Trend", "Script-এ ব্যবহৃত নিয়ম": "সর্বশেষ Close > EMA20 হলে Bullish; Close < EMA20 হলে Bearish; সমান হলে Neutral।", "Output": "Bullish / Bearish / Neutral"},
    {"Indicator": "Golden Cross", "Script-এ ব্যবহৃত নিয়ম": "আগের EMA50 ≤ EMA200 এবং বর্তমান EMA50 > EMA200।", "Output": "Golden Cross (Buy)"},
    {"Indicator": "Death Cross", "Script-এ ব্যবহৃত নিয়ম": "আগের EMA50 ≥ EMA200 এবং বর্তমান EMA50 < EMA200।", "Output": "Death Cross (Sell)"},
    {"Indicator": "Bullish Zone", "Script-এ ব্যবহৃত নিয়ম": "বর্তমান EMA50 > EMA200, কিন্তু নতুন crossover না হলে।", "Output": "Bullish Zone"},
    {"Indicator": "Bearish Zone", "Script-এ ব্যবহৃত নিয়ম": "বর্তমান EMA50 ≤ EMA200, এবং অন্য crossover condition না হলে।", "Output": "Bearish Zone"},
]
indicator_df = pd.DataFrame(indicator_rows)
st.subheader("২. Technical Indicator Calculation")
st.dataframe(indicator_df, use_container_width=True, hide_index=True)
st.download_button(
    "⬇️ Download Indicator Table (CSV)",
    data=indicator_df.to_csv(index=False).encode("utf-8-sig"),
    file_name="google_sheets_logic_indicators.csv",
    mime="text/csv",
)

st.subheader("৩. Source Code Review Notes")
notes = [
    {
        "বিষয়": "Duplicate Function Name",
        "পর্যবেক্ষণ": "GET_DSE_CATEGORY(ticker) একই নামে দুইবার সংজ্ঞায়িত। Apps Script-এ পরের সংজ্ঞাটি আগেরটিকে override করতে পারে।",
        "অবস্থা": "Review প্রয়োজন",
    },
    {
        "বিষয়": "GET_DSE_LIVE Volume Mapping",
        "পর্যবেক্ষণ": "কোডে liveVolume-এ total_trades field-কে অগ্রাধিকার দেওয়া হয়েছে; এটি সত্যিকারের share volume কি না, API schema দিয়ে যাচাই করা হয়নি।",
        "অবস্থা": "API field যাচাই প্রয়োজন",
    },
    {
        "বিষয়": "GET_DSE_SECTOR Validation",
        "পর্যবেক্ষণ": "Ticker validation-এ /[bn]/ regex আছে; এটি lowercase করা ticker-এর বদলে uppercase ticker-এ b/n খোঁজে। বর্তমান কোডে এর আচরণ পরীক্ষা করা হয়নি।",
        "অবস্থা": "Code review প্রয়োজন",
    },
    {
        "বিষয়": "API Availability",
        "পর্যবেক্ষণ": "Script-এ DSE ও AmarStock endpoint ব্যবহার করা হয়েছে; এই পেজে কোনো endpoint live-test করা হয় না।",
        "অবস্থা": "Live verification হয়নি",
    },
    {
        "বিষয়": "Indicator Data Order",
        "পর্যবেক্ষণ": "EMA/RSI হিসাব API থেকে পাওয়া Close array-এর ক্রমে চলে; API data ascending নাকি descending, Script-এ sort করা হয়নি।",
        "অবস্থা": "যাচাই প্রয়োজন",
    },
]
notes_df = pd.DataFrame(notes)
st.dataframe(notes_df, use_container_width=True, hide_index=True)
st.download_button(
    "⬇️ Download Review Notes (CSV)",
    data=notes_df.to_csv(index=False).encode("utf-8-sig"),
    file_name="google_sheets_logic_review_notes.csv",
    mime="text/csv",
)

st.info(
    "নোট: এই পেজে আপনার আপলোড করা Apps Script-এর দৃশ্যমান Function ও Calculation Logic সাজানো হয়েছে। "
    "এখানে Formula/Logic-এর live ফলাফল বা API-এর বর্তমান সচলতা যাচাই করা হয়নি।"
)
