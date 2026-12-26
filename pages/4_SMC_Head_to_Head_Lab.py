import streamlit as st
import pandas as pd
import numpy as np
import json
import traceback
import importlib
import streamlit.components.v1 as components

from traditional_smc_engine import run_traditional_engine
# Reload the backtest module first so Custom SMC cannot retain a stale function reference.
import smc_backtest as smc_backtest_module
smc_backtest_module = importlib.reload(smc_backtest_module)
import custom_smc_engine_v2 as custom_smc_module
custom_smc_module = importlib.reload(custom_smc_module)
run_custom_smc_engine_v2 = custom_smc_module.run_custom_smc_engine_v2
calculate_position_size = custom_smc_module.calculate_position_size
from storage import load_supabase_history, load_r2_history, get_active_share_symbols

st.set_page_config(page_title="SMC Head-to-Head Lab", page_icon="⚖️", layout="wide")
st.title("⚖️ Traditional SMC vs Custom SMC Engine V2")
st.caption("Same DSE share • same daily OHLCV • same date window • independent rule sets")

st.info(
    "এই Lab-এ দুটি আলাদা Engine পাশাপাশি পরীক্ষা করা হবে। Engine A বর্তমানে বিদ্যমান causal Traditional-SMC baseline "
    "(liquidity sweep + BOS/CHoCH + displacement + bearish Order Block reference); Engine B আমাদের অনুমোদিত "
    "Traditional SMC foundation-এর উপর Freshness 3/3 + Strength 2/2 + Time-at-Base 2/2 বাধ্যতামূলক Core 7/7 Gate প্রয়োগ করে। Optional 6 points অতিরিক্ত; Core-এর ঘাটতি পূরণ করতে পারবে না।"
)

@st.cache_data(ttl=300, show_spinner=False)
def load_symbol(symbol):
    # Supabase is the authoritative primary store; B2 is fallback only.
    # Do not merge two potentially conflicting sources or silently overwrite dates.
    errors=[]
    for label,loader in (("Supabase",load_supabase_history),("B2 archive",load_r2_history)):
        try:
            df=loader(symbol)
            if df is not None and not df.empty:
                data=df.copy()
                data["Date"]=pd.to_datetime(data["Date"],errors="coerce",utc=True)
                for col in ["Open","High","Low","Close","Volume"]:
                    data[col]=pd.to_numeric(data[col],errors="coerce")
                return data, [label], errors
        except Exception as exc:
            errors.append(f"{label}: {exc}")
    return pd.DataFrame(columns=["Date","Open","High","Low","Close","Volume"]), [], errors

# Share selector must read only the small registry table.
# Do not query the historical-candle statistics view until the user runs a test.
try:
    symbols = sorted(set(str(s).upper() for s in get_active_share_symbols() if s))
except Exception as exc:
    symbols = []
    st.error(f"DSE share registry load failed: {exc}")

if not symbols:
    st.error(
        "Active DSE share list পাওয়া যায়নি। Supabase-এর share_universe registry "
        "এবং DSE Tradeable Symbol Registry পরীক্ষা করুন।"
    )
    st.stop()

mode = st.radio("পরীক্ষার ধরন", ["একটি শেয়ার", "একাধিক শেয়ার"], horizontal=True)
if mode == "একটি শেয়ার":
    selected = [st.selectbox("DSE Share", symbols)]
else:
    selected = st.multiselect("DSE Shares", symbols, default=symbols[:min(10, len(symbols))])
    st.caption(f"নির্বাচিত শেয়ার: {len(selected)}")

with st.expander("Custom Engine V2 — Position Sizing Calculator", expanded=False):
    rc1, rc2, rc3, rc4 = st.columns(4)
    capital_input = rc1.number_input("Trading Capital (Tk)", min_value=0.0, value=0.0, step=10000.0)
    entry_input = rc2.number_input("Entry Price (Tk)", min_value=0.0, value=0.0, step=0.10)
    stop_input = rc3.number_input("Stop Loss (Tk)", min_value=0.0, value=0.0, step=0.10)
    risk_input = rc4.number_input("Risk per Trade (%)", min_value=0.1, max_value=5.0, value=1.0, step=0.1)
    if capital_input > 0 and entry_input > 0 and stop_input > 0 and entry_input != stop_input:
        sizing = calculate_position_size(capital_input, entry_input, stop_input, risk_input)
        mc1, mc2, mc3 = st.columns(3)
        mc1.metric("Risk Budget", f"Tk {sizing['Risk Budget']:,.2f}")
        mc2.metric("Recommended Quantity", f"{sizing['Recommended Quantity']:,} shares")
        mc3.metric("Actual Stop-Loss Risk", f"Tk {sizing['Actual Stop-Loss Risk']:,.2f}")
        st.caption(f"Position value: Tk {sizing['Estimated Position Value']:,.2f} · Status: {sizing['Status']} · Fees/slippage excluded.")
    else:
        st.caption("Capital, Entry ও Stop Loss দিয়ে হিসাব চালান। Entry ও Stop Loss আলাদা হতে হবে।")

with st.expander("Common test settings", expanded=True):
    a, b, c = st.columns(3)
    pivot_left = a.number_input("Pivot left bars", 2, 10, 3, 1)
    pivot_right = b.number_input("Pivot confirmation bars", 2, 10, 3, 1)
    target_r = c.number_input("Traditional baseline target (R)", 1.0, 5.0, 2.0, 0.25)
    d, e = st.columns(2)
    max_holding = d.number_input("Maximum holding sessions", 5, 90, 30, 5)
    fee = e.number_input("Brokerage + fees per side (%)", 0.0, 2.0, 0.40, 0.05)
    st.caption("একই Pivot, target, holding period, fee ও date window দুই Engine-এ প্রযোজ্য। Custom Engine-এ Traditional execution অপরিবর্তিত; শুধু সংশ্লিষ্ট Demand Zone-এর Core 7/7 Gate অতিরিক্তভাবে বাধ্যতামূলক। Optional 6 ও Episode 18-এর বিস্তারিত Gap formula আলাদা REVIEW_REQUIRED থাকবে।")

st.info(
    "Custom Engine Traditional SMC-এর একই Entry, Stop Loss, Target, Exit ও Trade Management ব্যবহার করে। একমাত্র অতিরিক্ত শর্ত হলো সংশ্লিষ্ট Demand Zone-কে signal candle-এর সময় Core 7/7 পাস করতে হবে। Optional 6 কেবল অতিরিক্ত score; Core Gate-এর বিকল্প নয়।"
)

def fmt(value, suffix=""):
    if value is None or (isinstance(value, float) and not np.isfinite(value)):
        return "—"
    try:
        if pd.isna(value):
            return "—"
    except Exception:
        pass
    return f"{value}{suffix}"

def traditional_metrics(result):
    s = result.get("summary", {})
    return {
        "Trades / Setups": int(s.get("trade_count", 0)),
        "Win Rate": fmt(round(s["win_rate_pct"], 2), "%") if "win_rate_pct" in s else "N/A",
        "Average R:R": fmt(round(s["average_r"], 2)) if "average_r" in s else "N/A",
        "Profit Factor": fmt(round(s["profit_factor"], 2)) if "profit_factor" in s and np.isfinite(s["profit_factor"]) else ("∞" if s.get("profit_factor") == float("inf") else "N/A"),
        "Net Return": fmt(round(s["net_equity_return_pct"], 2), "%") if "net_equity_return_pct" in s else "N/A",
        "Max Drawdown": fmt(round(s["max_drawdown_pct"], 2), "%") if "max_drawdown_pct" in s else "N/A",
    }

def custom_metrics(report):
    z = report.get("zones", pd.DataFrame())
    trades = report.get("trades", pd.DataFrame())
    s = report.get("summary", {}).get("trade_metrics", {})
    demand = int((z["Side"] == "Demand").sum()) if not z.empty and "Side" in z else 0
    supply = int((z["Side"] == "Supply").sum()) if not z.empty and "Side" in z else 0
    diag = report.get("signal_diagnostics", {})
    return {
        "Demand Zones Identified": demand,
        "Supply Zones Identified": supply,
        "Zone Candidates": demand + supply,
        "Core 7/7 Qualified Zones": int(z["Trade Qualified"].eq(True).sum()) if not z.empty and "Trade Qualified" in z else 0,
        "Raw Traditional Setup Signals": int(diag.get("raw_setup_signals", 0)),
        "Signals Passed Core 7/7": int(diag.get("filter_passed_signals", 0)),
        "Signals Rejected by Core 7/7": int(diag.get("filter_rejected_signals", 0)),
        "Filter Status": "ACTIVE" if diag.get("filter_evaluated", False) else "NOT EVALUATED",
        "Optional 6 Score": "REVIEW_REQUIRED — supplementary only",
        "Trades / Setups": int(s.get("trade_count", len(trades))),
        "Trade Metrics": "CALCULATED — Traditional execution + Core 7/7 gate",
        "Win Rate": fmt(round(s["win_rate_pct"], 2), "%") if "win_rate_pct" in s else "N/A — no trades",
        "Average R:R": fmt(round(s["average_r"], 2)) if "average_r" in s else "N/A — no trades",
        "Profit Factor": fmt(round(s["profit_factor"], 2)) if "profit_factor" in s and np.isfinite(s["profit_factor"]) else ("∞" if s.get("profit_factor") == float("inf") else "N/A — no trades"),
        "Net Return": fmt(round(s["net_equity_return_pct"], 2), "%") if "net_equity_return_pct" in s else "N/A — no trades",
        "Max Drawdown": fmt(round(s["max_drawdown_pct"], 2), "%") if "max_drawdown_pct" in s else "N/A — no trades",
    }

if st.button("Run Both Engines on Same Data", type="primary", disabled=not selected):
    summaries, reports = [], {}
    progress = st.progress(0)
    status = st.empty()
    for i, symbol in enumerate(selected):
        status.write(f"একই ডেটায় দুই Engine চালানো হচ্ছে: {symbol} ({i + 1}/{len(selected)})")
        raw, sources, errors = load_symbol(symbol)
        if raw.empty:
            summaries.append({"Symbol": symbol, "Data Rows": 0, "Data Sources": "None", "Status": "NO_DATA"})
            progress.progress((i + 1) / len(selected))
            continue

        # Both engines receive the exact same validated date slice.
        valid = raw.copy()
        valid["Date"] = pd.to_datetime(valid["Date"], utc=True, errors="coerce")
        valid = valid.dropna(subset=["Date"]).sort_values("Date").reset_index(drop=True)  # preserve duplicates for integrity audit
        a_result = run_traditional_engine(
            valid, pivot_left=int(pivot_left), pivot_right=int(pivot_right),
            target_r=float(target_r), max_holding=int(max_holding),
            fee_pct_per_side=float(fee)
        )
        try:
            b_result = run_custom_smc_engine_v2(
                valid, symbol, pivot_left=int(pivot_left), pivot_right=int(pivot_right),
                target_r=float(target_r), max_holding=int(max_holding),
                fee_pct_per_side=float(fee), risk_pct=1.0,
                traditional_result=a_result
            )
        except Exception as exc:
            st.error(f"Custom SMC Engine failed for {symbol}: {type(exc).__name__}: {exc}")
            with st.expander("সম্পূর্ণ Diagnostic Traceback", expanded=True):
                st.code(traceback.format_exc(), language="text")
            st.stop()
        reports[symbol] = {
            "traditional": a_result,
            "custom": b_result,
            "sources": sources,
            "load_errors": errors,
            "rows": len(valid),
        }
        am = traditional_metrics(a_result)
        bm = custom_metrics(b_result)
        z = b_result.get("zones", pd.DataFrame())
        sm = b_result.get("summary", {})
        trades = a_result.get("trades", pd.DataFrame())
        summaries.append({
            "Symbol": symbol,
            "Data Rows": len(valid),
            "First Date": str(valid["Date"].iloc[0].date()),
            "Last Date": str(valid["Date"].iloc[-1].date()),
            "Traditional Trades": am["Trades / Setups"],
            "Traditional Win Rate": am["Win Rate"],
            "Traditional Avg R": am["Average R:R"],
            "Traditional PF": am["Profit Factor"],
            "Traditional Net Return": am["Net Return"],
            "Traditional Max DD": am["Max Drawdown"],
            "Traditional Demand Zones": int((a_result.get("zones", pd.DataFrame()).get("Side", pd.Series(dtype=str)) == "Demand").sum()),
            "Traditional Supply Zones": int((a_result.get("zones", pd.DataFrame()).get("Side", pd.Series(dtype=str)) == "Supply").sum()),
            "Custom Demand Zones": bm["Demand Zones Identified"],
            "Custom Supply Zones": bm["Supply Zones Identified"],
            "Core 7/7 Qualified Zones": bm["Core 7/7 Qualified Zones"],
            "Raw Traditional Setup Signals": bm["Raw Traditional Setup Signals"],
            "Signals Passed Core 7/7": bm["Signals Passed Core 7/7"],
            "Signals Rejected by Core 7/7": bm["Signals Rejected by Core 7/7"],
            "Core 7/7 Filter Status": bm["Filter Status"],
            "Optional 6 Score": "REVIEW_REQUIRED",
            "Custom Trades": bm["Trades / Setups"],
            "Custom Win Rate": bm["Win Rate"],
            "Custom Avg R": bm["Average R:R"],
            "Custom PF": bm["Profit Factor"],
            "Custom Net Return": bm["Net Return"],
            "Custom Max DD": bm["Max Drawdown"],
            "Data Sources": " + ".join(sources) or "None",
            "Status": "SAME TRADITIONAL ZONES + CUSTOM CORE 7/7 FILTER + SAME EXECUTION",
        })
        progress.progress((i + 1) / len(selected))

    st.session_state["smc_h2h_reports"] = reports
    st.session_state["smc_h2h_summary"] = pd.DataFrame(summaries)
    status.success("দুই Engine একই নির্বাচিত শেয়ারগুলোর ডেটায় চালানো হয়েছে।")

summary = st.session_state.get("smc_h2h_summary")
reports = st.session_state.get("smc_h2h_reports", {})
if isinstance(summary, pd.DataFrame) and not summary.empty:
    # Aggregate scorecard; unknown composite points and zone outcomes are not fabricated.
    a_trade_frames=[r["traditional"].get("trades",pd.DataFrame()) for r in reports.values()]
    a_trades=pd.concat([t for t in a_trade_frames if t is not None and not t.empty],ignore_index=True) if any(t is not None and not t.empty for t in a_trade_frames) else pd.DataFrame()
    a_net=pd.to_numeric(a_trades.get("Net Return %",pd.Series(dtype=float)),errors="coerce")
    a_r=pd.to_numeric(a_trades.get("R Multiple",pd.Series(dtype=float)),errors="coerce")
    a_wins=int((a_net>0).sum()) if not a_trades.empty else 0
    a_losses=abs(float(a_r[a_r<=0].sum())) if not a_trades.empty else 0.0
    b_zone_frames=[r["custom"].get("zones",pd.DataFrame()) for r in reports.values()]
    b_zones=pd.concat([z for z in b_zone_frames if z is not None and not z.empty],ignore_index=True) if any(z is not None and not z.empty for z in b_zone_frames) else pd.DataFrame()
    b_demand=int((b_zones["Side"]=="Demand").sum()) if not b_zones.empty else 0
    b_supply=int((b_zones["Side"]=="Supply").sum()) if not b_zones.empty else 0
    b_trade_frames=[r["custom"].get("trades",pd.DataFrame()) for r in reports.values()]
    b_trades=pd.concat([t for t in b_trade_frames if t is not None and not t.empty],ignore_index=True) if any(t is not None and not t.empty for t in b_trade_frames) else pd.DataFrame()
    b_net=pd.to_numeric(b_trades.get("Net Return %",pd.Series(dtype=float)),errors="coerce")
    b_r=pd.to_numeric(b_trades.get("R Multiple",pd.Series(dtype=float)),errors="coerce")
    b_wins=int((b_net>0).sum()) if not b_trades.empty else 0
    b_losses=abs(float(b_r[b_r<=0].sum())) if not b_trades.empty else 0.0
    scoreboard=pd.DataFrame([
      {"Metric":"Zone Source / Qualification","Traditional SMC":"Traditional zone detection","Our Custom SMC":"Same zones; mandatory Core 7/7 filter"},
      {"Metric":"Demand Zones Identified","Traditional SMC":b_demand,"Our Custom SMC":b_demand},
      {"Metric":"Supply Zones Identified","Traditional SMC":b_supply,"Our Custom SMC":b_supply},
      {"Metric":"Successful Zones","Traditional SMC":"REVIEW_REQUIRED — outcome definition unavailable","Our Custom SMC":"REVIEW_REQUIRED — outcome definition unavailable"},
      {"Metric":"Zone Accuracy","Traditional SMC":"REVIEW_REQUIRED","Our Custom SMC":"REVIEW_REQUIRED"},
      {"Metric":"Core 7/7 Qualified Zones","Traditional SMC":"N/A — separate scoring model","Our Custom SMC":int(len(b_zones[b_zones.get("Trade Qualified",pd.Series(dtype=bool)).eq(True)])) if not b_zones.empty else 0},
      {"Metric":"Total Trades","Traditional SMC":len(a_trades),"Our Custom SMC":len(b_trades)},
      {"Metric":"Winning Trades","Traditional SMC":a_wins if not a_trades.empty else 0,"Our Custom SMC":b_wins},
      {"Metric":"Win Rate","Traditional SMC":round(a_wins/len(a_trades)*100,2) if not a_trades.empty else "N/A","Our Custom SMC":round(b_wins/len(b_trades)*100,2) if not b_trades.empty else "N/A"},
      {"Metric":"Average Risk:Reward (R)","Traditional SMC":round(float(a_r.mean()),2) if not a_r.empty else "N/A","Our Custom SMC":round(float(b_r.mean()),2) if not b_r.empty else "N/A"},
      {"Metric":"Profit Factor","Traditional SMC":round(float(a_r[a_r>0].sum()/a_losses),2) if a_losses>0 else ("∞" if not a_r.empty and a_r.gt(0).any() else "N/A"),"Our Custom SMC":round(float(b_r[b_r>0].sum()/b_losses),2) if b_losses>0 else ("∞" if not b_r.empty and b_r.gt(0).any() else "N/A")},
      {"Metric":"Net Profit (%)","Traditional SMC":round(float(a_net.sum()),2) if not a_net.empty else "N/A","Our Custom SMC":round(float(b_net.sum()),2) if not b_net.empty else "N/A"},
      {"Metric":"Maximum Drawdown (%)","Traditional SMC":round(float(pd.to_numeric(a_trades.get("Drawdown %",pd.Series(dtype=float)),errors="coerce").min()),2) if not a_trades.empty else "N/A","Our Custom SMC":round(float(pd.to_numeric(b_trades.get("Drawdown %",pd.Series(dtype=float)),errors="coerce").min()),2) if not b_trades.empty else "N/A"},
    ])
    st.subheader("Main Performance Scoreboard — Traditional vs Custom")
    # Keep mixed numeric/text scoreboard values readable while giving Arrow one stable dtype.
    scoreboard_display = scoreboard.astype("string").fillna("—")
    st.dataframe(scoreboard_display,use_container_width=True,hide_index=True)

    # Copy the complete scoreboard as tab-separated text for easy pasting into
    # spreadsheets, documents, or messages.
    scoreboard_clipboard_text = scoreboard.to_csv(index=False, sep="\t")
    clipboard_html = f"""
    <div style="font-family: sans-serif; padding: 2px 0;">
      <button id="copy-scoreboard"
        style="padding: 8px 14px; border: 1px solid #888; border-radius: 6px;
               background: transparent; color: inherit; cursor: pointer; font-size: 14px;">
        📋 Copy Main Performance Scoreboard
      </button>
      <span id="copy-status" style="margin-left: 10px; font-size: 13px;"></span>
    </div>
    <script>
      const copyText = {json.dumps(scoreboard_clipboard_text)};
      const button = document.getElementById("copy-scoreboard");
      const status = document.getElementById("copy-status");
      button.addEventListener("click", async () => {{
        try {{
          await navigator.clipboard.writeText(copyText);
          status.textContent = "Copied!";
        }} catch (err) {{
          const area = document.createElement("textarea");
          area.value = copyText;
          area.style.position = "fixed";
          area.style.opacity = "0";
          document.body.appendChild(area);
          area.select();
          const copied = document.execCommand("copy");
          area.remove();
          status.textContent = copied ? "Copied!" : "Copy blocked by browser";
        }}
      }});
    </script>
    """
    components.html(clipboard_html, height=48)
    st.caption("Core 7/7 হলো বাধ্যতামূলক Zone Qualification Gate। Gate পাস করার পর Entry/SL/Target/Exit Traditional SMC baseline থেকে একইভাবে নেওয়া হয়। Optional 6 কেবল অতিরিক্ত মূল্যায়ন; Gate-এর ঘাটতি পূরণ করে না।")

    st.subheader("Share-by-Share Comparison")
    st.dataframe(summary, use_container_width=True, hide_index=True)
    st.download_button("Download Main Comparison CSV", summary.to_csv(index=False).encode("utf-8"), "smc_head_to_head_summary.csv", "text/csv")

    st.subheader("Detailed Engine Results")
    for symbol, report in reports.items():
        with st.expander(f"{symbol} — দুই Engine-এর বিস্তারিত ফলাফল", expanded=(len(reports) == 1)):
            left_col, right_col = st.columns(2)
            a_result = report["traditional"]
            b_result = report["custom"]
            a_summary = a_result.get("summary", {})
            b_summary = b_result.get("summary", {})
            zones = b_result.get("zones", pd.DataFrame())
            trades = a_result.get("trades", pd.DataFrame())

            with left_col:
                st.markdown("### Engine A — Traditional SMC")
                st.caption("Causal long-only baseline: sweep + BOS/CHoCH + displacement + bearish OB stop reference.")
                cards = st.columns(3)
                for card, label, key in zip(cards, ["Trades", "Win Rate", "Average R"], ["trade_count", "win_rate_pct", "average_r"]):
                    value = a_summary.get(key)
                    card.metric(label, fmt(round(value, 2) if isinstance(value, (float, int)) else value, "%" if key == "win_rate_pct" and value is not None else ""))
                st.write({
                    "Profit Factor": fmt(round(a_summary["profit_factor"], 2)) if "profit_factor" in a_summary and np.isfinite(a_summary["profit_factor"]) else "N/A",
                    "Net Return %": fmt(round(a_summary["net_equity_return_pct"], 2)) if "net_equity_return_pct" in a_summary else "N/A",
                    "Max Drawdown %": fmt(round(a_summary["max_drawdown_pct"], 2)) if "max_drawdown_pct" in a_summary else "N/A",
                })
                if not trades.empty:
                    st.markdown("**Traditional SMC Trade Log**")
                    st.dataframe(trades, use_container_width=True, hide_index=True)
                    st.download_button(f"{symbol} Traditional Trades CSV", trades.to_csv(index=False).encode("utf-8"), f"{symbol}_traditional_smc_trades.csv", "text/csv", key=f"trad_{symbol}")

            with right_col:
                st.markdown("### Engine B — Custom SMC Engine V2")
                st.caption("Traditional SMC-এর একই Entry/SL/Target/Exit + সংশ্লিষ্ট Demand Zone-এ বাধ্যতামূলক Core 7/7 gate।")
                demand = int((zones["Side"] == "Demand").sum()) if not zones.empty else 0
                supply = int((zones["Side"] == "Supply").sum()) if not zones.empty else 0
                cards = st.columns(3)
                cards[0].metric("Demand Zones", demand)
                cards[1].metric("Supply Zones", supply)
                cards[2].metric("7/7 Qualified Zones", len(b_result.get("qualified_zones", pd.DataFrame())))
                diag = b_result.get("signal_diagnostics", {})
                st.markdown("**Core 7/7 Filter Diagnostics**")
                st.caption("Historical signal-এর Core 7/7 স্কোর প্রতিটি Signal Date পর্যন্ত পাওয়া Candle দিয়েই হিসাব করা হয়। পরবর্তী দিনের Test আগের Signal-এর Qualification পরিবর্তন করে না। নিচের Zone table-এর Latest Status আলাদা—এটি সর্বশেষ Candle পর্যন্ত অবস্থা।")
                historical_audit = b_result.get("historical_signal_audit", pd.DataFrame())
                if not historical_audit.empty:
                    st.markdown("**Historical Signal-Time Core 7/7 Audit**")
                    st.dataframe(historical_audit, use_container_width=True, hide_index=True)
                    st.download_button(f"{symbol} Historical Signal-Time Core 7-7 Audit CSV", historical_audit.to_csv(index=False).encode("utf-8"), f"{symbol}_historical_core7_signal_audit.csv", "text/csv", key=f"historical_core7_audit_{symbol}")
                else:
                    st.info("এই Sample-এ কোনো Raw Traditional Setup Signal তৈরি হয়নি, তাই Historical Signal-Time Audit নেই।")
                st.write({
                    "Filter Status": "ACTIVE" if diag.get("filter_evaluated", False) else "NOT EVALUATED",
                    "Traditional raw setup signals before filter": diag.get("raw_setup_signals", 0),
                    "Signals passed Core 7/7": diag.get("filter_passed_signals", 0),
                    "Signals rejected by Core 7/7": diag.get("filter_rejected_signals", 0),
                    "Latest-candle 7/7 Qualified Zones": len(b_result.get("qualified_zones", pd.DataFrame())),
                    "Historical signal-time 7/7 passed": int((historical_audit.get("Historical Core 7/7 Result", pd.Series(dtype=str)) == "PASSED").sum()) if not historical_audit.empty else 0,
                    "Historical signal-time 7/7 rejected": int((historical_audit.get("Historical Core 7/7 Result", pd.Series(dtype=str)) == "REJECTED").sum()) if not historical_audit.empty else 0,
                    "Filter rule": "Freshness 3/3 + Strength 2/2 + Time at Base 2/2",
                })
                st.write({
                    "Win Rate": bm["Win Rate"],
                    "Average Risk:Reward": bm["Average R:R"],
                    "Profit Factor": bm["Profit Factor"],
                    "Net Return": bm["Net Return"],
                    "Maximum Drawdown": bm["Max Drawdown"],
                    "Core 7/7 Gate": "MANDATORY — Freshness 3/3 + Strength 2/2 + Time-at-Base 2/2",
                    "Qualified Zones": len(b_result.get("qualified_zones", pd.DataFrame())),
                    "Custom Trades": len(b_result.get("trades", pd.DataFrame())),
                    "Rule Status": b_result.get("engine", {}).get("trade_metrics_status", "REVIEW_REQUIRED"),
                    "Optional 6": b_result.get("engine", {}).get("optional_score_status", "REVIEW_REQUIRED"),
                })
                if not b_result.get("trades", pd.DataFrame()).empty:
                    st.markdown("**Custom SMC V2 Trade Log — Traditional execution filtered by Core 7/7**")
                    st.dataframe(b_result["trades"], use_container_width=True, hide_index=True)
                    st.download_button(f"{symbol} Custom SMC Trades CSV", b_result["trades"].to_csv(index=False).encode("utf-8"), f"{symbol}_custom_smc_v2_trades.csv", "text/csv", key=f"custom_trades_{symbol}")
                if not zones.empty:
                    st.markdown("**Custom Demand / Supply Zone Evidence + Core 7/7 Scores**")
                    st.dataframe(zones, use_container_width=True, hide_index=True)
                    st.download_button(f"{symbol} Custom Zone Evidence CSV", zones.to_csv(index=False).encode("utf-8"), f"{symbol}_custom_zone_evidence.csv", "text/csv", key=f"zone_{symbol}")
                if not b_result.get("structure", pd.DataFrame()).empty:
                    st.markdown("**BOS / CHoCH Diagnostic Evidence**")
                    st.dataframe(b_result["structure"], use_container_width=True, hide_index=True)
                if not b_result.get("fvg", pd.DataFrame()).empty:
                    st.markdown("**FVG Diagnostic Evidence**")
                    st.dataframe(b_result["fvg"], use_container_width=True, hide_index=True)
                if not b_result.get("liquidity", pd.DataFrame()).empty:
                    st.markdown("**EQH / EQL Liquidity Pools (experimental tolerance)**")
                    st.dataframe(b_result["liquidity"],use_container_width=True,hide_index=True)
                if not b_result.get("order_blocks", pd.DataFrame()).empty:
                    st.markdown("**Order Block Diagnostics**")
                    st.dataframe(b_result["order_blocks"],use_container_width=True,hide_index=True)
                st.markdown("**Premium / Discount Context (latest completed candle)**")
                st.write(b_result.get("premium_discount",{}))

            st.divider()
            st.markdown("### Zone, Entry and Outcome Reports")
            demand_zones=zones[zones["Side"]=="Demand"].copy() if not zones.empty and "Side" in zones else pd.DataFrame()
            supply_zones=zones[zones["Side"]=="Supply"].copy() if not zones.empty and "Side" in zones else pd.DataFrame()
            st.markdown("**1. Demand Zone Detection Report**")
            if not demand_zones.empty: st.dataframe(demand_zones,use_container_width=True,hide_index=True)
            else: st.info("No Demand Zone candidate detected.")
            st.markdown("**2. Supply Zone Detection Report**")
            if not supply_zones.empty: st.dataframe(supply_zones,use_container_width=True,hide_index=True)
            else: st.info("No Supply Zone candidate detected.")
            st.markdown("**3. Successful vs Failed Zone Report**")
            st.caption("Zone success/failure requires an approved outcome and invalidation definition. Current evidence is shown without inventing a success label.")
            if not zones.empty:
                outcome_cols=[col for col in ["Side","Pattern","Base Start","Leg-out Date","Proximal","Distal","Price Achievement","First Retest","Completed Test Date","Freshness Status","Freshness Score","Strength Score","Time at Base Score","Core Score","Core 7/7 Status","Trade Qualified","Rule Status"] if col in zones]
                st.dataframe(zones[outcome_cols],use_container_width=True,hide_index=True)
            else: st.info("No zone candidates.")
            st.markdown("**4. Entry & Stop Loss Comparison**")
            st.info("Custom SMC V2: Core 7/7 পাস করা Demand Zone-সংশ্লিষ্ট Traditional signal-গুলো একই baseline Entry ও Stop Loss নিয়মে ট্রেড হবে। Custom Engine আলাদা কোনো tick buffer বা নতুন Entry rule যোগ করে না।")
            st.markdown("**5. Risk-to-Reward Comparison**")
            st.info("Custom SMC V2: Target, Exit, holding period ও trade management Traditional baseline থেকে অপরিবর্তিতভাবে নেওয়া হয়। Position sizing calculator আলাদা সহায়ক হিসাব; এটি backtest execution বদলায় না।")
            st.markdown("**6. Trade-by-Trade Backtest**")
            if not trades.empty: st.dataframe(trades,use_container_width=True,hide_index=True)
            else: st.info("Traditional SMC: no qualifying trades in this sample.")
            st.markdown("**7. Monthly Performance**")
            if not trades.empty:
                monthly=trades.copy()
                monthly["Entry Date"]=pd.to_datetime(monthly["Entry Date"],errors="coerce",utc=True)
                monthly=monthly.dropna(subset=["Entry Date"]).assign(Month=lambda d:d["Entry Date"].dt.strftime("%Y-%m"))
                monthly_report=monthly.groupby("Month",as_index=False).agg(Trades=("R Multiple","count"),Net_Return_Pct=("Net Return %","sum"),Average_R=("R Multiple","mean"),Winning_Trades=("Net Return %",lambda s:int((pd.to_numeric(s,errors="coerce")>0).sum())))
                st.dataframe(monthly_report,use_container_width=True,hide_index=True)
            else: st.info("Monthly performance: Insufficient Data — no trades.")
            st.markdown("**8. Drawdown & Net Profit Report**")
            if not trades.empty:
                draw_cols=[col for col in ["Entry Date","Exit Date","Net Return %","R Multiple","Equity After Trade","Drawdown %","Exit Reason"] if col in trades]
                st.dataframe(trades[draw_cols],use_container_width=True,hide_index=True)
            else: st.info("Drawdown / net profit: Insufficient Data — no trades.")

            st.divider()
            st.markdown("**Data Quality & Source Audit**")
            st.write({
                "Rows used by both engines": report["rows"],
                "Sources": report["sources"],
                "Custom data quality": b_result.get("data_quality", {}),
                "Load errors": report["load_errors"],
            })

    st.caption("Comparison integrity: একই source rows/date range দুই Engine-এ ব্যবহৃত। Custom Engine-এর Trade Metrics হলো Traditional baseline execution-এর উপর Demand Zone Core 7/7 filter প্রয়োগের ফল। Optional 6 ও বিস্তারিত Gap formula আলাদা REVIEW_REQUIRED; এগুলো Core 7/7 বা inherited trade execution-এর বিকল্প নয়। Traditional baseline একটি deterministic long-only proxy, সব discretionary SMC পদ্ধতির প্রতিনিধিত্ব নয়।")
else:
    st.info("প্রথমে শেয়ার নির্বাচন করে ‘Run Both Engines on Same Data’ চাপুন।")

