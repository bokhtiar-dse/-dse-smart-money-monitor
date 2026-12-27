import streamlit as st
import pandas as pd
import numpy as np
from storage import load_supabase_history
from smc_core import identify_supply_demand_zones

st.set_page_config(page_title="DSE Live Market Dashboard", page_icon="📊", layout="wide")
st.title("📊 DSE Live Market Dashboard")
st.caption("Daily, Weekly ও Monthly Demand/Supply Zone, live quote, proximity এবং সম্ভাব্য Risk/Reward বিশ্লেষণ।")

@st.cache_data(ttl=60, show_spinner=False)
def load_dse_quotes():
    from bdshare import get_current_trade_data
    data = get_current_trade_data()
    return data if isinstance(data, pd.DataFrame) else pd.DataFrame(data) if data is not None else pd.DataFrame()

@st.cache_data(ttl=3600, show_spinner=False)
def load_dse_symbols():
    from bdshare import get_current_trading_code
    data = get_current_trading_code()
    if data is None: return []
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
    return next((lookup[norm_col(a)] for a in aliases if norm_col(a) in lookup), None)

def as_number(value):
    try:
        n = float(str(value).replace(",", "").replace("%", "").strip())
        return n if np.isfinite(n) else np.nan
    except (TypeError, ValueError):
        return np.nan

def make_period_history(history, timeframe):
    """Resample daily candles and exclude an unfinished current week/month."""
    x = history.copy()
    x["Date"] = pd.to_datetime(x["Date"], utc=True, errors="coerce")
    x = x.dropna(subset=["Date"]).sort_values("Date")
    if x.empty or timeframe == "Daily":
        return x
    x = x.set_index("Date")
    rule = "W-FRI" if timeframe == "Weekly" else "M"
    grouped = x.resample(rule, label="right", closed="right").agg({
        "Open":"first", "High":"max", "Low":"min", "Close":"last", "Volume":"sum"
    }).dropna(subset=["Open", "High", "Low", "Close"])
    today = pd.Timestamp.now(tz="Asia/Dhaka").date()
    grouped = grouped[grouped.index.date <= today]
    if len(grouped):
        last = grouped.index[-1]
        if timeframe == "Monthly" and last.year == today.year and last.month == today.month:
            grouped = grouped.iloc[:-1]
        elif timeframe == "Weekly" and last.isocalendar()[:2] == pd.Timestamp.now(tz="Asia/Dhaka").isocalendar()[:2]:
            grouped = grouped.iloc[:-1]
    return grouped.reset_index()

def pick_nearest_zone(zones, zone_type, price):
    if zones is None or zones.empty or pd.isna(price): return None
    candidates = zones[zones["Zone Type"] == zone_type].copy()
    if candidates.empty: return None
    candidates["Zone Date"] = pd.to_datetime(candidates["Zone Date"], utc=True, errors="coerce")
    low = candidates[["Proximal","Distal"]].min(axis=1)
    high = candidates[["Proximal","Distal"]].max(axis=1)
    candidates["_distance"] = np.where(price < low, low-price, np.where(price > high, price-high, 0.0))
    return candidates.sort_values(["_distance","Zone Date"], ascending=[True,False]).iloc[0]

def zone_metrics(price, demand, supply, threshold):
    """Excel-compatible status, distance and proximity calculations."""
    if pd.isna(price) or price <= 0:
        return ("Quote Unavailable", "N/A", "N/A", "N/A", "N/A")
    demand_inside = False
    if demand is None:
        demand_distance, demand_proximity = "N/A", "N/A"
    else:
        dl, dh = sorted([float(demand["Proximal"]), float(demand["Distal"])])
        demand_inside = dl <= price <= dh
        if demand_inside:
            demand_distance, demand_proximity = "🟢 Inside Zone", "🟢 Inside Zone"
        elif price < dl:
            pct = (dl - price) / dl * 100
            demand_distance, demand_proximity = f"-{pct:.2f}% Down", "⚠️ Breakdown"
        else:
            pct = (price - dh) / dh * 100
            demand_distance = f"{pct:.2f}% UP"
            demand_proximity = ("🔥 Entry Zone (0-2%)" if pct <= 2 else
                                "⏳ Watchlist (2-5%)" if pct <= 5 else
                                f"❌ Too Far (>{threshold:g}%)")
    supply_inside = False
    supply_breakout = False
    if supply is None:
        supply_distance, supply_proximity = "N/A", "N/A"
    else:
        sl, sh = sorted([float(supply["Proximal"]), float(supply["Distal"])])
        supply_inside = sl <= price <= sh
        supply_breakout = price > sh
        if supply_inside:
            supply_distance, supply_proximity = "🔴 Inside Supply", "🔴 Inside Supply"
        elif supply_breakout:
            pct = (price - sh) / sh * 100
            supply_distance, supply_proximity = f"{pct:.2f}% ওপরে", "🚀 Breakout"
        else:
            pct = (sl - price) / sl * 100
            supply_distance = f"-{pct:.2f}% নিচে"
            supply_proximity = ("🚨 Alert Zone (0-2% নিচে)" if pct <= 2 else
                                "⚠️ Near Supply (2-5% নিচে)" if pct <= 5 else
                                "✅ Safe Zone (>5% নিচে)")
    # Match the priority of the workbook's nested IF formula.
    if demand_inside:
        status = "🟢 Inside Demand Zone"
    elif supply_inside:
        status = "🔴 Inside Supply Zone"
    elif supply_breakout:
        status = "🚀 Supply Breakout!"
    elif demand is not None and price < min(float(demand["Proximal"]), float(demand["Distal"])):
        status = "⚠️ Demand Breakdown!"
    else:
        status = "⏳ Waiting"
    return status, demand_distance, demand_proximity, supply_distance, supply_proximity


def risk_reward(price, demand, supply):
    """Workbook rule: Entry=LTP, Stop=Demand Low, Target=Supply Low."""
    if pd.isna(price) or price <= 0 or demand is None or supply is None:
        return "N/A"
    demand_low = min(float(demand["Proximal"]), float(demand["Distal"]))
    supply_low = min(float(supply["Proximal"]), float(supply["Distal"]))
    if price <= demand_low or price >= supply_low or demand_low <= 0:
        return "N/A"
    loss = (price - demand_low) / price * 100
    gain = (supply_low - price) / price * 100
    if loss <= 0 or gain <= 0:
        return "N/A"
    rr = (supply_low - price) / (price - demand_low)
    verdict = "Avoid" if gain < 2 or rr < 2 else "Perfect"
    return f"{verdict} [1 : {rr:.1f} | L: {loss:.1f}% | G: {gain:.1f}%]"



SHUTDOWN_SYMBOLS = {"ACTIVEFINE", "APOLOISPAT", "ARAMITCEM", "AZIZPIPES", "CNATEX", "DACCADYE", "EMERALDOIL", "FAMILYTEX", "FARCHEM", "GBBPOWER", "GENERATIONNEXT", "GSPFINANCE", "HFL", "JUTESPINN", "KPCL", "KEYACOSMET", "KPPL", "MEGHNACOND", "MEGHNAPET", "MITHUNKNIT", "RINGSHINE", "SHURWID", "SHYAMPSUG", "TALLUSPIN", "USMANIAGL", "ZAHEENSPIN", "YPL", "ZAHINTEX"}
VULNERABLE_SYMBOLS = {"FSIBL", "SIBL", "ICBIBANK", "BIFC", "FAREASTFIN", "FIRSTFIN", "FASFIN", "ILFSL", "PLFSL", "PREMIERFIN", "PRIMEFIN", "BARKAPOWER", "DOREENTOWER", "ALLTEX", "ANLIMAYARN", "DULAMIA", "METROSPIN", "SAFKO_SPIN", "SONARGAON", "UNIONBANK", "GLOBALINS"}
SME_SYMBOLS = {"APEXWEAV", "HIMADRI", "BENGALBISC", "WONDERLAND", "MASTERFEED", "ORYZAAGRO", "MOSTAFAMET", "CRAFTSMAN", "BRAINSTATION", "MKFOOTWEAR", "NIALCO", "KATTALI", "KRISHIBID", "AMPL", "MAMUNAGRO"}

def workbook_company_status(symbol):
    symbol = str(symbol).strip().upper()
    if symbol in SHUTDOWN_SYMBOLS: return "Operation Shutdown"
    if symbol in VULNERABLE_SYMBOLS: return "Vulnerable"
    if symbol in SME_SYMBOLS: return "SME Platform"
    return "Active"


def build_dashboard(quotes, symbols, threshold):
    if quotes.empty: return pd.DataFrame(),"DSE quote feed থেকে কোনো data পাওয়া যায়নি।"
    code_col=find_col(quotes,["Trading Code","Trading_Code","Symbol","Code"])
    price_col=find_col(quotes,["LTP","Last Traded Price","Close","Current Price"])
    if code_col is None or price_col is None:
        return pd.DataFrame(),f"Quote feed-এ Trading Code/LTP পাওয়া যায়নি। Columns: {', '.join(map(str,quotes.columns))}"
    q=quotes.copy()
    q["_symbol"]=q[code_col].astype(str).str.strip().str.upper()
    q["_price"]=q[price_col].map(as_number)
    meta={"Category":find_col(q,["Category","Market Category"]),"Sector":find_col(q,["Sector","Sector Name"]),"Company Status":find_col(q,["Company Status","Status"])}
    qmap={r["_symbol"]:r for _,r in q.iterrows()}
    rows,errors=[],[]
    periods=[("Daily","Daily"),("Weekly","Weekly"),("Monthly","Monthly")]
    progress=st.progress(0,text="Selected shares বিশ্লেষণ হচ্ছে...")
    for i,symbol in enumerate(symbols):
        quote=qmap.get(symbol)
        price=np.nan if quote is None else quote["_price"]
        row={"Stock Ticker":symbol,"Current Price":price,
             "Category":"N/A" if quote is None or meta["Category"] is None else quote[meta["Category"]],
             "Sector":"N/A" if quote is None or meta["Sector"] is None else quote[meta["Sector"]],
             "Company Status":workbook_company_status(symbol)}
        found={}
        try:
            history=load_symbol_history(symbol)
            if history is None or history.empty: errors.append(f"{symbol}: Supabase history পাওয়া যায়নি")
            else:
                for tf,prefix in periods:
                    candles=make_period_history(history,tf)
                    zones=identify_supply_demand_zones(candles) if len(candles)>=3 else pd.DataFrame()
                    demand=pick_nearest_zone(zones,"Demand",price)
                    supply=pick_nearest_zone(zones,"Supply",price)
                    found[tf]=(demand,supply)
                    status,dd,dp,sd,sp=zone_metrics(price,demand,supply,threshold)
                    row.update({
                        f"{prefix} Demand Low":np.nan if demand is None else min(float(demand["Proximal"]),float(demand["Distal"])),
                        f"{prefix} Demand High":np.nan if demand is None else max(float(demand["Proximal"]),float(demand["Distal"])),
                        f"{prefix} Supply Low":np.nan if supply is None else min(float(supply["Proximal"]),float(supply["Distal"])),
                        f"{prefix} Supply High":np.nan if supply is None else max(float(supply["Proximal"]),float(supply["Distal"])),
                        f"{prefix} Live Status / Signal":status,
                        f"{prefix} Distance % from Demand":dd,
                        **({f"{prefix} Demand Proximity":dp, f"{prefix} Supply Proximity":sp} if tf != "Monthly" else {}),
                        f"{prefix} Distance % from Supply":sd})
        except Exception as exc:
            errors.append(f"{symbol}: {str(exc)[:160]}")
        for tf,prefix in periods:
            for col in ["Demand Low","Demand High","Supply Low","Supply High"]:
                row.setdefault(f"{prefix} {col}",np.nan)
            row.setdefault(f"{prefix} Live Status / Signal", "N/A")
            row.setdefault(f"{prefix} Distance % from Demand", "N/A")
            row.setdefault(f"{prefix} Distance % from Supply", "N/A")
            if tf != "Monthly":
                row.setdefault(f"{prefix} Demand Proximity", "N/A")
                row.setdefault(f"{prefix} Supply Proximity", "N/A")
        row["Loss/Profit Analysis"]=risk_reward(price,*found.get("Daily",(None,None)))
        rows.append(row)
        progress.progress((i+1)/max(len(symbols),1),text=f"{i+1}/{len(symbols)}: {symbol}")
    progress.empty()
    result=pd.DataFrame(rows)
    ordered=["Stock Ticker","Current Price","Category","Sector","Company Status",
             "Daily Demand Low","Daily Demand High","Daily Supply Low","Daily Supply High",
             "Daily Live Status / Signal","Daily Distance % from Demand","Daily Demand Proximity",
             "Daily Distance % from Supply","Daily Supply Proximity","Loss/Profit Analysis",
             "Weekly Demand Low","Weekly Demand High","Weekly Supply Low","Weekly Supply High",
             "Weekly Live Status / Signal","Weekly Distance % from Demand","Weekly Demand Proximity",
             "Weekly Distance % from Supply","Weekly Supply Proximity",
             "Monthly Demand Low","Monthly Demand High","Monthly Supply Low","Monthly Supply High",
             "Monthly Live Status / Signal","Monthly Distance % from Demand","Monthly Distance % from Supply"]
    result=result.reindex(columns=[col for col in ordered if col in result.columns])
    numeric=["Current Price"]+[f"{tf} {side} {bound}" for tf,_ in periods for side in ["Demand","Supply"] for bound in ["Low","High"]]
    for col in numeric:
        if col in result: result[col]=pd.to_numeric(result[col],errors="coerce").round(2)
    return result,"\n".join(errors[:30])

try: symbols=load_dse_symbols()
except Exception as exc:
    symbols=[]; st.error(f"DSE share list load failed: {str(exc)[:250]}")
try: quotes=load_dse_quotes()
except Exception as exc:
    quotes=pd.DataFrame(); st.error(f"DSE live quote load failed: {str(exc)[:250]}")
if not symbols and not quotes.empty:
    cc=find_col(quotes,["Trading Code","Trading_Code","Symbol","Code"])
    if cc: symbols=sorted(quotes[cc].dropna().astype(str).str.strip().str.upper().unique().tolist())

st.subheader("Share Selection")
st.caption(f"DSE tradeable share list: {len(symbols):,} symbols.")
all_selected=st.checkbox("Select All Shares",value=False,help="সব share একসঙ্গে load করলে সময় বেশি লাগবে।")
selected=st.multiselect("Search and select shares",options=symbols,default=symbols[:1] if symbols else [],placeholder="Ticker লিখে খুঁজুন...")
threshold=5.0  # Workbook thresholds are fixed: 2% entry/alert, 5% watch/safe boundary.
c1,c2=st.columns([1,3])
with c1: refresh=st.button("🔄 Refresh Dashboard",type="primary",use_container_width=True)
with c2: st.caption("Excel proximity thresholds: 2% / 5% | DSE quote cache: 60 seconds | Supabase OHLCV cache: 15 minutes")
if all_selected: selected=symbols
if refresh:
    load_dse_quotes.clear(); load_symbol_history.clear(); st.rerun()

if selected:
    st.subheader("Live Market Dashboard — Daily / Weekly / Monthly")
    st.caption("Weekly/Monthly zone-এ অসম্পূর্ণ চলতি candle বাদ। Excel-এর proximity thresholds ও Risk/Reward rule অনুসরণ করা হয়েছে; ভুল Weekly formula reference সংশোধিত। Loss/Profit হলো illustrative long Risk/Reward: Entry=Current Price, Stop=Daily Demand Low, Target=Daily Supply Low; এটি trade signal নয়।")
    if len(selected)>30: st.warning(f"{len(selected)}টি share নির্বাচিত; ছোট batch দ্রুত লোড হবে।")
    with st.spinner("Live quote ও তিন timeframe-এর zone হিসাব হচ্ছে..."):
        dashboard,warnings=build_dashboard(quotes,selected,threshold)
    if not dashboard.empty:
        st.dataframe(dashboard,use_container_width=True,hide_index=True)
        st.download_button("⬇️ Download Dashboard CSV",dashboard.to_csv(index=False).encode("utf-8-sig"),"dse_live_market_dashboard.csv","text/csv")
        st.caption("যেসব share-এর Supabase OHLCV নেই, তাদের zone N/A থাকবে। Synthetic বা missing candle তৈরি করা হয় না।")
    if warnings:
        with st.expander("Data / Zone warnings"): st.code(warnings)
else: st.info("Dashboard দেখতে অন্তত একটি Share নির্বাচন করুন।")

st.divider()
with st.expander("Original Google Sheets Script Logic Reference"):
    ref=[{"Function":"GET_DSE_PRICE(ticker)","কাজ":"DSE source থেকে LTP আনে।"},{"Function":"GET_DSE_CATEGORY(ticker)","কাজ":"Market Category আনে; original script-এ duplicate name ছিল।"},{"Function":"GET_DSE_SECTOR(ticker)","কাজ":"Sector map/API থেকে sector আনে।"},{"Function":"GET_DSE_LIVE(stockSymbol, dataType)","কাজ":"Price, Change, Volume, High, Low আনে।"},{"Function":"GET_TECHNICAL_INDICATOR(symbol, type)","কাজ":"EMA20, RSI14, Trend, EMA50/EMA200 crossover হিসাব করে।"},{"Function":"GET_ALL_INDICATORS(symbol)","কাজ":"চারটি indicator একসঙ্গে ফেরত দেয়।"}]
    st.dataframe(pd.DataFrame(ref),use_container_width=True,hide_index=True)
