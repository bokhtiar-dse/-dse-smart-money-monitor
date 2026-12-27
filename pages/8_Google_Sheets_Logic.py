import streamlit as st
import pandas as pd
import numpy as np

from storage import load_supabase_history
from smc_core import identify_supply_demand_zones

st.set_page_config(
    page_title="DSE Live Market Dashboard",
    page_icon="📊",
    layout="wide",
)

st.title("📊 DSE Live Market Dashboard")
st.caption(
    "Google Sheets-এর মতো multi-share live market table। "
    "সর্বশেষ DSE quote এবং Supabase-এ থাকা validated daily OHLCV দিয়ে Demand/Supply zone হিসাব করা হয়।"
)

@st.cache_data(ttl=60, show_spinner=False)
def load_dse_quotes():
    from bdshare import get_current_trade_data
    data = get_current_trade_data()
    if data is None:
        return pd.DataFrame()
    return data if isinstance(data, pd.DataFrame) else pd.DataFrame(data)

@st.cache_data(ttl=3600, show_spinner=False)
def load_dse_symbols():
    from bdshare import get_current_trading_code
    data = get_current_trading_code()
    if data is None:
        return []
    frame = data if isinstance(data, pd.DataFrame) else pd.DataFrame(data)
    for col in frame.columns:
        if str(col).strip().lower() in {"trading code", "trading_code", "symbol", "code"}:
            return sorted(frame[col].dropna().astype(str).str.strip().str.upper().unique().tolist())
    return []

@st.cache_data(ttl=900, show_spinner=False)
def load_symbol_history(symbol):
    return load_supabase_history(symbol)

def norm_col(value):
    return "".join(ch for ch in str(value).lower() if ch.isalnum())

def find_col(frame, aliases):
    lookup = {norm_col(c): c for c in frame.columns}
    for alias in aliases:
        if norm_col(alias) in lookup:
            return lookup[norm_col(alias)]
    return None

def as_number(value):
    try:
        return float(str(value).replace(",", "").replace("%", "").strip())
    except (TypeError, ValueError):
        return np.nan

def zone_label(price, demand, supply, threshold):
    if demand is not None:
        p, d = float(demand["Proximal"]), float(demand["Distal"])
        upper, lower = max(p, d), min(p, d)
        if lower <= price <= upper:
            demand_status = "🟢 Inside Demand Zone"
        elif price < lower:
            demand_status = "⚠️ Demand Breakdown"
        else:
            distance = (price - upper) / upper * 100 if upper else np.nan
            demand_status = "🟡 Near Demand" if distance <= threshold else "❌ Too Far from Demand"
    else:
        demand_status = "Demand Zone N/A"

    if supply is not None:
        p, d = float(supply["Proximal"]), float(supply["Distal"])
        upper, lower = max(p, d), min(p, d)
        if price > upper:
            supply_status = "🚨 Supply Breakout"
        elif lower <= price <= upper:
            supply_status = "🟢 Inside Supply Zone"
        else:
            supply_status = "Supply Zone Above Price"
    else:
        supply_status = "Supply Zone N/A"

    # Show the more urgent structural event first.
    if "Breakdown" in demand_status:
        return demand_status
    if "Breakout" in supply_status:
        return supply_status
    if "Inside Demand" in demand_status:
        return demand_status
    if "Inside Supply" in supply_status:
        return supply_status
    return demand_status if demand_status != "Demand Zone N/A" else supply_status

def build_dashboard(quotes, symbols, proximity_threshold):
    if quotes.empty:
        return pd.DataFrame(), "DSE quote feed থেকে কোনো data পাওয়া যায়নি।"
    code_col = find_col(quotes, ["Trading Code", "Trading_Code", "Symbol", "Code"])
    price_col = find_col(quotes, ["LTP", "Last Traded Price", "Close", "Current Price"])
    if code_col is None or price_col is None:
        return pd.DataFrame(), (
            "DSE quote feed-এর Trading Code/LTP column শনাক্ত করা যায়নি। "
            f"প্রাপ্ত columns: {', '.join(map(str, quotes.columns))}"
        )

    q = quotes.copy()
    q["_symbol"] = q[code_col].astype(str).str.strip().str.upper()
    q["_price"] = q[price_col].map(as_number)
    optional = {
        "Category": find_col(q, ["Category", "Market Category"]),
        "Sector": find_col(q, ["Sector", "Sector Name"]),
        "Company Status": find_col(q, ["Company Status", "Status"]),
    }
    quote_map = {str(r["_symbol"]): r for _, r in q.iterrows()}
    rows = []
    failures = []

    progress = st.progress(0, text="Selected shares-এর zone হিসাব হচ্ছে...")
    for index, symbol in enumerate(symbols):
        quote = quote_map.get(symbol)
        price = np.nan if quote is None else quote["_price"]
        category = "N/A" if quote is None or optional["Category"] is None else quote[optional["Category"]]
        sector = "N/A" if quote is None or optional["Sector"] is None else quote[optional["Sector"]]
        company_status = "N/A" if quote is None or optional["Company Status"] is None else quote[optional["Company Status"]]

        demand = supply = None
        history_count = 0
        history_date = "N/A"
        try:
            history = load_symbol_history(symbol)
            if not history.empty:
                history_count = len(history)
                history_date = pd.to_datetime(history["Date"], errors="coerce").max()
                zones = identify_supply_demand_zones(history)
                if not zones.empty:
                    zones = zones.copy()
                    zones["Zone Date"] = pd.to_datetime(zones["Zone Date"], errors="coerce", utc=True)
                    if pd.notna(price):
                        d = zones[zones["Zone Type"] == "Demand"].copy()
                        s = zones[zones["Zone Type"] == "Supply"].copy()
                        if not d.empty:
                            d["_distance"] = np.where(
                                price < d["Distal"], d["Distal"] - price,
                                np.where(price > d["Proximal"], price - d["Proximal"], 0)
                            )
                            demand = d.sort_values(["_distance", "Zone Date"], ascending=[True, False]).iloc[0]
                        if not s.empty:
                            s["_distance"] = np.where(
                                price > s["Distal"], price - s["Distal"],
                                np.where(price < s["Proximal"], s["Proximal"] - price, 0)
                            )
                            supply = s.sort_values(["_distance", "Zone Date"], ascending=[True, False]).iloc[0]
        except Exception as error:
            failures.append(f"{symbol}: {str(error)[:120]}")

        if pd.isna(price):
            live_status = "Quote Unavailable"
            demand_distance = "N/A"
            proximity = "N/A"
        else:
            live_status = zone_label(float(price), demand, supply, proximity_threshold)
            if demand is None:
                demand_distance, proximity = "N/A", "No Demand Zone"
            else:
                upper = max(float(demand["Proximal"]), float(demand["Distal"]))
                lower = min(float(demand["Proximal"]), float(demand["Distal"]))
                if lower <= float(price) <= upper:
                    demand_distance, proximity = "Inside Zone", "Inside Zone"
                else:
                    pct = (float(price) - upper) / upper * 100
                    direction = "UP" if pct >= 0 else "DOWN"
                    demand_distance = f"{abs(pct):.2f}% {direction}"
                    proximity = "Near Zone" if abs(pct) <= proximity_threshold else f"Too Far (>{proximity_threshold:g}%)"

        rows.append({
            "Stock Ticker": symbol,
            "Current Price": price,
            "Category": category,
            "Sector": sector,
            "Company Status": company_status,
            "Daily Demand Low": np.nan if demand is None else min(float(demand["Proximal"]), float(demand["Distal"])),
            "Daily Demand High": np.nan if demand is None else max(float(demand["Proximal"]), float(demand["Distal"])),
            "Daily Supply Low": np.nan if supply is None else min(float(supply["Proximal"]), float(supply["Distal"])),
            "Daily Supply High": np.nan if supply is None else max(float(supply["Proximal"]), float(supply["Distal"])),
            "Live Status / Signal": live_status,
            "Distance % from Demand": demand_distance,
            "Demand Proximity": proximity,
            "Stored Candles": history_count,
            "History Through": history_date,
        })
        progress.progress((index + 1) / max(len(symbols), 1), text=f"{index + 1}/{len(symbols)}: {symbol}")
    progress.empty()
    result = pd.DataFrame(rows)
    if not result.empty:
        result["Current Price"] = pd.to_numeric(result["Current Price"], errors="coerce").round(2)
        for col in ["Daily Demand Low", "Daily Demand High", "Daily Supply Low", "Daily Supply High"]:
            result[col] = pd.to_numeric(result[col], errors="coerce").round(2)
    return result, "\n".join(failures[:15])

try:
    symbols = load_dse_symbols()
except Exception as error:
    symbols = []
    st.error(f"DSE share list load failed: {str(error)[:250]}")

try:
    quotes = load_dse_quotes()
except Exception as error:
    quotes = pd.DataFrame()
    st.error(f"DSE live quote load failed: {str(error)[:250]}")

if not symbols and not quotes.empty:
    code_col = find_col(quotes, ["Trading Code", "Trading_Code", "Symbol", "Code"])
    if code_col:
        symbols = sorted(quotes[code_col].dropna().astype(str).str.strip().str.upper().unique().tolist())

st.subheader("Share Selection")
st.caption(f"DSE tradeable share list: {len(symbols):,} symbols. Select one, multiple, or all shares.")
all_selected = st.checkbox("Select All Shares", value=False, help="সব শেয়ার একসঙ্গে নির্বাচন করলে প্রতিটি শেয়ারের Supabase history আলাদাভাবে পড়া হবে; সময় বেশি লাগতে পারে।")
default_selection = symbols if all_selected else (symbols[:1] if symbols else [])
selected_symbols = st.multiselect(
    "Search and select shares",
    options=symbols,
    default=default_selection,
    placeholder="Ticker লিখে খুঁজুন; একাধিক share নির্বাচন করুন",
)
threshold = st.number_input("Demand proximity threshold (%)", min_value=0.5, max_value=20.0, value=5.0, step=0.5)
refresh_col, status_col = st.columns([1, 3])
with refresh_col:
    refresh = st.button("🔄 Refresh Live Dashboard", type="primary", use_container_width=True)
with status_col:
    st.caption("DSE quote cache: 60 seconds | Stored daily OHLCV cache: 15 minutes")

if all_selected:
    selected_symbols = symbols

if refresh:
    load_dse_quotes.clear()
    load_symbol_history.clear()
    st.rerun()

if selected_symbols:
    st.subheader("Live Market & Daily Zone Monitor")
    st.caption(
        "Live Status বর্তমান quote ও সর্বশেষ stored daily zone থেকে নির্ণীত। "
        "DSE quote source-এর publication delay থাকতে পারে; এটি exchange tick-by-tick guarantee নয়।"
    )
    if len(selected_symbols) > 30:
        st.warning(
            f"{len(selected_symbols)}টি share নির্বাচন করা হয়েছে। "
            "একসঙ্গে অনেক symbol-এর history পড়তে সময় লাগতে পারে; ছোট batch-এ নির্বাচন করলে দ্রুত হবে।"
        )
    with st.spinner("Market quote ও stored OHLCV বিশ্লেষণ হচ্ছে..."):
        dashboard, errors = build_dashboard(quotes, selected_symbols, threshold)
    if not dashboard.empty:
        st.dataframe(
            dashboard,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Current Price": st.column_config.NumberColumn(format="%.2f"),
                "Daily Demand Low": st.column_config.NumberColumn(format="%.2f"),
                "Daily Demand High": st.column_config.NumberColumn(format="%.2f"),
                "Daily Supply Low": st.column_config.NumberColumn(format="%.2f"),
                "Daily Supply High": st.column_config.NumberColumn(format="%.2f"),
            },
        )
        st.download_button(
            "⬇️ Download Dashboard CSV",
            data=dashboard.to_csv(index=False).encode("utf-8-sig"),
            file_name="dse_live_market_dashboard.csv",
            mime="text/csv",
        )
        st.caption(
            "যেসব share-এর Supabase history নেই, তাদের zone field ফাঁকা থাকবে। "
            "এই page নিজে থেকে synthetic candle তৈরি বা missing OHLCV পূরণ করে না।"
        )
    if errors:
        with st.expander("History / Zone calculation warnings"):
            st.code(errors)
else:
    st.info("Dashboard দেখতে উপরের তালিকা থেকে অন্তত একটি share নির্বাচন করুন।")

st.divider()
with st.expander("Original Google Sheets Script Logic Reference"):
    st.caption("এটি আপনার দেওয়া Apps Script-এর reference; Live Dashboard-এর zone engine থেকে আলাদা।")
    logic_rows = [
        {"Function": "GET_DSE_PRICE(ticker)", "কাজ": "DSE Old Site থেকে LTP আনে।", "Source": "old.dsebd.org"},
        {"Function": "GET_DSE_CATEGORY(ticker)", "কাজ": "Market Category আনে; source script-এ duplicate function name ছিল।", "Source": "AmarStock / DSE"},
        {"Function": "GET_DSE_SECTOR(ticker)", "কাজ": "Sector map/API থেকে sector আনে।", "Source": "Script map / AmarStock"},
        {"Function": "GET_DSE_LIVE(stockSymbol, dataType)", "কাজ": "Price, Change, Volume, High, Low আনে।", "Source": "DSE AJAX"},
        {"Function": "GET_TECHNICAL_INDICATOR(symbol, type)", "কাজ": "EMA20, RSI14, Trend, EMA50/EMA200 crossover হিসাব করে।", "Source": "AmarStock candles"},
        {"Function": "GET_ALL_INDICATORS(symbol)", "কাজ": "চারটি indicator একসঙ্গে ফেরত দেয়।", "Source": "AmarStock candles"},
    ]
    st.dataframe(pd.DataFrame(logic_rows), use_container_width=True, hide_index=True)
