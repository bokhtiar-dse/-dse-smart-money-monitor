import streamlit as st
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo
from contextlib import nullcontext


def _begin_stock_summary_load(loading_key, request_key, selected_symbol_key=None):
    if selected_symbol_key and not st.session_state.get(selected_symbol_key):
        st.session_state[f"{loading_key}_missing_selection"] = True
        return
    st.session_state[loading_key] = True
    st.session_state[request_key] = True
    if selected_symbol_key:
        st.session_state["formula_run_smc_symbol"] = st.session_state[selected_symbol_key]
    st.session_state.pop(f"{loading_key}_missing_selection", None)


def _stock_summary_button_label(loading_key, completed_key):
    if st.session_state.get(loading_key, False):
        return "⏳ Loading..."
    if st.session_state.get(completed_key, False):
        return "↻ Reload Analysis"
    return "📥 Load Analysis"


def _stock_summary_loaded_text(completed_key, loaded_at_key):
    if st.session_state.get(completed_key, False):
        return f"✅ Analysis Loaded · {st.session_state.get(loaded_at_key, 'সময় পাওয়া যায়নি')}"
    return ""


def _finish_stock_summary_load(loading_key, completed_key, loaded_at_key):
    st.session_state[loading_key] = False
    st.session_state[completed_key] = True
    st.session_state[loaded_at_key] = datetime.now(
        ZoneInfo("Asia/Dhaka")
    ).strftime("%d %b %Y, %I:%M:%S %p")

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

# ============================================================
# GOOGLE SHEETS LOGIC — NOW BUILT INTO THE MAIN APP
# ============================================================

st.divider()
import numpy as np
import re
import requests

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

st.subheader("📋 Stock Summary")
st.markdown("### All Stock Summary")

# Separate indicator tables: Zone Detector table and Advanced SMC Chart summary table.
# Both use placeholders until connected to existing Core SMC engine results.
_zone_detector_rows = [
    ("Demand Zone", "Daily Demand Zone", "Daily demand-zone membership"),
    ("Demand Zone", "Weekly Demand Zone", "Weekly demand-zone membership"),
    ("Demand Zone", "Monthly Demand Zone", "Monthly demand-zone membership"),
    ("Demand Zone", "Daily + Weekly Demand", "Shares present in both demand timeframes"),
    ("Demand Zone", "Daily + Monthly Demand", "Shares present in both demand timeframes"),
    ("Demand Zone", "Weekly + Monthly Demand", "Shares present in both demand timeframes"),
    ("Demand Zone", "All 3 Demand Timeframes", "Shares present in all demand timeframes"),
    ("Demand Break", "Daily Demand Break ↓", "Existing SMC downward demand-break events"),
    ("Demand Break", "Weekly Demand Break ↓", "Existing SMC downward demand-break events"),
    ("Demand Break", "Monthly Demand Break ↓", "Existing SMC downward demand-break events"),
    ("Supply Zone", "Daily Supply Zone", "Daily supply-zone membership"),
    ("Supply Zone", "Weekly Supply Zone", "Weekly supply-zone membership"),
    ("Supply Zone", "Monthly Supply Zone", "Monthly supply-zone membership"),
    ("Supply Breakout", "Daily Supply Break ↑", "Existing SMC upward supply-break events"),
    ("Supply Breakout", "Weekly Supply Break ↑", "Existing SMC upward supply-break events"),
    ("Supply Breakout", "Monthly Supply Break ↑", "Existing SMC upward supply-break events"),
    ("Weekly & Monthly Support", "Weekly Support Zone", "Weekly support-zone membership"),
    ("Weekly & Monthly Support", "Monthly Support Zone", "Monthly support-zone membership"),
    ("Weekly & Monthly Support", "Weekly + Monthly Support", "Shares present in both support timeframes"),
]
_zone_detector_table = pd.DataFrame([
    {"Category": category, "Indicator": indicator, "Share Count": "—", "Description": description}
    for category, indicator, description in _zone_detector_rows
])
_all_stock_smc_rows = [
    ("Demand Zone", "Daily Demand Zone", "Daily demand-zone membership"),
    ("Demand Zone", "Weekly Demand Zone", "Weekly demand-zone membership"),
    ("Demand Zone", "Monthly Demand Zone", "Monthly demand-zone membership"),
    ("Demand Zone", "Daily + Weekly Demand", "Shares present in both demand timeframes"),
    ("Demand Zone", "Daily + Monthly Demand", "Shares present in both demand timeframes"),
    ("Demand Zone", "Weekly + Monthly Demand", "Shares present in both demand timeframes"),
    ("Demand Zone", "All 3 Demand Timeframes", "Shares present in all demand timeframes"),
    ("Demand Break", "Daily Demand Break ↓", "Existing SMC downward demand-break events"),
    ("Demand Break", "Weekly Demand Break ↓", "Existing SMC downward demand-break events"),
    ("Demand Break", "Monthly Demand Break ↓", "Existing SMC downward demand-break events"),
    ("Supply Zone", "Daily Supply Zone", "Daily supply-zone membership"),
    ("Supply Zone", "Weekly Supply Zone", "Weekly supply-zone membership"),
    ("Supply Zone", "Monthly Supply Zone", "Monthly supply-zone membership"),
    ("Supply Breakout", "Daily Supply Break ↑", "Existing SMC upward supply-break events"),
    ("Supply Breakout", "Weekly Supply Break ↑", "Existing SMC upward supply-break events"),
    ("Supply Breakout", "Monthly Supply Break ↑", "Existing SMC upward supply-break events"),
    ("Weekly & Monthly Support", "Weekly Support Zone", "Weekly support-zone membership"),
    ("Weekly & Monthly Support", "Monthly Support Zone", "Monthly support-zone membership"),
    ("Weekly & Monthly Support", "Weekly + Monthly Support", "Shares present in both support timeframes"),
    ("Zone Test Status — Demand", "Fresh Demand", "Fresh demand zones"),
    ("Zone Test Status — Demand", "Tested Once Demand", "Demand zones tested once"),
    ("Zone Test Status — Demand", "Repeatedly Tested Demand", "Repeatedly tested demand zones"),
    ("Zone Test Status — Demand", "Pending Demand", "Demand zones with pending test"),
    ("Zone Test Status — Supply", "Fresh Supply", "Fresh supply zones"),
    ("Zone Test Status — Supply", "Tested Once Supply", "Supply zones tested once"),
    ("Zone Test Status — Supply", "Repeatedly Tested Supply", "Repeatedly tested supply zones"),
    ("Zone Test Status — Supply", "Pending Supply", "Supply zones with pending test"),
]
_all_stock_smc_table = pd.DataFrame([
    {"Category": category, "Statistic": statistic, "Share Count": "—", "Description": help_text}
    for category, statistic, help_text in _all_stock_smc_rows
])
# Keep each All Stock Summary result full-width and vertically stacked.
st.markdown("**Demand/Supply Zone Detector Result**")
_all_manual_status_slot = st.empty()
_zone_detector_result_slot = st.empty()
if st.button(
    _stock_summary_button_label("manual_detector_loading", "manual_detector_completed"),
    key="load_manual_zone_detector_analysis", use_container_width=True,
    on_click=_begin_stock_summary_load,
    args=("manual_detector_loading", "manual_zone_detector_analysis_loaded"),
):
    pass

st.markdown("**Market Summary**")
_market_status_slot = st.empty()
_market_summary_result_slot = st.empty()
if st.button(
    _stock_summary_button_label("market_summary_loading", "market_summary_completed"),
    key="load_market_summary_analysis", use_container_width=True,
    on_click=_begin_stock_summary_load,
    args=("market_summary_loading", "market_summary_analysis_requested"),
):
    pass

st.caption("প্রতিটি Load Analysis বাটন শুধু তার নিজের Result চালু করবে। Detector Result শুধু Manual Zone Entry ব্যবহার করে।")


st.markdown("### Market-wide SMC Opportunity Scanner")
st.caption(
    "প্রতিটি Share-এর Current Price-এর নিচে সবচেয়ে কাছের Active Demand Zone এবং "
    "উপরে সবচেয়ে কাছের Active Supply Zone খুঁজে Risk–Reward হিসাব করে Top 20 দেখাবে।"
)
_market_scan_status_slot = st.empty()
_market_scan_result_slot = st.empty()

with st.form(key="market_wide_smc_opportunity_filter_form"):
    _market_scan_include_nonqualified_input = st.checkbox(
        "Top 20-এ 7/7 Core Qualified না হলেও Closest Demand Zone অন্তর্ভুক্ত করো",
        value=st.session_state.get("market_scan_include_nonqualified", True),
        key="market_scan_include_nonqualified_input",
        help="বন্ধ করলে Closest Demand Zone-এর তথ্য থাকবে, কিন্তু 7/7 নয় এমন Zone Top 20 Ranking-এ আসবে না।",
    )
    _market_scan_apply_filters = st.form_submit_button(
        "Apply Filter",
        use_container_width=True,
    )
if _market_scan_apply_filters:
    st.session_state["market_scan_include_nonqualified"] = bool(
        _market_scan_include_nonqualified_input
    )

if st.button(
    "⏳ Scan চলছে..." if st.session_state.get("market_scan_requested", False) else "🔎 Run / Refresh All-Share SMC Scan",
    key="run_market_wide_smc_opportunity_scan",
    use_container_width=True,
    type="primary",
    disabled=st.session_state.get("market_scan_requested", False),
):
    st.session_state["market_scan_requested"] = True
    _market_scan_status_slot.info("⏳ All-Share SMC Scan-এর অনুরোধ গ্রহণ করা হয়েছে। প্রস্তুতি চলছে...")

if st.session_state.get("market_scan_requested", False):
    _market_scan_status_slot.info("⏳ All-Share SMC Scan শুরু হচ্ছে... Historical Data ও Zone পরীক্ষা প্রস্তুত করা হচ্ছে।")

st.markdown("### Individual Stock Summary")
try:
    _stock_summary_symbols = load_dse_symbols()
except Exception:
    _stock_summary_symbols = []
_selected_stock_summary_symbol = st.selectbox(
    "Select Share",
    options=_stock_summary_symbols,
    index=0 if _stock_summary_symbols else None,
    placeholder="Share নির্বাচন করুন",
    key="individual_stock_summary_symbol",
    disabled=not bool(_stock_summary_symbols),
)
# Keep each Individual Stock Summary result full-width and vertically stacked.
st.markdown("**Demand/Supply Zone Result — Individual**")
_individual_manual_status_slot = st.empty()
if st.button(
    _stock_summary_button_label("individual_manual_loading", "individual_manual_completed"),
    key="load_individual_manual_zone_result", use_container_width=True,
    on_click=_begin_stock_summary_load,
    args=("individual_manual_loading", "individual_manual_zone_result_requested"),
):
    pass

st.markdown("**Advanced SMC Chart Result — Individual**")
_zone_test_status_options = ["Fresh", "Tested Once", "Repeatedly Tested", "Pending Test"]
st.markdown("**Demand Zone**")
_demand_status_cols = st.columns(4)
_individual_demand_statuses = []
for _idx, _status in enumerate(_zone_test_status_options):
    if _demand_status_cols[_idx].checkbox(
        _status, value=True, key=f"individual_demand_zone_status_{_idx}"
    ):
        _individual_demand_statuses.append(_status)
st.markdown("**Supply Zone**")
_supply_status_cols = st.columns(4)
_individual_supply_statuses = []
for _idx, _status in enumerate(_zone_test_status_options):
    if _supply_status_cols[_idx].checkbox(
        _status, value=True, key=f"individual_supply_zone_status_{_idx}"
    ):
        _individual_supply_statuses.append(_status)
_individual_selected_zone_statuses = {
    "Demand": _individual_demand_statuses,
    "Supply": _individual_supply_statuses,
}
_individual_core_status_slot = st.empty()
_individual_core_result_slot = st.empty()
if st.button(
    _stock_summary_button_label("individual_core_loading", "individual_core_completed"),
    key="load_individual_core_zone_result", use_container_width=True,
    on_click=_begin_stock_summary_load,
    args=("individual_core_loading", "individual_core_zone_result_requested"),
):
    pass

st.markdown("**Complete SMC Analysis Result — Individual**")
_individual_complete_status_slot = st.empty()
if st.button(
    _stock_summary_button_label("individual_complete_loading", "individual_complete_completed"),
    key="load_individual_complete_smc_result", use_container_width=True,
    on_click=_begin_stock_summary_load,
    args=("individual_complete_loading", "individual_complete_smc_result_requested", "individual_stock_summary_symbol"),
):
    if _selected_stock_summary_symbol:
        st.session_state["formula_run_smc_symbol"] = _selected_stock_summary_symbol

if st.session_state.get("individual_complete_loading_missing_selection", False):
    st.warning("আগে একটি Share নির্বাচন করুন।")

st.title("📊 DSE Live Market Dashboard")
st.caption("Excel-এর Market sheet অনুযায়ী Live Market Data + Manual Zone Input + Formula-based Monitoring.")

@st.cache_data(ttl=60, show_spinner=False)
def load_dse_quotes():
    from bdshare import get_current_trade_data
    data = get_current_trade_data()
    return data if isinstance(data, pd.DataFrame) else pd.DataFrame(data) if data is not None else pd.DataFrame()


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

# Build a normalized ticker-to-live-quote lookup used by Formula Results and Zone Entry.
code_col = find_col(quotes, ["Trading Code", "Trading_Code", "Symbol", "Code", "TradingCode"])
price_col = find_col(quotes, ["LTP", "Last Traded Price", "Last Price", "Close", "Closing Price"])
category_col = find_col(quotes, ["Category", "Market Category", "MarketClass"])
sector_col = find_col(quotes, ["Sector", "Sector Name", "SectorName"])
quote_map = {}
if code_col is not None and not quotes.empty:
    quote_frame = quotes.copy()
    quote_frame[code_col] = quote_frame[code_col].astype(str).str.strip().str.upper()
    quote_map = {
        row[code_col]: row
        for _, row in quote_frame.iterrows()
        if row[code_col] and row[code_col] != "NAN"
    }

if not symbols and not quotes.empty:
    code_col = find_col(quotes, ["Trading Code", "Trading_Code", "Symbol", "Code"])
    if code_col:
        symbols = sorted(quotes[code_col].dropna().astype(str).str.strip().str.upper().unique().tolist())

# Formula Results is the primary workspace. Zone Entry opens only on demand
# from a row's Edit button, so no separate editor panel remains above the table.
if "formula_result_symbols" not in st.session_state:
    # First load: all currently available DSE shares appear in Formula Results.
    st.session_state["formula_result_symbols"] = list(symbols)

# Share Selection is a collapsed add-back panel; it does not control or filter
# the Formula Results table. All DSE shares are preselected in its picker.
if "share_add_selection" not in st.session_state:
    st.session_state["share_add_selection"] = list(symbols)

with st.expander("➕ Share Selection — Add Shares", expanded=False):
    st.multiselect(
        "DSE Share List (সব Share প্রাথমিকভাবে Selected)",
        options=symbols,
        key="share_add_selection",
        help="Formula Results থেকে কোনো Share সরালে এখান থেকে আবার নির্বাচন করে Add করুন।",
    )
    if st.button("＋ Add Selected Shares to Formula Results", key="add_selected_shares_panel"):
        selected_to_add = st.session_state.get("share_add_selection", [])
        existing = st.session_state.get("formula_result_symbols", [])
        st.session_state["formula_result_symbols"] = list(dict.fromkeys(existing + selected_to_add))
        st.rerun()

c1, c2 = st.columns([1, 3])
with c1:
    refresh = st.button("🔄 Refresh Live Data", type="primary", use_container_width=True)
with c2:
    st.caption("Live quote cache: 60 seconds | Manual Zone values are retained in this session")
if refresh:
    load_dse_quotes.clear()
    load_dse_symbols.clear()
    fetch_market_category.clear()
    fetch_market_sector.clear()
    st.rerun()

formula_symbols = list(st.session_state["formula_result_symbols"])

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

def _edit_formula_result_row():
    click = st.session_state.get("formula_result_edit_click")
    row_symbols = st.session_state.get("formula_result_row_symbols", [])
    if click is None:
        return
    try:
        row_index = int(click["row"])
    except (KeyError, TypeError, ValueError):
        return
    if 0 <= row_index < len(row_symbols):
        st.session_state["zone_entry_symbol"] = row_symbols[row_index]

def _run_formula_result_smc_row():
    click = st.session_state.get("formula_result_run_smc_click")
    row_symbols = st.session_state.get("formula_result_row_symbols", [])
    if click is None:
        return
    try:
        row_index = int(click["row"])
    except (KeyError, TypeError, ValueError):
        return
    if 0 <= row_index < len(row_symbols):
        st.session_state["formula_run_smc_symbol"] = row_symbols[row_index]


@st.dialog("Zone Entry", width="large")
def show_zone_entry(symbol):
    st.markdown(f"### {symbol} — Zone Entry")
    st.caption("এই Share-এর Daily, Weekly ও Monthly Demand/Supply Zone এখানে সম্পাদনা করুন।")
    quote = quote_map.get(symbol)
    current_price = np.nan if quote is None or price_col is None else as_number(quote[price_col])
    if pd.notna(current_price):
        st.metric("Current Price", f"{current_price:g}")
    else:
        st.info("এই মুহূর্তে Live Price পাওয়া যায়নি।")
    for timeframe in TIMEFRAMES:
        st.markdown(f"**{timeframe} Zones**")
        demand_col, supply_col = st.columns(2)
        for side, target_col in [("Demand", demand_col), ("Supply", supply_col)]:
            with target_col:
                st.markdown(f"**{side} Zone**")
                state_key, zones = zone_list_state(symbol, timeframe, side)
                add_col, count_col = st.columns([1, 3])
                with add_col:
                    if st.button("＋ Add", key=f"dialog_add::{symbol}::{timeframe}::{side}", use_container_width=True):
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
                            key=f"dialog_zone::{symbol}::{timeframe}::{side}::{idx}::low",
                        )
                    with high_col:
                        zone["high"] = st.number_input(
                            "High", min_value=0.0, value=float(zone["high"] or 0.0),
                            step=0.05, format="%.2f",
                            key=f"dialog_zone::{symbol}::{timeframe}::{side}::{idx}::high",
                        )
                    with remove_col:
                        st.write("")
                        if st.button("−", key=f"dialog_remove::{symbol}::{timeframe}::{side}::{idx}", help="এই Zone মুছুন"):
                            st.session_state[state_key].pop(idx)
                            if not st.session_state[state_key]:
                                st.session_state[state_key].append({"low": None, "high": None})
                            st.rerun()
    st.divider()
    remove_col, close_col = st.columns(2)
    with remove_col:
        if st.button("✖ Remove Share from Formula Results", type="secondary", key=f"dialog_remove_share::{symbol}"):
            st.session_state["formula_result_symbols"] = [
                item for item in st.session_state.get("formula_result_symbols", [])
                if item != symbol
            ]
            st.session_state.pop("zone_entry_symbol", None)
            st.rerun()
    with close_col:
        if st.button("Close", key=f"dialog_close::{symbol}"):
            st.session_state.pop("zone_entry_symbol", None)
            st.rerun()


st.subheader("Demand/Supply Zone Detector")

# Open Zone Entry only after a row-level Edit action.
active_zone_symbol = st.session_state.get("zone_entry_symbol")
if active_zone_symbol:
    show_zone_entry(active_zone_symbol)


# Add a ticker directly to Formula Results without changing the editor selection.
add_search_col, add_button_col = st.columns([4, 1])
with add_search_col:
    formula_add_symbol = st.selectbox(
        "Search Share to add directly to Formula Results",
        options=[""] + symbols,
        format_func=lambda value: "Ticker লিখে খুঁজুন..." if value == "" else value,
        key="formula_result_add_search",
    )
with add_button_col:
    st.write("")
    if st.button("＋ Add Share", key="add_formula_result_share", use_container_width=True):
        if formula_add_symbol:
            if formula_add_symbol not in st.session_state["formula_result_symbols"]:
                st.session_state["formula_result_symbols"].append(formula_add_symbol)
            st.rerun()
        else:
            st.warning("আগে একটি Share নির্বাচন করুন।")

if dashboard.empty:
    st.info("Formula Results-এ Share যোগ করতে উপরের Search Box ব্যবহার করুন।")
else:
    # Keep a stable row-to-symbol map for the Edit button callback.
    st.session_state["formula_result_row_symbols"] = dashboard["Stock Ticker"].astype(str).tolist()
    # Keep Edit immediately beside the ticker and add a per-share SMC runner.
    dashboard.insert(1, "Edit", "✏️ Edit")
    dashboard.insert(2, "Run SMC", "🚀 Run SMC")
    st.dataframe(
        dashboard,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Edit": st.column_config.ButtonColumn(
                "Edit",
                help="এই Share-এর Live Data & Manual Zone Entry খুলুন।",
                type="secondary",
                on_click=_edit_formula_result_row,
                key="formula_result_edit_click",
            ),
            "Run SMC": st.column_config.ButtonColumn(
                "Run SMC",
                help="Supabase-এর সংরক্ষিত Historical Data দিয়ে এই Share-এর Complete SMC Analysis চালান।",
                type="primary",
                on_click=_run_formula_result_smc_row,
                key="formula_result_run_smc_click",
            ),
        },
    )
    # The selected SMC dashboard is rendered inline at the bottom of this page.
    st.download_button(
        "⬇️ Download Market Dashboard CSV",
        dashboard.drop(columns=["Edit", "Run SMC"]).to_csv(index=False).encode("utf-8-sig"),
        "dse_market_dashboard.csv",
        "text/csv",
    )

# Populate the All Stock manual Detector summary from the same editable zone state
# used by Formula Results. No automatic zone detection is used in this section.
_manual_members = {
    tf: {
        side: {sym for sym in formula_symbols if all_zone_data.get((sym, tf), {}).get(side.lower())}
        for side in ("Demand", "Supply")
    } for tf in TIMEFRAMES
}
_manual_status = {tf: {} for tf in TIMEFRAMES}
for _tf in TIMEFRAMES:
    for _sym in formula_symbols:
        _q = quote_map.get(_sym)
        _p = np.nan if _q is None or price_col is None else as_number(_q[price_col])
        _z = all_zone_data.get((_sym, _tf), {"demand": [], "supply": []})
        _manual_status[_tf][_sym] = multi_zone_status(_p, _z["demand"], _z["supply"]) if pd.notna(_p) else ""
def _manual_count(label, tf=None):
    if label == "Daily + Weekly Demand":
        return len(_manual_members["Daily"]["Demand"] & _manual_members["Weekly"]["Demand"])
    if label == "Daily + Monthly Demand":
        return len(_manual_members["Daily"]["Demand"] & _manual_members["Monthly"]["Demand"])
    if label == "Weekly + Monthly Demand":
        return len(_manual_members["Weekly"]["Demand"] & _manual_members["Monthly"]["Demand"])
    if label == "All 3 Demand Timeframes":
        return len(set.intersection(*[_manual_members[x]["Demand"] for x in TIMEFRAMES])) if formula_symbols else 0
    if label == "Weekly + Monthly Support":
        return len(_manual_members["Weekly"]["Demand"] & _manual_members["Monthly"]["Demand"])
    if label == "Weekly Support Zone":
        return len(_manual_members["Weekly"]["Demand"])
    if label == "Monthly Support Zone":
        return len(_manual_members["Monthly"]["Demand"])
    if label in ("Daily Demand Zone", "Weekly Demand Zone", "Monthly Demand Zone"):
        return len(_manual_members[label.split()[0]]["Demand"])
    if label in ("Daily Supply Zone", "Weekly Supply Zone", "Monthly Supply Zone"):
        return len(_manual_members[label.split()[0]]["Supply"])
    if label == "Daily Demand Break ↓":
        return sum("Demand Breakdown" in x for x in _manual_status["Daily"].values())
    if label == "Weekly Demand Break ↓":
        return sum("Demand Breakdown" in x for x in _manual_status["Weekly"].values())
    if label == "Monthly Demand Break ↓":
        return sum("Demand Breakdown" in x for x in _manual_status["Monthly"].values())
    if label == "Daily Supply Break ↑":
        return sum("Supply Breakout" in x for x in _manual_status["Daily"].values())
    if label == "Weekly Supply Break ↑":
        return sum("Supply Breakout" in x for x in _manual_status["Weekly"].values())
    if label == "Monthly Supply Break ↑":
        return sum("Supply Breakout" in x for x in _manual_status["Monthly"].values())
    return "—"
_stock_summary_should_refresh = False
with (st.spinner("Manual Zone Detector Result তৈরি হচ্ছে...") if st.session_state.get("manual_detector_loading", False) else nullcontext()):
    _zone_detector_table["Share Count"] = [
        _manual_count(row["Indicator"]) for _, row in _zone_detector_table.iterrows()
    ]
if st.session_state.get("manual_zone_detector_analysis_loaded", False):
    _zone_detector_result_slot.dataframe(_zone_detector_table, use_container_width=True, hide_index=True)
    if st.session_state.get("manual_detector_loading", False):
        _finish_stock_summary_load("manual_detector_loading", "manual_detector_completed", "manual_detector_loaded_at")
        _stock_summary_should_refresh = True
else:
    _zone_detector_result_slot.info("এই Result দেখতে উপরের Load Analysis বাটনে ক্লিক করুন।")
if st.session_state.get("manual_detector_completed", False):
    _all_manual_status_slot.success(_stock_summary_loaded_text("manual_detector_completed", "manual_detector_loaded_at"))


# Market-wide opportunity scan uses the existing Core SMC zone detector,
# prepared Supabase history, timeframe resampling and lifecycle validation.
# It does not modify the Core SMC engine or any existing analysis result.
if st.session_state.get("market_scan_requested", False):
    _market_scan_symbols = list(dict.fromkeys(
        str(_symbol).strip().upper() for _symbol in symbols if str(_symbol).strip()
    ))
    _market_scan_records = []
    _market_scan_errors = []
    _market_scan_no_history = 0
    _market_scan_no_quote = 0
    _market_scan_history_count = 0

    try:
        from smc_dashboard_inline import (
            load_supabase_history as _load_market_scan_history,
            _load_prepared_smc_history_cached as _prepare_market_scan_history,
            _cached_resample_ohlcv as _resample_market_scan_history,
            _cached_core_smc_zones as _get_market_scan_core_zones,
        )
        from zone_lifecycle import apply_zone_lifecycle as _apply_market_scan_lifecycle

        _market_scan_progress = st.progress(0.0)
        _market_scan_progress_text = st.empty()
        _market_scan_live_table = st.empty()
        _market_scan_live_columns = [
            "Share", "Current Price", "Demand TF", "Demand Zone",
            "Supply TF", "Supply Zone", "Entry", "Target",
            "Risk %", "Reward %", "Risk:Reward", "Scan Status",
        ]
        _market_scan_progress_text.caption(
            f"SMC Scan প্রস্তুত: 0/{len(_market_scan_symbols):,} shares checked · 0 result rows"
        )

        def _report_market_scan_progress(_completed, _total):
            _market_scan_progress.progress(_completed / max(1, _total))
            _market_scan_progress_text.caption(
                f"SMC Scan: {_completed:,}/{_total:,} shares checked · "
                f"{len(_market_scan_records):,} result rows"
            )
            # Table redraw in small batches to show incremental results without
            # forcing a full dataframe render after every single ticker.
            if _completed % 5 == 0 or _completed >= _total:
                if _market_scan_records:
                    _market_scan_live_table.dataframe(
                        pd.DataFrame(_market_scan_records).reindex(columns=_market_scan_live_columns),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    _market_scan_live_table.info("প্রথম Share-এর ফলাফলের অপেক্ষায়...")

        for _scan_index, _scan_symbol in enumerate(_market_scan_symbols):
            _scan_quote = quote_map.get(_scan_symbol)
            _scan_price = (
                np.nan
                if _scan_quote is None or price_col is None
                else as_number(_scan_quote[price_col])
            )
            if pd.isna(_scan_price) or _scan_price <= 0:
                _market_scan_no_quote += 1
                _market_scan_records.append({
                    "Share": _scan_symbol, "Current Price": np.nan,
                    "Demand TF": "—", "Demand Zone": "—",
                    "Supply TF": "—", "Supply Zone": "—",
                    "Entry": np.nan, "Target": np.nan,
                    "Risk %": np.nan, "Reward %": np.nan,
                    "Risk:Reward": np.nan, "Scan Status": "Live Price নেই",
                    "_Core Qualified": False,
                })
                _report_market_scan_progress(_scan_index + 1, len(_market_scan_symbols))
                continue

            try:
                _scan_raw_history = _load_market_scan_history(_scan_symbol)
                if _scan_raw_history is None or _scan_raw_history.empty:
                    _market_scan_no_history += 1
                    _market_scan_records.append({
                        "Share": _scan_symbol, "Current Price": float(_scan_price),
                        "Demand TF": "—", "Demand Zone": "—",
                        "Supply TF": "—", "Supply Zone": "—",
                        "Entry": np.nan, "Target": np.nan,
                        "Risk %": np.nan, "Reward %": np.nan,
                        "Risk:Reward": np.nan, "Scan Status": "Historical Data নেই",
                        "_Core Qualified": False,
                    })
                    _report_market_scan_progress(_scan_index + 1, len(_market_scan_symbols))
                    continue

                _scan_prepared, _scan_invalid, _scan_warning, _scan_source_rows = (
                    _prepare_market_scan_history(_scan_symbol, _scan_raw_history)
                )
                if _scan_prepared is None or _scan_prepared.empty:
                    _market_scan_no_history += 1
                    _market_scan_records.append({
                        "Share": _scan_symbol, "Current Price": float(_scan_price),
                        "Demand TF": "—", "Demand Zone": "—",
                        "Supply TF": "—", "Supply Zone": "—",
                        "Entry": np.nan, "Target": np.nan,
                        "Risk %": np.nan, "Reward %": np.nan,
                        "Risk:Reward": np.nan, "Scan Status": "Valid History নেই",
                        "_Core Qualified": False,
                    })
                    _report_market_scan_progress(_scan_index + 1, len(_market_scan_symbols))
                    continue

                _market_scan_history_count += 1
                _scan_demand_candidates = []
                _scan_supply_candidates = []

                for _scan_tf in TIMEFRAMES:
                    _scan_tf_frame = (
                        _scan_prepared
                        if _scan_tf == "Daily"
                        else _resample_market_scan_history(_scan_prepared, _scan_tf)
                    )
                    if _scan_tf_frame is None or _scan_tf_frame.empty:
                        continue

                    _scan_zones = _get_market_scan_core_zones(_scan_tf_frame)
                    if _scan_zones is None or _scan_zones.empty:
                        continue
                    _scan_zones = _apply_market_scan_lifecycle(_scan_zones, _scan_tf_frame)

                    for _, _scan_zone in _scan_zones.iterrows():
                        if str(_scan_zone.get("Lifecycle Status", "Active")) != "Active":
                            continue
                        _scan_side = str(_scan_zone.get("Zone Type", "")).strip().title()
                        _scan_proximal = as_number(_scan_zone.get("Proximal"))
                        _scan_distal = as_number(_scan_zone.get("Distal"))
                        if (
                            pd.isna(_scan_proximal)
                            or pd.isna(_scan_distal)
                            or _scan_proximal <= 0
                            or _scan_distal <= 0
                        ):
                            continue

                        _scan_candidate = {
                            "Timeframe": _scan_tf,
                            "Proximal": float(_scan_proximal),
                            "Distal": float(_scan_distal),
                            "Freshness Score": _scan_zone.get(
                                "Forward Freshness Score",
                                _scan_zone.get("Freshness Score"),
                            ),
                            "Strength Score": _scan_zone.get("Strength Score"),
                            "Core Score": _scan_zone.get(
                                "Forward Core Score",
                                _scan_zone.get("Core Score"),
                            ),
                            "Core Qualification": _scan_zone.get(
                                "Forward Core Qualification",
                                _scan_zone.get("Core Qualification", "Not 7/7"),
                            ),
                            "Test Status": _scan_zone.get("Test Status", "Unavailable"),
                            "Pattern": _scan_zone.get("Pattern", ""),
                            "Zone Date": _scan_zone.get("Zone Date"),
                        }
                        if _scan_side == "Demand" and _scan_distal < _scan_proximal < _scan_price:
                            _scan_candidate["Distance %"] = (
                                (_scan_price - _scan_proximal) / _scan_price * 100.0
                            )
                            _scan_demand_candidates.append(_scan_candidate)
                        elif _scan_side == "Supply" and _scan_price < _scan_proximal < _scan_distal:
                            _scan_candidate["Distance %"] = (
                                (_scan_proximal - _scan_price) / _scan_price * 100.0
                            )
                            _scan_supply_candidates.append(_scan_candidate)

                _scan_demand = (
                    min(_scan_demand_candidates, key=lambda _z: _z["Distance %"])
                    if _scan_demand_candidates else None
                )
                _scan_supply = (
                    min(_scan_supply_candidates, key=lambda _z: _z["Distance %"])
                    if _scan_supply_candidates else None
                )

                _scan_entry = _scan_demand["Proximal"] if _scan_demand else np.nan
                _scan_stop = _scan_demand["Distal"] if _scan_demand else np.nan
                _scan_target = _scan_supply["Proximal"] if _scan_supply else np.nan
                _scan_risk = (
                    _scan_entry - _scan_stop
                    if pd.notna(_scan_entry) and pd.notna(_scan_stop)
                    else np.nan
                )
                _scan_reward = (
                    _scan_target - _scan_entry
                    if pd.notna(_scan_entry) and pd.notna(_scan_target)
                    else np.nan
                )
                _scan_rr = (
                    _scan_reward / _scan_risk
                    if pd.notna(_scan_risk) and pd.notna(_scan_reward)
                    and _scan_risk > 0 and _scan_reward > 0
                    else np.nan
                )

                _market_scan_records.append({
                    "Share": _scan_symbol,
                    "Current Price": float(_scan_price),
                    "Demand TF": _scan_demand["Timeframe"] if _scan_demand else "Not Found",
                    "Demand Zone": (
                        f'{_scan_demand["Distal"]:.2f} – {_scan_demand["Proximal"]:.2f}'
                        if _scan_demand else "Not Found"
                    ),
                    "Freshness Score": _scan_demand.get("Freshness Score") if _scan_demand else None,
                    "Strength Score": _scan_demand.get("Strength Score") if _scan_demand else None,
                    "Core Score": _scan_demand.get("Core Score") if _scan_demand else None,
                    "Core Qualification": _scan_demand.get("Core Qualification") if _scan_demand else "No Demand Zone",
                    "Test Status": _scan_demand.get("Test Status") if _scan_demand else None,
                    "Entry": _scan_entry,
                    "Stop Loss Reference (Distal)": _scan_stop,
                    "Entry Distance %": _scan_demand.get("Distance %") if _scan_demand else np.nan,
                    "Supply TF": _scan_supply["Timeframe"] if _scan_supply else "Not Found",
                    "Supply Zone": (
                        f'{_scan_supply["Proximal"]:.2f} – {_scan_supply["Distal"]:.2f}'
                        if _scan_supply else "Not Found"
                    ),
                    "Target": _scan_target,
                    "Risk %": (
                        _scan_risk / _scan_entry * 100.0
                        if pd.notna(_scan_risk) and pd.notna(_scan_entry) and _scan_entry > 0
                        else np.nan
                    ),
                    "Reward %": (
                        _scan_reward / _scan_entry * 100.0
                        if pd.notna(_scan_reward) and pd.notna(_scan_entry) and _scan_entry > 0
                        else np.nan
                    ),
                    "Risk:Reward": _scan_rr,
                    "Scan Status": "Complete",
                    "_Core Qualified": bool(
                        _scan_demand
                        and str(_scan_demand.get("Core Qualification", "")) == "7/7 Qualified"
                    ),
                })

            except Exception as _scan_error:
                _market_scan_errors.append(f"{_scan_symbol}: {str(_scan_error)[:160]}")
                _market_scan_records.append({
                    "Share": _scan_symbol, "Current Price": float(_scan_price),
                    "Demand TF": "—", "Demand Zone": "—",
                    "Supply TF": "—", "Supply Zone": "—",
                    "Entry": np.nan, "Target": np.nan,
                    "Risk %": np.nan, "Reward %": np.nan,
                    "Risk:Reward": np.nan,
                    "Scan Status": f"Error: {str(_scan_error)[:100]}",
                    "_Core Qualified": False,
                })

            _report_market_scan_progress(_scan_index + 1, len(_market_scan_symbols))

        st.session_state["market_scan_raw_results"] = _market_scan_records
        st.session_state["market_scan_summary"] = {
            "universe": len(_market_scan_symbols),
            "history": _market_scan_history_count,
            "no_history": _market_scan_no_history,
            "no_quote": _market_scan_no_quote,
            "errors": len(_market_scan_errors),
            "error_examples": _market_scan_errors[:5],
        }
        st.session_state["market_scan_requested"] = False
        _market_scan_status_slot.success(
            f"Scan সম্পন্ন: {_market_scan_history_count:,}/{len(_market_scan_symbols):,} shares-এর "
            f"Supabase Historical Data পরীক্ষা হয়েছে। History নেই: {_market_scan_no_history:,} · "
            f"Live Price নেই: {_market_scan_no_quote:,} · Error: {len(_market_scan_errors):,}"
        )
        if _market_scan_errors:
            _market_scan_status_slot.warning(
                "কিছু Share-এর SMC Scan সম্পন্ন হয়নি। উদাহরণ: "
                + " | ".join(_market_scan_errors[:5])
            )
    except Exception as _market_scan_setup_error:
        st.session_state["market_scan_requested"] = False
        _market_scan_status_slot.error(
            f"Market-wide SMC Scan চালানো যায়নি: {str(_market_scan_setup_error)[:300]}"
        )

_market_scan_raw_results = st.session_state.get("market_scan_raw_results", [])
_market_scan_summary = st.session_state.get("market_scan_summary", {})
if _market_scan_raw_results:
    _market_scan_frame = pd.DataFrame(_market_scan_raw_results)
    _include_nonqualified = st.session_state.get("market_scan_include_nonqualified", True)
    _market_scan_candidates = _market_scan_frame[
        _market_scan_frame["Risk:Reward"].notna()
        & (_market_scan_frame["Risk:Reward"] > 0)
        & (_market_scan_frame["Risk %"].notna())
        & (_market_scan_frame["Reward %"].notna())
    ].copy()
    if not _include_nonqualified:
        _market_scan_candidates = _market_scan_candidates[
            _market_scan_candidates["_Core Qualified"] == True
        ]
    _market_scan_top20 = _market_scan_candidates.sort_values(
        ["Risk:Reward", "Risk %", "Entry Distance %"],
        ascending=[False, True, True],
    ).head(20)
    _market_scan_display_columns = [
        "Share", "Current Price", "Demand TF", "Demand Zone",
        "Freshness Score", "Strength Score", "Core Score",
        "Core Qualification", "Test Status", "Entry",
        "Stop Loss Reference (Distal)", "Entry Distance %",
        "Supply TF", "Supply Zone", "Target", "Risk %",
        "Reward %", "Risk:Reward", "Scan Status",
    ]
    with _market_scan_result_slot.container():
        st.markdown("**Top 20 — Low Risk / High Reward Opportunities**")
        st.caption(
            f"যোগ্য Opportunity: {_market_scan_candidates.shape[0]:,} · "
            f"দেখানো হচ্ছে: {min(20, _market_scan_top20.shape[0]):,}টি · "
            f"7/7-এর বাইরে Zone অন্তর্ভুক্ত: {'হ্যাঁ' if _include_nonqualified else 'না'}"
        )
        if _market_scan_top20.empty:
            st.info("এই Scan-এ শর্ত পূরণ করা Risk–Reward Opportunity পাওয়া যায়নি।")
        else:
            st.dataframe(
                _market_scan_top20[_market_scan_display_columns].reset_index(drop=True),
                use_container_width=True,
                hide_index=True,
            )
        with st.expander("সব Scanned Share-এর Closest Zone Result"):
            st.dataframe(
                _market_scan_frame[_market_scan_display_columns].reset_index(drop=True),
                use_container_width=True,
                hide_index=True,
            )
        if _market_scan_summary:
            st.caption(
                f"Universe: {_market_scan_summary.get('universe', 0):,} · "
                f"History checked: {_market_scan_summary.get('history', 0):,} · "
                f"No history: {_market_scan_summary.get('no_history', 0):,} · "
                f"No live quote: {_market_scan_summary.get('no_quote', 0):,}"
            )
        st.caption(
            "Calculation: Entry = Demand Proximal; Risk reference = Demand Distal; "
            "Target = Closest Supply Proximal. Stop-loss buffer is not added because "
            "no approved buffer/tick rule was specified."
        )
else:
    if st.session_state.get("market_scan_summary"):
        _market_scan_status_slot.info(
            "Scan হয়েছে, কিন্তু Ranking-এর জন্য দুই পাশের Zone ও positive Risk–Reward "
            "একসঙ্গে পাওয়া যায়নি।"
        )
    else:
        _market_scan_result_slot.info("All Share-এর Market-wide SMC Scan চালাতে উপরের বাটনে ক্লিক করুন।")

# Individual Stock Summary results: manual-entry detector and unchanged Core SMC output.
# Each result has its own button/state and is scoped to the selected share.
with (st.spinner("Individual Stock Summary Analysis চলছে...") if (st.session_state.get("individual_manual_loading", False) or st.session_state.get("individual_core_loading", False)) else nullcontext()):
    if _selected_stock_summary_symbol:
        _individual_symbol = _selected_stock_summary_symbol
        if st.session_state.get("individual_manual_zone_result_requested", False):
            st.markdown(f"#### {_individual_symbol} — Manual Demand/Supply Zone Result")
            _manual_individual_rows = []
            _individual_quote = quote_map.get(_individual_symbol)
            _individual_price = np.nan if _individual_quote is None or price_col is None else as_number(_individual_quote[price_col])
            for _tf in TIMEFRAMES:
                _zones = all_zone_data.get((_individual_symbol, _tf), {"demand": [], "supply": []})
                for _side in ("demand", "supply"):
                    for _idx, _zone in enumerate(_zones.get(_side, []), start=1):
                        _low, _high = _zone.get("low"), _zone.get("high")
                        _inside = pd.notna(_individual_price) and _low <= _individual_price <= _high
                        _broken = pd.notna(_individual_price) and ((_side == "demand" and _individual_price < _low) or (_side == "supply" and _individual_price > _high))
                        _manual_individual_rows.append({
                            "Timeframe": _tf, "Zone Type": _side.title(), "Zone #": _idx,
                            "Low": _low, "High": _high,
                            "Current Price": _individual_price if pd.notna(_individual_price) else "Unavailable",
                            "Status": "Inside Zone" if _inside else "Demand Break" if _side == "demand" and _broken else "Supply Breakout" if _side == "supply" and _broken else "Not Inside / Not Broken",
                        })
            if _manual_individual_rows:
                st.dataframe(pd.DataFrame(_manual_individual_rows), use_container_width=True, hide_index=True)
            else:
                st.info("এই Share-এর জন্য Zone Entry-তে কোনো valid Manual Demand/Supply Zone সংরক্ষিত নেই।")
        else:
            st.info("Manual Zone Entry-ভিত্তিক এই Share-এর ফলাফল দেখতে এই কলামের Load Analysis চাপুন।")
    
        if st.session_state.get("individual_core_zone_result_requested", False):
            _individual_core_analysis_succeeded = False
            _individual_core_error_message = None
            _individual_core_warning_message = None
            _individual_core_frames_by_tf = {}
            try:
                from smc_dashboard_inline import (
                    load_supabase_history as _load_individual_supabase_history,
                    _load_prepared_smc_history_cached as _prepare_individual_smc_history,
                    _cached_resample_ohlcv as _resample_individual_smc_history,
                    _cached_core_smc_zones as _get_individual_core_zones,
                )
                _raw_individual_history = _load_individual_supabase_history(_individual_symbol)
                if _raw_individual_history is None or _raw_individual_history.empty:
                    _individual_core_result_slot.warning("Supabase Historical OHLCV পাওয়া যায়নি; Core SMC Result তৈরি করা যায়নি।")
                else:
                    _prepared_individual, _invalid_individual, _warning_individual, _source_rows_individual = _prepare_individual_smc_history(_individual_symbol, _raw_individual_history)
                    _individual_core_warning_message = _warning_individual
                    if _prepared_individual is None or _prepared_individual.empty:
                        _individual_core_result_slot.warning("Historical OHLCV পাওয়া গেছে, কিন্তু যাচাইয়ের পর ব্যবহারযোগ্য candle পাওয়া যায়নি।")
                    else:
                        for _tf in TIMEFRAMES:
                            _tf_frame = _prepared_individual if _tf == "Daily" else _resample_individual_smc_history(_prepared_individual, _tf)
                            if _tf_frame is None or _tf_frame.empty:
                                _individual_core_frames_by_tf[_tf] = pd.DataFrame()
                                continue
                            _zones_frame = _get_individual_core_zones(_tf_frame)
                            if _zones_frame is not None and not _zones_frame.empty:
                                from zone_lifecycle import apply_zone_lifecycle as _apply_individual_zone_lifecycle
                                _individual_core_frames_by_tf[_tf] = _apply_individual_zone_lifecycle(_zones_frame, _tf_frame)
                            else:
                                _individual_core_frames_by_tf[_tf] = pd.DataFrame()

                        def _individual_zone_count(_timeframe, _side):
                            _frame = _individual_core_frames_by_tf.get(_timeframe, pd.DataFrame())
                            if _frame.empty or "Zone Type" not in _frame.columns:
                                return 0
                            if "Lifecycle Status" in _frame.columns:
                                _frame = _frame[_frame["Lifecycle Status"] == "Active"]
                            return int((_frame["Zone Type"].astype(str) == _side).sum())

                        # Combination rows show the total number of detected zones
                        # across the named timeframes for this selected share.
                        _daily_demand_count = _individual_zone_count("Daily", "Demand")
                        _weekly_demand_count = _individual_zone_count("Weekly", "Demand")
                        _monthly_demand_count = _individual_zone_count("Monthly", "Demand")
                        _daily_supply_count = _individual_zone_count("Daily", "Supply")
                        _weekly_supply_count = _individual_zone_count("Weekly", "Supply")
                        _monthly_supply_count = _individual_zone_count("Monthly", "Supply")

                        _individual_indicator_values = {
                            "Daily Demand Zone": _daily_demand_count,
                            "Weekly Demand Zone": _weekly_demand_count,
                            "Monthly Demand Zone": _monthly_demand_count,
                            "Daily + Weekly Demand": _daily_demand_count + _weekly_demand_count,
                            "Daily + Monthly Demand": _daily_demand_count + _monthly_demand_count,
                            "Weekly + Monthly Demand": _weekly_demand_count + _monthly_demand_count,
                            "All 3 Demand Timeframes": _daily_demand_count + _weekly_demand_count + _monthly_demand_count,
                            "Daily Demand Break ↓": "Unavailable — Core SMC zone output has no linked break-event field",
                            "Weekly Demand Break ↓": "Unavailable — Core SMC zone output has no linked break-event field",
                            "Monthly Demand Break ↓": "Unavailable — Core SMC zone output has no linked break-event field",
                            "Daily Supply Zone": _daily_supply_count,
                            "Weekly Supply Zone": _weekly_supply_count,
                            "Monthly Supply Zone": _monthly_supply_count,
                            "Daily Supply Break ↑": "Unavailable — Core SMC zone output has no linked break-event field",
                            "Weekly Supply Break ↑": "Unavailable — Core SMC zone output has no linked break-event field",
                            "Monthly Supply Break ↑": "Unavailable — Core SMC zone output has no linked break-event field",
                            "Weekly Support Zone": _weekly_demand_count,
                            "Monthly Support Zone": _monthly_demand_count,
                            "Weekly + Monthly Support": _weekly_demand_count + _monthly_demand_count,
                        }
                        _individual_indicator_table = pd.DataFrame([
                            {
                                "Category": _category,
                                "Indicator": _indicator,
                                "Result": _individual_indicator_values.get(_indicator, "Unavailable"),
                                "Description": _description,
                            }
                            for _category, _indicator, _description in _all_stock_smc_rows[:19]
                        ])
                        with _individual_core_result_slot.container():
                            st.markdown(f"#### {_individual_symbol} — Core SMC Indicator Summary")
                            st.dataframe(_individual_indicator_table, use_container_width=True, hide_index=True)

                            # Build the complete detected-zone list. UI filters below do not alter Core SMC detection.
                            _individual_zone_detail_rows = []
                            _zone_detail_columns = [
                                "Pattern", "Base Start", "Base End", "Proximal", "Distal",
                                "Test Count", "Test Status", "Last Test Date",
                                "Freshness Score", "Strength Score", "Lifecycle Status",
                                "Invalidation Date", "Invalidation Reason",
                            ]
                            for _tf_name, _tf_zone_frame in _individual_core_frames_by_tf.items():
                                if _tf_zone_frame is None or _tf_zone_frame.empty or "Zone Type" not in _tf_zone_frame.columns:
                                    continue
                                for _zone_side in ("Demand", "Supply"):
                                    _filtered_zones = _tf_zone_frame[
                                        _tf_zone_frame["Zone Type"].astype(str) == _zone_side
                                    ]
                                    for _, _zone_record in _filtered_zones.iterrows():
                                        _zone_detail = {"Timeframe": _tf_name, "Zone Type": _zone_side}
                                        for _column in _zone_detail_columns:
                                            if _column in _filtered_zones.columns:
                                                _zone_detail[_column] = _zone_record.get(_column)
                                        _individual_zone_detail_rows.append(_zone_detail)

                            st.markdown("#### Filtered Demand/Supply Zone Table")
                            if _individual_zone_detail_rows:
                                _zone_selection_table = pd.DataFrame(_individual_zone_detail_rows)
                                _timeframe_options = sorted(_zone_selection_table["Timeframe"].dropna().astype(str).unique().tolist())
                                _zone_type_options = ["Demand", "Supply"]
                                _test_status_options = sorted(_zone_selection_table["Test Status"].dropna().astype(str).unique().tolist()) if "Test Status" in _zone_selection_table.columns else []
                                _lifecycle_options = sorted(_zone_selection_table["Lifecycle Status"].dropna().astype(str).unique().tolist()) if "Lifecycle Status" in _zone_selection_table.columns else []

                                _filter_form_key = f"individual_zone_filter_form_{_individual_symbol}"
                                with st.form(key=_filter_form_key):
                                    _filter_cols = st.columns(4)
                                    _pending_timeframes = []
                                    _pending_zone_types = []
                                    _pending_test_statuses = []
                                    _pending_lifecycle_statuses = []

                                    with _filter_cols[0]:
                                        st.markdown("**Timeframe**")
                                        for _option in _timeframe_options:
                                            if st.checkbox(
                                                _option,
                                                value=_option in st.session_state.get(
                                                    f"individual_zone_applied_tf_{_individual_symbol}", _timeframe_options
                                                ),
                                                key=f"individual_zone_tf_filter_{_individual_symbol}_{_option}",
                                            ):
                                                _pending_timeframes.append(_option)

                                    with _filter_cols[1]:
                                        st.markdown("**Zone Type**")
                                        for _option in _zone_type_options:
                                            if st.checkbox(
                                                _option,
                                                value=_option in st.session_state.get(
                                                    f"individual_zone_applied_type_{_individual_symbol}", _zone_type_options
                                                ),
                                                key=f"individual_zone_type_filter_{_individual_symbol}_{_option}",
                                            ):
                                                _pending_zone_types.append(_option)

                                    with _filter_cols[2]:
                                        st.markdown("**Test Status**")
                                        for _option in _test_status_options:
                                            if st.checkbox(
                                                _option,
                                                value=_option in st.session_state.get(
                                                    f"individual_zone_applied_test_{_individual_symbol}", _test_status_options
                                                ),
                                                key=f"individual_zone_test_filter_{_individual_symbol}_{_option}",
                                            ):
                                                _pending_test_statuses.append(_option)

                                    with _filter_cols[3]:
                                        st.markdown("**Lifecycle Status**")
                                        for _option in _lifecycle_options:
                                            if st.checkbox(
                                                _option,
                                                value=_option in st.session_state.get(
                                                    f"individual_zone_applied_lifecycle_{_individual_symbol}", _lifecycle_options
                                                ),
                                                key=f"individual_zone_lifecycle_filter_{_individual_symbol}_{_option}",
                                            ):
                                                _pending_lifecycle_statuses.append(_option)

                                    _apply_zone_filters = st.form_submit_button(
                                        "Apply Filters / Reload Table",
                                        type="primary",
                                        use_container_width=True,
                                    )

                                if _apply_zone_filters:
                                    st.session_state[f"individual_zone_applied_tf_{_individual_symbol}"] = _pending_timeframes
                                    st.session_state[f"individual_zone_applied_type_{_individual_symbol}"] = _pending_zone_types
                                    st.session_state[f"individual_zone_applied_test_{_individual_symbol}"] = _pending_test_statuses
                                    st.session_state[f"individual_zone_applied_lifecycle_{_individual_symbol}"] = _pending_lifecycle_statuses

                                _selected_timeframes = st.session_state.get(
                                    f"individual_zone_applied_tf_{_individual_symbol}", _timeframe_options
                                )
                                _selected_zone_types = st.session_state.get(
                                    f"individual_zone_applied_type_{_individual_symbol}", _zone_type_options
                                )
                                _selected_test_statuses = st.session_state.get(
                                    f"individual_zone_applied_test_{_individual_symbol}", _test_status_options
                                )
                                _selected_lifecycle_statuses = st.session_state.get(
                                    f"individual_zone_applied_lifecycle_{_individual_symbol}", _lifecycle_options
                                )
                                _visible_zones = _zone_selection_table[
                                    _zone_selection_table["Timeframe"].astype(str).isin(_selected_timeframes)
                                    & _zone_selection_table["Zone Type"].astype(str).isin(_selected_zone_types)
                                ]
                                if "Test Status" in _visible_zones.columns:
                                    _visible_zones = _visible_zones[_visible_zones["Test Status"].astype(str).isin(_selected_test_statuses)]
                                if "Lifecycle Status" in _visible_zones.columns:
                                    _visible_zones = _visible_zones[_visible_zones["Lifecycle Status"].astype(str).isin(_selected_lifecycle_statuses)]

                                _visible_zones = _visible_zones.reset_index(drop=True)
                                _visible_zones.insert(0, "Select", False)
                                _zone_selection_key = (
                                    f"individual_zone_selection_{_individual_symbol}_"
                                    f"{'_'.join(_selected_timeframes)}_{'_'.join(_selected_zone_types)}_"
                                    f"{'_'.join(_selected_test_statuses)}_{'_'.join(_selected_lifecycle_statuses)}"
                                )
                                _zone_selection_result = st.data_editor(
                                    _visible_zones,
                                    use_container_width=True,
                                    hide_index=True,
                                    num_rows="fixed",
                                    key=_zone_selection_key,
                                    disabled=[_column for _column in _visible_zones.columns if _column != "Select"],
                                    column_config={
                                        "Select": st.column_config.CheckboxColumn(
                                            "Select",
                                            help="এই Zone-টি নির্বাচন করুন",
                                            default=False,
                                        )
                                    },
                                )
                                _selected_zone_count = int(_zone_selection_result["Select"].fillna(False).astype(bool).sum())
                                st.caption(
                                    f"মোট Zone: {len(_zone_selection_table)} · "
                                    f"Filter-এর পর: {len(_visible_zones)} · "
                                    f"নির্বাচিত: {_selected_zone_count}"
                                )
                            else:
                                st.info("এই Share-এর জন্য কোনো Core SMC Zone পাওয়া যায়নি।")

                            if _individual_core_warning_message:
                                st.warning(_individual_core_warning_message)
                            st.caption("Lifecycle Status আলাদা validation layer থেকে এসেছে; Core SMC Detection, Test Status, Freshness ও Strength অপরিবর্তিত। Invalidated Zone history table-এ থাকবে, কিন্তু Active Zone count-এ ধরা হবে না. Break-event indicators remain unavailable because the Core zone output does not provide linked break-event records.")
                        _individual_core_analysis_succeeded = True
            except Exception as _individual_core_error:
                _individual_core_error_message = str(_individual_core_error)[:250]
                _individual_core_result_slot.error(f"Core SMC Result load করা যায়নি: {_individual_core_error_message}")
            if _individual_core_analysis_succeeded:
                st.session_state["individual_core_analysis_success"] = True
                st.session_state.pop("individual_core_analysis_error", None)
            else:
                st.session_state["individual_core_analysis_success"] = False
                if _individual_core_error_message:
                    st.session_state["individual_core_analysis_error"] = _individual_core_error_message
        else:
            _individual_core_result_slot.info("বিদ্যমান Core SMC Engine-এর স্বয়ংক্রিয় ১৯টি Indicator Result দেখতে এই কলামের Load Analysis চাপুন।")
    
    
if st.session_state.get("individual_manual_loading", False):
    _finish_stock_summary_load("individual_manual_loading", "individual_manual_completed", "individual_manual_loaded_at")
    _stock_summary_should_refresh = True
if st.session_state.get("individual_manual_completed", False):
    _individual_manual_status_slot.success(_stock_summary_loaded_text("individual_manual_completed", "individual_manual_loaded_at"))
if st.session_state.get("individual_core_loading", False):
    if st.session_state.get("individual_core_analysis_success", False):
        _finish_stock_summary_load("individual_core_loading", "individual_core_completed", "individual_core_loaded_at")
        _stock_summary_should_refresh = True
    else:
        st.session_state["individual_core_loading"] = False
        st.session_state["individual_core_completed"] = False
if st.session_state.get("individual_core_completed", False) and st.session_state.get("individual_core_analysis_success", False):
    _individual_core_status_slot.success(_stock_summary_loaded_text("individual_core_completed", "individual_core_loaded_at"))
elif st.session_state.get("individual_core_zone_result_requested", False) and not st.session_state.get("individual_core_analysis_success", False):
    _individual_core_status_slot.warning("Analysis সম্পূর্ণ হয়নি — Result panel-এর error/warning দেখুন।")

# StockNow is the upstream source for DSEX, sector-index history and fundamentals.
# Its raw snapshots and reference candles are persisted separately from Core SMC data.
with (st.spinner("StockNow থেকে Market Summary data সংগ্রহ ও Supabase-এ সংরক্ষণ হচ্ছে...") if st.session_state.get("market_summary_loading", False) else nullcontext()):
    if st.session_state.get("market_summary_analysis_requested", False):
        st.session_state["market_summary_analysis_success"] = False
        try:
            from stocknow_market import sync_stocknow_market_summary
            _market_summary_frame, _market_sync_meta = sync_stocknow_market_summary(SECTOR_MAP)
            _market_summary_result_slot.dataframe(
                _market_summary_frame, use_container_width=True, hide_index=True
            )
            st.session_state["market_summary_analysis_success"] = True
            st.caption(
                "Source: StockNow | Instruments: "
                f"{_market_sync_meta.get('instruments_source')} | Fundamentals: "
                f"{_market_sync_meta.get('fundamentals_source')} | "
                f"Instrument records: {_market_sync_meta.get('instrument_count', 0)} | "
                f"Fundamental records: {_market_sync_meta.get('fundamental_count', 0)} | "
                f"PE companies: {_market_sync_meta.get('pe_companies', 0)} | "
                f"Latest StockNow quote update: {_market_sync_meta.get('latest_stocknow_quote_update') or 'timestamp unavailable'}"
            )
            if _market_sync_meta.get("history_errors"):
                st.warning(
                    "কিছু Index/Sector History পাওয়া যায়নি: "
                    + " | ".join(_market_sync_meta["history_errors"][:8])
                )
            if "DSEX" not in _market_sync_meta.get("index_symbols", []):
                st.warning("StockNow instrument list-এ DSEX history শনাক্ত হয়নি; DSEX Trend/RSI unavailable থাকতে পারে।")
        except Exception as _market_error:
            st.session_state["market_summary_analysis_success"] = False
            _market_summary_result_slot.error(
                f"StockNow Market Summary data load failed: {str(_market_error)[:500]}"
            )
            st.warning(
                "StockNow API বা Supabase connection ব্যর্থ হয়েছে। আগের সংরক্ষিত snapshot থাকলে সেটি ব্যবহার করার চেষ্টা করা হয়েছে।"
            )
    else:
        _market_summary_result_slot.info("Market Summary দেখতে এই কলামের নিজস্ব Load Analysis বাটনে ক্লিক করুন।")
if st.session_state.get("market_summary_loading", False):
    if st.session_state.get("market_summary_analysis_success", False):
        _finish_stock_summary_load("market_summary_loading", "market_summary_completed", "market_summary_loaded_at")
        _stock_summary_should_refresh = True
    else:
        st.session_state["market_summary_loading"] = False
        st.session_state["market_summary_completed"] = False
if st.session_state.get("market_summary_completed", False):
    _market_status_slot.success(_stock_summary_loaded_text("market_summary_completed", "market_summary_loaded_at"))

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

# ============================================================
# INLINE COMPLETE SMC DASHBOARD — RENDERED BELOW THE MAIN APP
# ============================================================
# ============================================================
# MAIN APP — ADVANCED SMC CHART
# Embedded directly in the root app with chart-left / shares-right layout.
# ============================================================
st.divider()
st.header("📈 Advanced SMC Chart")
st.caption(
    "একই Main App-এর মধ্যে Advanced SMC Chart। ডান পাশ থেকে Share নির্বাচন "
    "এবং উপরে D/W/M/6M Timeframe পরিবর্তন করুন।"
)

from smc_dashboard_inline import (
    get_dse_current_trading_codes as _get_chart_dse_codes,
    render_advanced_smc_chart_only as _render_main_advanced_smc_chart,
)
from market_data_sync import get_live_daily_candle as _get_main_chart_live_candle_raw, get_live_quote as _get_main_chart_live_quote

@st.cache_data(ttl=30, show_spinner=False)
def _get_main_chart_live_candle(symbol):
    """Throttle optional live-feed retries; Supabase history remains independent."""
    import logging
    try:
        return _get_main_chart_live_candle_raw(str(symbol).strip().upper())
    except Exception:
        logging.exception("Optional DSE live-candle fetch failed for %s", symbol)
        return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"])

from storage import (
    get_share_universe as _get_chart_share_universe,
    get_symbols_with_history as _get_chart_symbols_with_history,
)

@st.cache_data(ttl=3600, show_spinner=False)
def _load_main_advanced_smc_share_options():
    _symbols = set()
    try:
        _symbols.update(_get_chart_dse_codes() or [])
    except Exception:
        pass
    try:
        _symbols.update(_get_chart_symbols_with_history() or [])
    except Exception:
        pass
    try:
        _universe = _get_chart_share_universe() or []
        _symbols.update(
            str(_row.get("symbol", "")).strip().upper()
            for _row in _universe
        )
    except Exception:
        pass
    return sorted(
        str(_symbol).strip().upper()
        for _symbol in _symbols
        if str(_symbol).strip()
    )

# Visible diagnostics stay on screen while the chart is loading.
import time as _loading_time
_loading_diag_placeholder = st.empty()
_loading_diag_rows = []

def _update_chart_loading_diagnostics(stage, status, elapsed=None, detail=""):
    _existing = next((i for i, row in enumerate(_loading_diag_rows) if row["stage"] == stage), None)
    _row = {"stage": stage, "status": status, "elapsed": elapsed, "detail": detail}
    if _existing is None:
        _loading_diag_rows.append(_row)
    else:
        _loading_diag_rows[_existing] = _row
    _lines = ["| ধাপ | অবস্থা | সময় | বিস্তারিত |", "|---|---|---:|---|"]
    for _item in _loading_diag_rows:
        _icon = "⏳" if _item["status"] == "RUNNING" else ("✅" if _item["status"] == "COMPLETED" else "❌")
        _duration = f'{_item["elapsed"]:.2f}s' if isinstance(_item["elapsed"], (int, float)) else "—"
        _detail = str(_item["detail"]).replace("|", "/").replace("\n", " ")[:180]
        _lines.append(f'| {_item["stage"]} | {_icon} {_item["status"]} | {_duration} | {_detail} |')
    _loading_diag_placeholder.markdown("**⏱️ Loading Diagnostics**\n\n" + "\n".join(_lines))

_update_chart_loading_diagnostics("Share List Load", "RUNNING", None, "DSE + Supabase Share Universe")
_share_list_started = _loading_time.perf_counter()
try:
    _advanced_smc_share_options = _load_main_advanced_smc_share_options()
    _update_chart_loading_diagnostics("Share List Load", "COMPLETED", _loading_time.perf_counter() - _share_list_started, f"{len(_advanced_smc_share_options):,}টি Share")
except Exception as _share_list_error:
    _update_chart_loading_diagnostics("Share List Load", "FAILED", _loading_time.perf_counter() - _share_list_started, str(_share_list_error)[:180])
    raise

if not _advanced_smc_share_options:
    st.error(
        "Advanced SMC Chart-এর Share List পাওয়া যায়নি। "
        "DSE source অথবা Supabase Share Universe যাচাই করুন।"
    )
else:
    _chart_default_symbol = st.session_state.get(
        "formula_run_smc_symbol",
        st.session_state.get("selected_symbol", "SQURPHARMA"),
    )
    if _chart_default_symbol not in _advanced_smc_share_options:
        _chart_default_symbol = (
            "SQURPHARMA"
            if "SQURPHARMA" in _advanced_smc_share_options
            else _advanced_smc_share_options[0]
        )

    if "main_app_advanced_smc_selected_share" not in st.session_state:
        st.session_state["main_app_advanced_smc_selected_share"] = _chart_default_symbol

    # Quotes are prepared once in Streamlit and passed into the chart iframe.
    # The All Shares panel itself is rendered inside the chart, so it remains
    # part of the same fullscreen surface.
    _chart_quote_frame = pd.DataFrame()
    _quote_load_started = _loading_time.perf_counter()
    _update_chart_loading_diagnostics("Market Quote Load", "RUNNING", None, "Quote snapshot")
    try:
        _chart_quote_frame = load_dse_quotes()
        _update_chart_loading_diagnostics("Market Quote Load", "COMPLETED", _loading_time.perf_counter() - _quote_load_started, f"{len(_chart_quote_frame):,}টি quote row")
    except Exception as _quote_load_error:
        _update_chart_loading_diagnostics("Market Quote Load", "FAILED", _loading_time.perf_counter() - _quote_load_started, str(_quote_load_error)[:180])

    _quote_code_col = find_col(
        _chart_quote_frame,
        ["Trading Code", "Trading_Code", "Symbol", "Code", "Scrip"],
    ) if not _chart_quote_frame.empty else None
    _quote_last_col = find_col(
        _chart_quote_frame,
        ["LTP", "Last", "Last Price", "Close", "Closing Price"],
    ) if not _chart_quote_frame.empty else None
    _quote_change_col = find_col(
        _chart_quote_frame,
        ["Ch%", "Change %", "Percent Change", "Change Percent"],
    ) if not _chart_quote_frame.empty else None
    _quote_ycp_col = find_col(
        _chart_quote_frame,
        ["YCP", "Yesterday Close", "Previous Close"],
    ) if not _chart_quote_frame.empty else None

    _quote_lookup = {}
    if _quote_code_col:
        for _, _quote_row in _chart_quote_frame.iterrows():
            _quote_code = str(_quote_row.get(_quote_code_col, "")).strip().upper()
            if not _quote_code:
                continue
            _last_value = _quote_row.get(_quote_last_col) if _quote_last_col else None
            _last_number = as_number(_last_value) if _last_value is not None else np.nan
            _change_value = _quote_row.get(_quote_change_col) if _quote_change_col else None
            _change_number = as_number(_change_value) if _change_value is not None else np.nan
            if pd.isna(_change_number) and _quote_ycp_col and not pd.isna(_last_number):
                _ycp_number = as_number(_quote_row.get(_quote_ycp_col))
                if not pd.isna(_ycp_number) and _ycp_number > 0:
                    _change_number = (_last_number - _ycp_number) / _ycp_number * 100
            _quote_lookup[_quote_code] = {
                "last": None if pd.isna(_last_number) else float(_last_number),
                "change": None if pd.isna(_change_number) else float(_change_number),
            }

    _chart_share_rows = []
    for _share_code in _advanced_smc_share_options:
        _quote_values = _quote_lookup.get(_share_code, {})
        _chart_share_rows.append({
            "code": _share_code,
            "last": _quote_values.get("last"),
            "change": _quote_values.get("change"),
        })

    _main_advanced_smc_symbol = st.session_state[
        "main_app_advanced_smc_selected_share"
    ]
    st.subheader(f"{_main_advanced_smc_symbol} — Advanced SMC Chart")

    # Poll only the selected symbol in an isolated Streamlit fragment. The
    # chart iframe receives quote updates over BroadcastChannel, so the 5-second
    # poll does not rerun SMC engines or rebuild/reset the chart and drawings.
    import json as _live_json
    import streamlit.components.v1 as _components
    from datetime import datetime as _live_datetime
    from zoneinfo import ZoneInfo as _ZoneInfo

    @st.fragment(run_every="5s")
    def _poll_selected_chart_live_feed(_symbol):
        _symbol = str(_symbol).strip().upper()
        _checked_at = _live_datetime.now(_ZoneInfo("Asia/Dhaka")).strftime("%Y-%m-%d %H:%M:%S")
        try:
            _quote = _get_main_chart_live_quote(_symbol)
        except Exception as _exc:
            _quote = {"symbol": _symbol, "status": "UNAVAILABLE", "reason": str(_exc)[:160]}
        _quote = _quote or {"symbol": _symbol, "status": "UNAVAILABLE", "reason": "No quote returned"}
        _status = str(_quote.get("status", "UNAVAILABLE")).upper()
        _today_key = _live_datetime.now(_ZoneInfo("Asia/Dhaka")).strftime("%Y-%m-%d")
        _last_key = "advanced_smc_last_quote_" + _symbol
        if _status in ("LIVE", "MARKET CLOSED") and _quote.get("ltp") is not None:
            _quote = dict(_quote)
            _quote["local_received_at"] = _live_datetime.now(_ZoneInfo("Asia/Dhaka")).isoformat()
            _quote["local_trade_date"] = _today_key
            st.session_state[_last_key] = _quote
        elif _status == "UNAVAILABLE" or _status == "STALE":
            _previous = st.session_state.get(_last_key)
            if _previous and _previous.get("local_trade_date") == _today_key:
                try:
                    _age = (_live_datetime.now(_ZoneInfo("Asia/Dhaka")) -
                            _live_datetime.fromisoformat(_previous["local_received_at"])).total_seconds()
                except Exception:
                    _age = 999999
                if 0 <= _age <= 600:
                    _quote = dict(_previous)
                    _quote.update({
                        "status": "STALE", "age_seconds": _age,
                        "reason": "Both live sources currently unavailable; showing last verified quote",
                    })
                    _status = "STALE"
        _record = {
            "type": "quote", "symbol": _symbol,
            "date": _live_datetime.now(_ZoneInfo("Asia/Dhaka")).strftime("%Y-%m-%d"),
            "ltp": _quote.get("ltp"), "high": _quote.get("high"), "low": _quote.get("low"),
            "volume": _quote.get("volume"), "trade_count": _quote.get("trade_count"),
            "traded_value": _quote.get("traded_value"), "source": _quote.get("source"),
            "status": _status, "reason": _quote.get("reason", ""),
            "age_seconds": _quote.get("age_seconds"), "updated_at": _checked_at,
        }
        _channel = "dse-smc-live-" + _symbol
        _payload = _live_json.dumps(_record, separators=(",", ":"))
        _components.html(
            "<script>(function(){try{const c=new BroadcastChannel("
            + _live_json.dumps(_channel) + ");c.postMessage(" + _payload
            + ");c.close();}catch(e){}})();</script>", height=1, scrolling=False,
        )
        if _status in ("LIVE", "MARKET CLOSED", "STALE") and _record["ltp"] is not None:
            _age_text = f"{float(_record['age_seconds']):.0f}s old" if _record["age_seconds"] is not None else "age unknown"
            st.caption(
                f"{_status} · {_symbol} · Tk {float(_record['ltp']):.2f} · "
                f"Source: {_record['source']} · {_age_text} · Checked {_checked_at} (Dhaka)"
            )
        else:
            st.warning(
                f"UNAVAILABLE · {_symbol} · DSE ও AmarStock—দুই উৎস থেকেই যাচাইকৃত LTP পাওয়া যায়নি। "
                f"{_record['reason']} · Checked {_checked_at} (Dhaka)"
            )

    _poll_selected_chart_live_feed(_main_advanced_smc_symbol)

    # Initial render gets one provisional candle; subsequent 5-second updates
    # are applied inside the existing chart iframe without rebuilding the chart.
    _live_candle_started = _loading_time.perf_counter()
    _update_chart_loading_diagnostics("Initial Live Candle", "RUNNING", None, "ঐচ্ছিক live candle fetch")
    _main_chart_live_candle = _get_main_chart_live_candle(_main_advanced_smc_symbol)
    _update_chart_loading_diagnostics("Initial Live Candle", "COMPLETED", _loading_time.perf_counter() - _live_candle_started, f"{len(_main_chart_live_candle):,} row" if _main_chart_live_candle is not None else "কোনো live candle নেই")

    _chart_timeframe_options = {"D": "Daily", "W": "Weekly", "M": "Monthly", "6M": "Half-Yearly"}
    _main_chart_timeframe = st.session_state.get("main_app_advanced_smc_timeframe", "Daily")
    if _main_chart_timeframe not in _chart_timeframe_options.values():
        _main_chart_timeframe = "Daily"
    _update_chart_loading_diagnostics("Advanced SMC Chart", "RUNNING", None, f"{_main_advanced_smc_symbol} · {_main_chart_timeframe}")
    _zone_status_options = ["Fresh", "Tested Once", "Repeatedly Tested", "Pending Test"]
    _main_chart_demand_statuses = st.session_state.get(
        "main_chart_demand_zone_statuses", list(_zone_status_options)
    )
    _main_chart_supply_statuses = st.session_state.get(
        "main_chart_supply_zone_statuses", list(_zone_status_options)
    )

    _chart_event = _render_main_advanced_smc_chart(
        _main_advanced_smc_symbol, live_candle=_main_chart_live_candle,
        timeframe=_main_chart_timeframe, share_rows=_chart_share_rows,
        diagnostics_callback=_update_chart_loading_diagnostics,
        demand_zone_statuses=_main_chart_demand_statuses,
        supply_zone_statuses=_main_chart_supply_statuses,
    )
    if isinstance(_chart_event, dict):
        if _chart_event.get("type") == "zone_status_filter":
            _requested_demand = _chart_event.get("demand_statuses", [])
            _requested_supply = _chart_event.get("supply_statuses", [])
            st.session_state["main_chart_demand_zone_statuses"] = [
                _name for _name in _zone_status_options if _name in _requested_demand
            ]
            st.session_state["main_chart_supply_zone_statuses"] = [
                _name for _name in _zone_status_options if _name in _requested_supply
            ]
            # The custom component event already triggers Streamlit's rerun.
            # Avoid a second explicit rerun, which can cause repeated loading.
        elif _chart_event.get("type") == "save_drawings":
            _save_id = str(_chart_event.get("save_id", ""))
            _last_save_id = st.session_state.get("last_chart_drawing_save_id")
            if _save_id and _save_id != _last_save_id:
                try:
                    from storage import save_chart_drawings as _save_chart_drawings
                    _saved_count = _save_chart_drawings(
                        _chart_event.get("symbol", _main_advanced_smc_symbol),
                        _chart_event.get("timeframe", _main_chart_timeframe),
                        _chart_event.get("drawing_json", "[]"),
                    )
                    st.session_state["last_chart_drawing_save_id"] = _save_id
                    st.toast(f"Supabase-এ {_saved_count}টি Drawing স্থায়ীভাবে Save হয়েছে।", icon="☁️")
                except Exception as _drawing_save_error:
                    st.error(f"Drawing Supabase-এ Save হয়নি: {_drawing_save_error}")
        elif _chart_event.get("type") == "select_share":
            _chosen_main_share = str(_chart_event.get("symbol", "")).strip().upper()
            if _chosen_main_share in _advanced_smc_share_options and _chosen_main_share != _main_advanced_smc_symbol:
                st.session_state["main_app_advanced_smc_selected_share"] = _chosen_main_share
                st.rerun()
        elif _chart_event.get("type") == "select_timeframe":
            _selected_tf = _chart_timeframe_options.get(str(_chart_event.get("timeframe", "")).upper())
            if _selected_tf and _selected_tf != _main_chart_timeframe:
                st.session_state["main_app_advanced_smc_timeframe"] = _selected_tf
                st.rerun()


_inline_smc_symbol = st.session_state.get("formula_run_smc_symbol")
if _inline_smc_symbol:
    st.divider()
    st.header(f"🧠 {_inline_smc_symbol} — Complete Smart Money Concepts Dashboard")
    st.caption("এই Dashboard একই Main App-এর নিচে দেখানো হচ্ছে; আলাদা Page-এ যাওয়া হবে না।")
    from smc_dashboard_inline import render_inline_smc_dashboard
    with (st.spinner("Complete SMC Analysis চলছে...") if st.session_state.get("individual_complete_loading", False) else nullcontext()):
        render_inline_smc_dashboard(_inline_smc_symbol)
    if st.session_state.get("individual_complete_loading", False):
        _finish_stock_summary_load("individual_complete_loading", "individual_complete_completed", "individual_complete_loaded_at")
        _stock_summary_should_refresh = True
    if st.session_state.get("individual_complete_completed", False):
        _individual_complete_status_slot.success(_stock_summary_loaded_text("individual_complete_completed", "individual_complete_loaded_at"))

    if st.button("✖ Close SMC Dashboard", key="close_inline_smc_dashboard"):
        st.session_state.pop("formula_run_smc_symbol", None)
        st.rerun()

# ============================================================
# COMPLETE SMC ANALYSIS — MAIN APP BOTTOM LAUNCHER
# Uses the existing Complete SMC dashboard renderer and Supabase history.
# ============================================================
st.divider()
st.header("🚀 Complete SMC Analysis")
if "_advanced_smc_share_options" in locals() and _advanced_smc_share_options:
    _complete_default_symbol = (
        _main_advanced_smc_symbol
        if "_main_advanced_smc_symbol" in locals() and _main_advanced_smc_symbol in _advanced_smc_share_options
        else _advanced_smc_share_options[0]
    )
    if "main_app_complete_smc_selected_share" not in st.session_state:
        st.session_state["main_app_complete_smc_selected_share"] = _complete_default_symbol
    _complete_smc_selected_symbol = st.selectbox(
        "Select Share for Complete SMC Analysis",
        options=_advanced_smc_share_options,
        key="main_app_complete_smc_selected_share",
        help="যে Share নির্বাচন করবেন, তার Supabase Historical OHLCV দিয়ে Complete SMC Analysis চলবে।",
    )
    st.caption(
        f"Selected Share: {_complete_smc_selected_symbol} · "
        "Supabase Historical OHLCV দিয়ে একই Complete SMC Analysis চালানো হবে।"
    )
    if st.button(
        "🚀 Complete SMC Analysis",
        type="primary",
        use_container_width=True,
        key="main_app_run_complete_smc_analysis",
    ):
        st.session_state["main_app_complete_smc_run_symbol"] = _complete_smc_selected_symbol
    _complete_smc_symbol = st.session_state.get("main_app_complete_smc_run_symbol")
    if _complete_smc_symbol:
        st.subheader(f"{_complete_smc_symbol} — Complete SMC Analysis")
        from smc_dashboard_inline import render_inline_smc_dashboard
        render_inline_smc_dashboard(_complete_smc_symbol)
        if st.button("✖ Close Complete SMC Analysis", key="main_app_close_complete_smc_analysis"):
            st.session_state.pop("main_app_complete_smc_run_symbol", None)
            st.rerun()
else:
    st.info("Complete SMC Analysis চালানোর জন্য Main App-এর Share List পাওয়া যায়নি।")


# Refresh once after completion so the button label changes to Reload Analysis.
if _stock_summary_should_refresh:
    st.rerun()
