import streamlit as st
import pandas as pd
import numpy as np
import re
import requests

st.set_page_config(page_title="DSE Live Market Dashboard", page_icon="📊", layout="wide")
st.title("📊 DSE Live Market Dashboard")
st.caption("Excel-এর Market sheet অনুযায়ী Live Market Data + Manual Zone Input + Formula-based Monitoring.")

@st.cache_data(ttl=60, show_spinner=False)
def load_dse_quotes():
    from bdshare import get_current_trade_data
    data = get_current_trade_data()
    return data if isinstance(data, pd.DataFrame) else pd.DataFrame(data) if data is not None else pd.DataFrame()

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

def norm_col(value):
    return "".join(ch for ch in str(value).lower() if ch.isalnum())

def find_col(frame, aliases):
    lookup = {norm_col(c): c for c in frame.columns}
    return next((lookup[norm_col(a)] for a in aliases if norm_col(a) in lookup), None)

def as_number(value):
    try:
        raw = str(value).replace(",", "").strip()
        match = re.search(r"[-+]?\d*\.?\d+", raw)
        if not match:
            return np.nan
        number = float(match.group())
        return number if np.isfinite(number) else np.nan
    except (TypeError, ValueError):
        return np.nan

def zone_number(value):
    number = as_number(value)
    return None if pd.isna(number) else float(number)

def distance_from_demand(price, low, high):
    if low is None or high is None or low <= 0 or high <= 0:
        return ""
    low, high = sorted((low, high))
    if price > high:
        return f"{(price - high) / high * 100:.2f}% UP"
    if price < low:
        return f"-{(low - price) / low * 100:.2f}% Down"
    return "🟢 Inside Zone"

def demand_proximity(distance):
    if not distance:
        return ""
    if distance == "🟢 Inside Zone":
        return "🟢 Inside Zone"
    if "Down" in distance:
        return "⚠️ Breakdown"
    pct = as_number(distance)
    if pd.isna(pct):
        return ""
    if pct <= 2:
        return "🔥 Entry Zone (0-2%)"
    if pct <= 5:
        return "⏳ Watchlist (2-5%)"
    return "❌ Too Far (>5%)"

def distance_from_supply(price, low, high):
    if low is None or high is None or low <= 0 or high <= 0:
        return ""
    low, high = sorted((low, high))
    if price > high:
        return f"{(price - high) / high * 100:.2f}% ওপরে"
    if price < low:
        return f"-{(low - price) / low * 100:.2f}% নিচে"
    return "🔴 Inside Supply"

def supply_proximity(distance):
    if not distance:
        return ""
    if distance == "🔴 Inside Supply":
        return "🔴 Inside Supply"
    if "ওপরে" in distance:
        return "🚀 Breakout"
    pct = abs(as_number(distance))
    if pd.isna(pct):
        return ""
    if pct <= 2:
        return "🚨 Alert Zone (0-2% নিচে)"
    if pct <= 5:
        return "⚠️ Near Supply (2-5% নিচে)"
    return "✅ Safe Zone (>5% নিচে)"

def live_status(price, demand_low, demand_high, supply_low, supply_high):
    values = (demand_low, demand_high, supply_low, supply_high)
    if any(value is None for value in values):
        return ""
    dl, dh = sorted((demand_low, demand_high))
    sl, sh = sorted((supply_low, supply_high))
    if dl <= price <= dh:
        return "🟢 Inside Demand Zone"
    if sl <= price <= sh:
        return "🔴 Inside Supply Zone"
    if price > sh:
        return "🚀 Supply Breakout!"
    if price < dl:
        return "⚠️ Demand Breakdown!"
    return "⏳ Waiting"

def loss_profit(price, demand_low, supply_low):
    if demand_low is None or supply_low is None or pd.isna(price) or price <= 0:
        return ""
    if demand_low <= 0 or price <= demand_low or price >= supply_low:
        return "N/A"
    loss_pct = (price - demand_low) / price * 100
    gain_pct = (supply_low - price) / price * 100
    rr = (supply_low - price) / (price - demand_low)
    verdict = "Avoid" if gain_pct < 2 or rr < 2 else "Perfect"
    return f"{verdict} [1 : {rr:.1f} | L: {loss_pct:.1f}% | G: {gain_pct:.1f}%]"


@st.cache_data(ttl=21600, show_spinner=False)
def fetch_market_category(symbol):
    """Resolve category from the original Apps Script sources: AmarStock, then DSE company page."""
    symbol = str(symbol).strip().upper()
    if not symbol:
        return "N/A"
    try:
        response = requests.get(
            "https://cloud.amarstock.com/api/share/" + symbol,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=12,
        )
        if response.status_code == 200:
            value = response.json().get("MarketClass")
            if value is not None and str(value).strip():
                return str(value).strip()
    except Exception:
        pass
    try:
        response = requests.get(
            "https://dsebd.org/displayCompany.php",
            params={"name": symbol},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=12,
        )
        if response.status_code == 200:
            match = re.search(
                r"Market Category\s*</td>\s*<td[^>]*>\s*<b>([^<]+)</b>",
                response.text,
                flags=re.IGNORECASE,
            )
            if match:
                return match.group(1).strip()
            alt = re.search(r"Market Category[\s\S]*?<td>([\s\S]*?)</td>", response.text, flags=re.IGNORECASE)
            if alt:
                return re.sub(r"<[^>]*>", "", alt.group(1)).strip() or "N/A"
    except Exception:
        pass
    return "N/A"


SECTOR_MAP = {
    "Bank": "ABBANK ALARABANK BANKASIA BRACBANK CITYBANK DHAKABANK DUTCHBANGL EBL EXIMBANK FIRSTSBANK GIB ICBIBANK IFIC ISLAMIBANK JAMUNABANK MERCANBANK MIDLANDBNK MTB NBL NCCBANK NRBBANK NRBCBANK ONEBANKPLC PREMIERBAN PRIMEBANK PUBALIBANK RUPALIBANK SBACBANK SHAHJABANK SIBL SOUTHEASTB STANDBANKL TRUSTBANK UCB UNIONBANK UTTARABANK",
    "Financial Institutions": "BAYLEASING BDFINANCE BIFC DBH FAREASTFIN FASFIN FIRSTFIN GSPFINANCE ICB IDLC ILFSL IPDC ISLAMICFIN LANKABAFIN MIDASFIN NHFIL PHOENIXFIN PLFSL PREMIERLEA PRIMEFIN UNIONCAP UNITEDFIN UTTARAFIN",
    "Food & Allied": "AMCL(PRAN) APEXFOODS BANGAS BATBC BDTHAIFOOD BEACHHATCH EMERALDOIL FINEFOODS FUWANGFOOD GEMINISEA GHAIL LOVELLO MEGCONMILK MEGHNAPET NTC OLYMPIC RAHIMAFOOD RDFOOD SHYAMPSUG UNILEVERCL ZEALBANGLA",
    "Fuel & Power": "AOL BARKAPOWER BDWELDING BPPL CVOPRL DESCO DOREENPWR EASTRNLUB EPGL GBBPOWER INTRACO JAMUNAOIL KPCL LINDEBD LRBDL MJLBD MPETROLEUM PADMAOIL POWERGRID SPCL SUMITPOWER TITASGAS UPGDCL",
    "IT Sector": "AAMRANET AAMRATECH ADNTEL AGNISYSL BDCOM DAFODILCOM EGEN GENEXIL INTECH ISNLTD ITC",
    "Insurance": "AGRANINS ASIAINS ASIAPACINS BGIC BNICL CENTRALINS CITYGENINS CLICL CONTININS CRYSTALINS DELTALIFE DGIC DHAKAINS EASTERNINS EASTLAND EIL FAREASTLIF FEDERALINS GLOBALINS GREENDELT ICICL ISLAMIINS JANATAINS KARNAPHULI MEGHNAINS MEGHNALIFE MERCINS NATLIFEINS NITOLINS NORTHRNINS PADMALIFE PARAMOUNT PEOPLESINS PHENIXINS PIONEERINS POPULARLIF PRAGATIINS PRAGATILIF PRIMEINSUR PRIMELIFE PROGRESLIF PROVATIINS PURABIGEN RELIANCINS REPUBLIC RUPALIINS RUPALILIFE SANDHANINS SICL SIPLC SONALILIFE SONARBAINS STANDARINS SUNLIFEINS TAKAFULINS TILIL UNIONINS UNITEDINS",
    "Jute": "JUTESPINN NORTHERN SONALIANSH",
    "Miscellaneous": "AMANFEED ARAMIT BERGERPBL BEXIMCO BSC GQBALLPEN HAMI INDEXAGRO KBPPWBIL MIRACLEIND NFML SAVAREFR SINOBANGLA SKTRIMS USMANIAGL",
    "Mutual Funds": "1JANATAMF 1STPRIMFMF ABB1STMF AIBL1STIMF CAPITECGBF CAPMBDBLMF CAPMIBBLMF DBH1STMF EBL1STMF EBLNRBMF EXIM1STMF FBFIF GLDNJMF GRAMEENS2 GREENDELMF ICB3RDNRB ICBAGRANI1 ICBAMCL2ND ICBEPMF1S1 ICBSONALI1 IFIC1STMF IFILISLMF1 LRGLOBMF1 MBL1STMF NCCBLMF1 PF1STMF PHPMF1 POPULAR1MF PRIME1ICBA RELIANCE1 SEMLFBSLGF SEMLIBBLSF SEMLLECMF TRUSTB1MF VAMLBDMF1 VAMLRBBF",
    "Paper & Printing": "BPML HAKKANIPUL KPPL MAGURAPLEX MONOSPOOL SONALIPAPR",
    "Pharmaceuticals & Chemicals": "ACI ACIFORMULA ACMELAB ACMEPL ACTIVEFINE ADVENT AFCAGRO AMBEEPHA ASIATICLAB BEACONPHAR BXPHARMA CENTRALPHL FARCHEM GHCL IBNSINA IBP JHRML JMISMDL KEYACOSMET KOHINOOR LIBRAINFU MARICO NAVANAPHAR ORIONINFU ORIONPHARM PHARMAID RECKITTBEN RENATA SALVO SILCOPHL SILVAPHL SQURPHARMA TECHNODRUG WATACHEM",
    "Services & Real Estate": "EHL SAIFPOWER SAMORITA SAPORTL",
    "Tannery Industries": "APEXFOOT APEXTANRY BATASHOE FORTUNE LEGACYFOOT SAMATALETH",
    "Telecommunication": "BSCPLC GP ROBI",
    "Textile": "ACFL AIL AL-HAJTEX ALIF ALLTEX ANLIMAYARN APEXSPINN ARGONDENIM CNATEX DACCADYE DELTASPINN DSHGARME DSSL DULAMIACOT ENVOYTEX ESQUIRENIT ETL FAMILYTEX FEKDIL GENNEXT HFL HRTEX HWAWELLTEX KTL MAKSONSPIN MALEKSPIN MATINSPINN METROSPIN MHSML MITHUNKNIT MLDYEING MONNOFABR NEWLINE NURANI PDL PRIMETEX PTL QUEENSOUTH RAHIMTEXT REGENTTEX RINGSHINE SAFKOSPINN SAIHAMCOT SAIHAMTEX SHARPIND SHASHADNIM SHEPHERD SIMTEX SONARGAON SQUARETEXT STYLECRAFT TALLUSPIN TAMIJTEX TOSRIFA TUNGHAI VFSTDL ZAHEENSPIN ZAHINTEX",
    "Travel & Leisure": "BDSERVICE BESTHLDNG PENINSULA SEAPEARL UNIQUEHRL",
    "Engineering": "AFTABAUTO ANWARGALV APOLOISPAT ATLASBANG AZIZPIPES BBS BBSCABLES BDAUTOCA BDLAMPS BDTHAI BENGALWTL BSRMLTD BSRMSTEEL COPPERTECH DESHBANDHU DOMINAGE ECABLES GOLDENSON GPHISPAT IFADAUTOS KAY&QUE KDSALTD MIRAKHTER MONNOAGML NAHEEACP NAVANACNG NPOLYMER NTLTUBES OAL OIMEX QUASEMIND RANFOUNDRY RENWICKJA RSRMSTEEL RUNNERAUTO SALAMCRST SHURWID SINGERBD SSSTEEL WALTONHIL WMSHIPYARD YPL",
    "Cement": "ARAMITCEM CONFIDCEM CROWNCEMNT HEIDELBCEM LHB MEGHNACEM PREMIERCEM",
    "Ceramics Sector": "MONNOCERA SPCERA FUWANGCER RAAKCERAM RAKCERAMIC",
}
SECTOR_LOOKUP = {ticker: sector for sector, tickers in SECTOR_MAP.items() for ticker in tickers.split()}

@st.cache_data(ttl=21600, show_spinner=False)
def fetch_market_sector(symbol):
    """Use the user's original Apps Script sector map, then AmarStock as fallback."""
    symbol = str(symbol).strip().upper()
    if not symbol:
        return "N/A"
    if symbol in SECTOR_LOOKUP:
        return SECTOR_LOOKUP[symbol]
    try:
        response = requests.get(
            "https://api.amarstock.com/api/share/LatestPrice",
            params={"symbol": symbol},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=12,
        )
        if response.status_code == 200:
            value = response.json().get("SectorName")
            if value and str(value).strip():
                value = str(value).strip()
                return "Bank" if value.lower() == "banking" else value
    except Exception:
        pass
    return "N/A"

ZONE_COLUMNS = [
    "Daily Demand Low", "Daily Demand High", "Daily Supply Low", "Daily Supply High",
    "Weekly Demand Low", "Weekly Demand High", "Weekly Supply Low", "Weekly Supply High",
    "Monthly Demand Low", "Monthly Demand High", "Monthly Supply Low", "Monthly Supply High",
]
EDITOR_COLUMNS = ["Stock Ticker", "Current Price", "Category", "Sector"] + ZONE_COLUMNS
OUTPUT_COLUMNS = [
    "Live Status / Signal Daily", "Distance % from Demand", "Demand Proximity",
    "Distance % from Supply", "Supply Proximity", "Loss/Profit Analysis",
    "Live Status / Signal Weekly", "Distance % from Demand Weekly", "Demand Proximity Weekly",
    "Distance % from Supply Weekly", "Supply Proximity Weekly",
    "Live Status / Signal Monthly", "Distance % from Demand Monthly", "Distance % from Supply Monthly",
]
ALL_COLUMNS = [
    "Stock Ticker", "Current Price", "Category", "Sector",
    "Daily Demand Low", "Daily Demand High", "Daily Supply Low", "Daily Supply High",
    "Live Status / Signal Daily", "Distance % from Demand", "Demand Proximity",
    "Distance % from Supply", "Supply Proximity", "Loss/Profit Analysis",
    "Weekly Demand Low", "Weekly Demand High", "Weekly Supply Low", "Weekly Supply High",
    "Live Status / Signal Weekly", "Distance % from Demand Weekly", "Demand Proximity Weekly",
    "Distance % from Supply Weekly", "Supply Proximity Weekly",
    "Monthly Demand Low", "Monthly Demand High", "Monthly Supply Low", "Monthly Supply High",
    "Live Status / Signal Monthly", "Distance % from Demand Monthly", "Distance % from Supply Monthly",
]

try:
    symbols = load_dse_symbols()
except Exception as exc:
    symbols = []
    st.error(f"DSE share list load failed: {str(exc)[:250]}")

try:
    quotes = load_dse_quotes()
except Exception as exc:
    quotes = pd.DataFrame()
    st.error(f"DSE live quote load failed: {str(exc)[:250]}")

if not symbols and not quotes.empty:
    code_col = find_col(quotes, ["Trading Code", "Trading_Code", "Symbol", "Code"])
    if code_col:
        symbols = sorted(quotes[code_col].dropna().astype(str).str.strip().str.upper().unique().tolist())

st.subheader("Share Selection")
st.caption(f"DSE tradeable share list: {len(symbols):,} symbols.")
all_selected = st.checkbox("Select All Shares", value=False, help="সব share একসঙ্গে load করলে সময় বেশি লাগবে।")
selected = st.multiselect(
    "Search and select shares",
    options=symbols,
    default=symbols[:1] if symbols else [],
    placeholder="Ticker লিখে খুঁজুন..."
)
if all_selected:
    selected = symbols

c1, c2 = st.columns([1, 3])
with c1:
    refresh = st.button("🔄 Refresh Live Data", type="primary", use_container_width=True)
with c2:
    st.caption("Live quote cache: 60 seconds | Zone values: user-entered and retained in this session")
if refresh:
    load_dse_quotes.clear()
    load_dse_symbols.clear()
    fetch_market_category.clear()
    fetch_market_sector.clear()
    st.rerun()

if selected:
    code_col = find_col(quotes, ["Trading Code", "Trading_Code", "Symbol", "Code"]) if not quotes.empty else None
    price_col = find_col(quotes, ["LTP", "Last Traded Price", "Close", "Current Price"]) if not quotes.empty else None
    category_col = find_col(quotes, ["Category", "Market Category"]) if not quotes.empty else None
    sector_col = find_col(quotes, ["Sector", "Sector Name"]) if not quotes.empty else None
    quote_map = {}
    if code_col and price_col:
        q = quotes.copy()
        q["_symbol"] = q[code_col].astype(str).str.strip().str.upper()
        quote_map = {row["_symbol"]: row for _, row in q.iterrows()}

    saved_zones = st.session_state.setdefault("manual_zone_inputs", {})
    editor_rows = []
    for symbol in selected:
        quote = quote_map.get(symbol)
        price = np.nan if quote is None or price_col is None else as_number(quote[price_col])
        category = (
            quote[category_col] if quote is not None and category_col is not None
            else fetch_market_category(symbol)
        )
        sector = (
            quote[sector_col] if quote is not None and sector_col is not None
            else fetch_market_sector(symbol)
        )
        previous = saved_zones.get(symbol, {})
        row = {"Stock Ticker": symbol, "Current Price": price, "Category": category, "Sector": sector}
        for column in ZONE_COLUMNS:
            row[column] = previous.get(column, None)
        editor_rows.append(row)

    editor_frame = pd.DataFrame(editor_rows, columns=EDITOR_COLUMNS)
    st.subheader("Live Data & Manual Zone Entry")
    st.caption("শুধু Daily / Weekly / Monthly Zone-এর ১২টি ঘর আপনি edit করবেন। Stock Ticker, Current Price, Category ও Sector live/source data; এগুলো read-only। কোনো SMC বা Supabase Zone এখানে বসানো হয় না।")
    edited = st.data_editor(
        editor_frame,
        key="dse_manual_zone_editor",
        use_container_width=True,
        hide_index=True,
        num_rows="fixed",
        disabled=["Stock Ticker", "Current Price", "Category", "Sector"],
        column_config={
            "Current Price": st.column_config.NumberColumn("Current Price", format="%.2f"),
            **{column: st.column_config.NumberColumn(column, format="%.2f") for column in ZONE_COLUMNS},
        },
    )

    for _, edited_row in edited.iterrows():
        symbol = edited_row["Stock Ticker"]
        saved_zones[symbol] = {column: zone_number(edited_row[column]) for column in ZONE_COLUMNS}

    output_rows = []
    for _, row in edited.iterrows():
        symbol = row["Stock Ticker"]
        price = as_number(row["Current Price"])
        out = {column: row[column] for column in EDITOR_COLUMNS}
        if pd.isna(price) or price <= 0:
            for column in OUTPUT_COLUMNS:
                out[column] = "No Data"
        else:
            def get_zone(name):
                return zone_number(row[name])
            daily_dl, daily_dh = get_zone("Daily Demand Low"), get_zone("Daily Demand High")
            daily_sl, daily_sh = get_zone("Daily Supply Low"), get_zone("Daily Supply High")
            weekly_dl, weekly_dh = get_zone("Weekly Demand Low"), get_zone("Weekly Demand High")
            weekly_sl, weekly_sh = get_zone("Weekly Supply Low"), get_zone("Weekly Supply High")
            monthly_dl, monthly_dh = get_zone("Monthly Demand Low"), get_zone("Monthly Demand High")
            monthly_sl, monthly_sh = get_zone("Monthly Supply Low"), get_zone("Monthly Supply High")

            daily_demand_distance = distance_from_demand(price, daily_dl, daily_dh)
            daily_supply_distance = distance_from_supply(price, daily_sl, daily_sh)
            weekly_demand_distance = distance_from_demand(price, weekly_dl, weekly_dh)
            weekly_supply_distance = distance_from_supply(price, weekly_sl, weekly_sh)
            monthly_demand_distance = distance_from_demand(price, monthly_dl, monthly_dh)
            monthly_supply_distance = distance_from_supply(price, monthly_sl, monthly_sh)

            out.update({
                "Live Status / Signal Daily": live_status(price, daily_dl, daily_dh, daily_sl, daily_sh),
                "Distance % from Demand": daily_demand_distance,
                "Demand Proximity": demand_proximity(daily_demand_distance),
                "Distance % from Supply": daily_supply_distance,
                "Supply Proximity": supply_proximity(daily_supply_distance),
                "Loss/Profit Analysis": loss_profit(price, daily_dl, daily_sl),
                "Live Status / Signal Weekly": live_status(price, weekly_dl, weekly_dh, weekly_sl, weekly_sh),
                "Distance % from Demand Weekly": weekly_demand_distance,
                "Demand Proximity Weekly": demand_proximity(weekly_demand_distance),
                "Distance % from Supply Weekly": weekly_supply_distance,
                "Supply Proximity Weekly": supply_proximity(weekly_supply_distance),
                "Live Status / Signal Monthly": live_status(price, monthly_dl, monthly_dh, monthly_sl, monthly_sh),
                "Distance % from Demand Monthly": monthly_demand_distance,
                "Distance % from Supply Monthly": monthly_supply_distance,
            })
        output_rows.append(out)

    dashboard = pd.DataFrame(output_rows, columns=ALL_COLUMNS)
    st.subheader("Formula Results — Daily / Weekly / Monthly")
    st.caption("Zone input ফাঁকা থাকলে সংশ্লিষ্ট formula output-ও ফাঁকা থাকবে; blank zone-কে zero ধরে কোনো false signal তৈরি হবে না। Daily Risk/Reward: Entry=Current Price, Stop=Daily Demand Low, Target=Daily Supply Low.")
    st.dataframe(dashboard, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Download Market Dashboard CSV",
        dashboard.to_csv(index=False).encode("utf-8-sig"),
        "dse_market_dashboard.csv",
        "text/csv",
    )
else:
    st.info("Dashboard দেখতে অন্তত একটি Share নির্বাচন করুন।")

st.divider()
with st.expander("Original Google Sheets Script Logic Reference"):
    reference = [
        {"Function": "GET_DSE_PRICE(ticker)", "কাজ": "DSE source থেকে LTP আনে।"},
        {"Function": "GET_DSE_CATEGORY(ticker)", "কাজ": "Market Category আনে; original script-এ duplicate name ছিল।"},
        {"Function": "GET_DSE_SECTOR(ticker)", "কাজ": "Sector map/API থেকে sector আনে।"},
        {"Function": "GET_DSE_LIVE(stockSymbol, dataType)", "কাজ": "Price, Change, Volume, High, Low আনে।"},
        {"Function": "GET_TECHNICAL_INDICATOR(symbol, type)", "কাজ": "EMA20, RSI14, Trend, EMA50/EMA200 crossover হিসাব করে।"},
        {"Function": "GET_ALL_INDICATORS(symbol)", "কাজ": "চারটি indicator একসঙ্গে ফেরত দেয়।"},
    ]
    st.dataframe(pd.DataFrame(reference), use_container_width=True, hide_index=True)
