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

TIMEFRAMES = ["Daily", "Weekly", "Monthly"]
def zone_columns_for(tf, side):
    return [f"{tf} {side} Low", f"{tf} {side} High"]

EDITOR_COLUMNS = ["Stock Ticker", "Current Price", "Category", "Sector"]
OUTPUT_COLUMNS = [
    "Live Status / Signal Daily", "Distance % from Demand", "Demand Proximity",
    "Distance % from Supply", "Supply Proximity", "Loss/Profit Analysis",
    "Live Status / Signal Weekly", "Distance % from Demand Weekly", "Demand Proximity Weekly",
    "Distance % from Supply Weekly", "Supply Proximity Weekly",
    "Live Status / Signal Monthly", "Distance % from Demand Monthly", "Distance % from Supply Monthly",
]
ALL_COLUMNS = [
    "Stock Ticker", "Current Price", "Category", "Sector",
    "Daily Demand Zones", "Daily Supply Zones",
    "Live Status / Signal Daily", "Distance % from Demand", "Demand Proximity",
    "Distance % from Supply", "Supply Proximity", "Loss/Profit Analysis",
    "Weekly Demand Zones", "Weekly Supply Zones",
    "Live Status / Signal Weekly", "Distance % from Demand Weekly", "Demand Proximity Weekly",
    "Distance % from Supply Weekly", "Supply Proximity Weekly",
    "Monthly Demand Zones", "Monthly Supply Zones",
    "Live Status / Signal Monthly", "Distance % from Demand Monthly", "Distance % from Supply Monthly",
]

def zone_list_state(symbol, timeframe, side):
    key = f"manual_zones::{symbol}::{timeframe}::{side}"
    if key not in st.session_state:
        st.session_state[key] = [{"low": None, "high": None}]
    return key, st.session_state[key]

def valid_zones(zones):
    result = []
    for item in zones:
        low, high = zone_number(item.get("low")), zone_number(item.get("high"))
        if low is not None and high is not None and low > 0 and high > 0:
            lo, hi = sorted((low, high))
            result.append({"low": lo, "high": hi})
    return result

def zone_label(zones):
    return " | ".join(f"{z['low']:g}-{z['high']:g}" for z in zones)

def nearest_demand_distance(price, zones):
    if not zones:
        return ""
    inside = [z for z in zones if z["low"] <= price <= z["high"]]
    if inside:
        return "🟢 Inside Zone"
    def gap(z):
        edge = z["high"] if price > z["high"] else z["low"]
        return abs(price - edge) / edge * 100
    z = min(zones, key=gap)
    return distance_from_demand(price, z["low"], z["high"])

def nearest_supply_distance(price, zones):
    if not zones:
        return ""
    inside = [z for z in zones if z["low"] <= price <= z["high"]]
    if inside:
        return "🔴 Inside Supply"
    def gap(z):
        edge = z["high"] if price > z["high"] else z["low"]
        return abs(price - edge) / edge * 100
    z = min(zones, key=gap)
    return distance_from_supply(price, z["low"], z["high"])

def multi_zone_status(price, demand_zones, supply_zones):
    if any(z["low"] <= price <= z["high"] for z in demand_zones):
        return "🟢 Inside Demand Zone"
    if any(z["low"] <= price <= z["high"] for z in supply_zones):
        return "🔴 Inside Supply Zone"
    if supply_zones and price > max(z["high"] for z in supply_zones):
        return "🚀 Supply Breakout!"
    if demand_zones and price < min(z["low"] for z in demand_zones):
        return "⚠️ Demand Breakdown!"
    if demand_zones or supply_zones:
        return "⏳ Waiting"
    return ""

def multi_zone_loss_profit(price, demand_zones, supply_zones):
    if not demand_zones or not supply_zones or pd.isna(price) or price <= 0:
        return ""
    valid_demand = [z for z in demand_zones if z["low"] < price]
    valid_supply = [z for z in supply_zones if z["low"] > price]
    if not valid_demand or not valid_supply:
        return "N/A"
    demand = max(valid_demand, key=lambda z: z["high"])
    supply = min(valid_supply, key=lambda z: z["low"])
    return loss_profit(price, demand["low"], supply["low"])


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
if "select_all_shares" not in st.session_state:
    st.session_state["select_all_shares"] = False
if "share_selection" not in st.session_state:
    st.session_state["share_selection"] = symbols[:1] if symbols else []

all_selected = st.checkbox(
    "Select All Shares",
    help="সব share একসঙ্গে load করলে সময় বেশি লাগবে।",
    key="select_all_shares",
)
selected = st.multiselect(
    "Search and select shares",
    options=symbols,
    placeholder="Ticker লিখে খুঁজুন...",
    key="share_selection",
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

# Keep every share ever selected in this Streamlit session in Formula Results.
# Removing a ticker from the editor selection must not remove its result row.
if "formula_result_symbols" not in st.session_state:
    st.session_state["formula_result_symbols"] = []
for _symbol in selected:
    if _symbol not in st.session_state["formula_result_symbols"]:
        st.session_state["formula_result_symbols"].append(_symbol)

formula_symbols = list(st.session_state["formula_result_symbols"])


code_col = find_col(quotes, ["Trading Code", "Trading_Code", "Symbol", "Code"]) if not quotes.empty else None
price_col = find_col(quotes, ["LTP", "Last Traded Price", "Close", "Current Price"]) if not quotes.empty else None
category_col = find_col(quotes, ["Category", "Market Category"]) if not quotes.empty else None
sector_col = find_col(quotes, ["Sector", "Sector Name"]) if not quotes.empty else None
quote_map = {}
if code_col and price_col:
    q = quotes.copy()
    q["_symbol"] = q[code_col].astype(str).str.strip().str.upper()
    quote_map = {row["_symbol"]: row for _, row in q.iterrows()}

if selected:
    st.subheader("Live Data & Manual Zone Entry")
    st.caption("নির্বাচিত Share-গুলোর মধ্যে একটি Share বেছে নিয়ে শুধু সেটির Live Data ও Manual Zone সম্পাদনা করুন। অন্য Share-গুলো এখানে একসঙ্গে দেখানো হবে না; Unselect করলেও Formula Results থেকে বাদ যাবে না।")
    editor_symbol = st.selectbox(
        "যে Share-এর Zone Edit / Add করবেন",
        options=selected,
        index=0,
        key="manual_zone_editor_symbol",
    )
    symbol = editor_symbol
    with st.container(border=True):
        st.markdown(f"**{symbol} — Zone Entry**")
        for timeframe in TIMEFRAMES:
            st.markdown(f"**{timeframe} Zones**")
            demand_col, supply_col = st.columns(2)
            for side, target_col in [("Demand", demand_col), ("Supply", supply_col)]:
                with target_col:
                    st.markdown(f"**{side} Zone**")
                    state_key, zones = zone_list_state(symbol, timeframe, side)
                    add_col, count_col = st.columns([1, 3])
                    with add_col:
                        if st.button("＋ Add", key=f"add::{symbol}::{timeframe}::{side}", use_container_width=True):
                            st.session_state[state_key].append({"low": None, "high": None})
                            st.rerun()
                    with count_col:
                        st.caption(f"{len(zones)} zone slot(s)")
                    for idx, zone in enumerate(zones):
                        st.caption(f"{side} #{idx + 1}")
                        low_col, high_col, remove_col = st.columns([2, 2, 1])
                        with low_col:
                            zone["low"] = st.number_input(
                                "Low", min_value=0.0, value=float(zone["low"] or 0.0),
                                step=0.05, format="%.2f",
                                key=f"zone::{symbol}::{timeframe}::{side}::{idx}::low",
                            )
                        with high_col:
                            zone["high"] = st.number_input(
                                "High", min_value=0.0, value=float(zone["high"] or 0.0),
                                step=0.05, format="%.2f",
                                key=f"zone::{symbol}::{timeframe}::{side}::{idx}::high",
                            )
                        with remove_col:
                            st.write("")
                            if st.button("−", key=f"remove::{symbol}::{timeframe}::{side}::{idx}", help="এই Zone মুছুন"):
                                st.session_state[state_key].pop(idx)
                                if not st.session_state[state_key]:
                                    st.session_state[state_key].append({"low": None, "high": None})
                                st.rerun()

# Formula Results includes all shares selected earlier in this session, not just
# the currently selected editor tickers. Rebuild each row with the latest quote
# available from the current DSE quote response.
live_rows = []
all_zone_data = {}
for symbol in formula_symbols:
    quote = quote_map.get(symbol)
    price = np.nan if quote is None or price_col is None else as_number(quote[price_col])
    category = quote[category_col] if quote is not None and category_col is not None else fetch_market_category(symbol)
    sector = quote[sector_col] if quote is not None and sector_col is not None else fetch_market_sector(symbol)
    live_rows.append({"Stock Ticker": symbol, "Current Price": price, "Category": category, "Sector": sector})
    for timeframe in TIMEFRAMES:
        _, demand_state = zone_list_state(symbol, timeframe, "Demand")
        _, supply_state = zone_list_state(symbol, timeframe, "Supply")
        all_zone_data[(symbol, timeframe)] = {
            "demand": valid_zones(demand_state),
            "supply": valid_zones(supply_state),
        }

live_frame = pd.DataFrame(live_rows, columns=EDITOR_COLUMNS)
if not live_frame.empty:
    output_rows = []
    for _, live_row in live_frame.iterrows():
        symbol = live_row["Stock Ticker"]
        price = as_number(live_row["Current Price"])
        out = dict(live_row)
        for timeframe in TIMEFRAMES:
            zones = all_zone_data[(symbol, timeframe)]
            demand_zones, supply_zones = zones["demand"], zones["supply"]
            out[f"{timeframe} Demand Zones"] = zone_label(demand_zones)
            out[f"{timeframe} Supply Zones"] = zone_label(supply_zones)
            if pd.isna(price) or price <= 0:
                if timeframe == "Daily":
                    out.update({
                        "Live Status / Signal Daily": "No Data",
                        "Distance % from Demand": "No Data",
                        "Demand Proximity": "No Data",
                        "Distance % from Supply": "No Data",
                        "Supply Proximity": "No Data",
                        "Loss/Profit Analysis": "No Data",
                    })
                continue
            demand_distance = nearest_demand_distance(price, demand_zones)
            supply_distance = nearest_supply_distance(price, supply_zones)
            out[f"Live Status / Signal {timeframe}"] = multi_zone_status(price, demand_zones, supply_zones)
            if timeframe == "Daily":
                out["Distance % from Demand"] = demand_distance
                out["Demand Proximity"] = demand_proximity(demand_distance)
                out["Distance % from Supply"] = supply_distance
                out["Supply Proximity"] = supply_proximity(supply_distance)
                out["Loss/Profit Analysis"] = multi_zone_loss_profit(price, demand_zones, supply_zones)
            elif timeframe == "Weekly":
                out["Distance % from Demand Weekly"] = demand_distance
                out["Demand Proximity Weekly"] = demand_proximity(demand_distance)
                out["Distance % from Supply Weekly"] = supply_distance
                out["Supply Proximity Weekly"] = supply_proximity(supply_distance)
            elif timeframe == "Monthly":
                out["Distance % from Demand Monthly"] = demand_distance
                out["Distance % from Supply Monthly"] = supply_distance
        output_rows.append(out)
    dashboard = pd.DataFrame(output_rows, columns=ALL_COLUMNS)
else:
    dashboard = pd.DataFrame(columns=ALL_COLUMNS)

def _delete_formula_result_row():
    # ButtonColumn asks for confirmation before the row is actually removed.
    click = st.session_state.get("formula_result_delete_click")
    row_symbols = st.session_state.get("formula_result_row_symbols", [])
    if click is None:
        return
    try:
        row_index = int(click["row"])
    except (KeyError, TypeError, ValueError):
        return
    if 0 <= row_index < len(row_symbols):
        st.session_state["pending_formula_delete"] = row_symbols[row_index]


st.subheader("Formula Results — Daily / Weekly / Monthly")

# Confirm a row deletion before changing Formula Results.
pending_delete = st.session_state.get("pending_formula_delete")
if pending_delete:
    st.warning(
        f"আপনি কি {pending_delete} শুধু Formula Results থেকে মুছতে চান? "
        "এর Live/Raw Data ও Manual Zones মুছবে না।"
    )
    confirm_col, cancel_col = st.columns(2)
    with confirm_col:
        if st.button("হ্যাঁ, Formula Results থেকে মুছুন", type="primary", key="confirm_formula_delete"):
            st.session_state["formula_result_symbols"] = [
                item for item in st.session_state.get("formula_result_symbols", [])
                if item != pending_delete
            ]
            st.session_state["share_selection"] = [
                item for item in st.session_state.get("share_selection", [])
                if item != pending_delete
            ]
            st.session_state["select_all_shares"] = False
            st.session_state["last_deleted_formula_symbol"] = pending_delete
            st.session_state.pop("pending_formula_delete", None)
            st.rerun()
    with cancel_col:
        if st.button("বাতিল", key="cancel_formula_delete"):
            st.session_state.pop("pending_formula_delete", None)
            st.rerun()

# Offer one-step undo after a confirmed deletion.
last_deleted = st.session_state.get("last_deleted_formula_symbol")
if last_deleted and last_deleted not in st.session_state.get("formula_result_symbols", []):
    undo_col, note_col = st.columns([1, 3])
    with undo_col:
        if st.button(f"↶ Undo — {last_deleted}", key="undo_formula_delete"):
            st.session_state["formula_result_symbols"].append(last_deleted)
            st.session_state.pop("last_deleted_formula_symbol", None)
            st.rerun()
    with note_col:
        st.caption("Undo করলে Share-টি Formula Results-এ ফিরবে; আগের Manual Zones অক্ষত থাকবে।")

if dashboard.empty:
    st.info("Formula Results তৈরি করতে অন্তত একটি Share নির্বাচন করুন। Search and select shares থেকে Share যোগ করুন।")
else:
    # Keep a stable row-to-symbol map for the callback during the next rerun.
    st.session_state["formula_result_row_symbols"] = dashboard["Stock Ticker"].astype(str).tolist()
    dashboard["Action"] = ":material/delete: Delete"
    st.dataframe(
        dashboard,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Action": st.column_config.ButtonColumn(
                "Action",
                help="চাপলে confirmation আসবে; নিশ্চিত না করা পর্যন্ত Share মুছবে না।",
                type="secondary",
                on_click=_delete_formula_result_row,
                key="formula_result_delete_click",
            )
        },
    )
    st.download_button(
        "⬇️ Download Market Dashboard CSV",
        dashboard.drop(columns=["Action"]).to_csv(index=False).encode("utf-8-sig"),
        "dse_market_dashboard.csv",
        "text/csv",
    )

st.caption("একাধিক Zone থাকলে নিকটতম Zone-এর ভিত্তিতে Distance/Proximity দেখাবে। যেকোনো Zone-এর ভিতরে Price থাকলে Inside Zone দেখাবে। Risk/Reward-এর জন্য Current Price-এর নিচের নিকটতম Demand ও উপরের নিকটতম Supply ব্যবহৃত হবে。")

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
