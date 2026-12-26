import streamlit as st
import pandas as pd

from rule_validation_engine import run_rule_validation, ENGINE_VERSION, RULESET_VERSION
from storage import load_supabase_history, load_r2_history, get_symbols_with_history

st.set_page_config(page_title="Rule Validation Lab", page_icon="🧭", layout="wide")
st.title("🧭 SMC Rule Validation Lab")
st.caption(f"Research-only engine {ENGINE_VERSION} | {RULESET_VERSION} | Daily OHLCV")

st.warning("এই পেজটি Rule Validation / Evidence Dashboard। অসম্পূর্ণ Entry, Exit, Time-at-Base, invalidation বা threshold অনুমান করে Win Rate / Profit Factor তৈরি করে না। এখানে দেখানো Zone হলো candidate, Trade Qualified signal নয়।")

@st.cache_data(ttl=300, show_spinner=False)
def load_symbol(symbol):
    frames=[]; sources=[]; errors=[]
    for label, loader in (("Supabase",load_supabase_history),("B2 archive",load_r2_history)):
        try:
            d=loader(symbol)
            if d is not None and not d.empty:
                frames.append(d); sources.append(label)
        except Exception as exc:
            errors.append(f"{label}: {exc}")
    if not frames:
        return pd.DataFrame(columns=["Date","Open","High","Low","Close","Volume"]),sources,errors
    merged=pd.concat(frames,ignore_index=True)
    merged["Date"]=pd.to_datetime(merged["Date"],errors="coerce",utc=True)
    merged=merged.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date",keep="last").reset_index(drop=True)
    return merged,sources,errors

try:
    symbols=sorted(set(str(s).upper() for s in get_symbols_with_history()))
except Exception as exc:
    symbols=[]
    st.error(f"Share universe load failed: {exc}")

mode=st.radio("পরীক্ষার ধরন",["একটি শেয়ার","একাধিক শেয়ার"],horizontal=True)
if not symbols:
    st.error("Supabase থেকে history-সহ share list পাওয়া যায়নি। Supabase connection ও symbol table পরীক্ষা করুন।")
    st.stop()

if mode=="একটি শেয়ার":
    default=st.session_state.get("selected_symbol",symbols[0])
    idx=symbols.index(default) if default in symbols else 0
    symbol=st.selectbox("DSE Share",symbols,index=idx)
    selected=[symbol]
else:
    selected=st.multiselect("DSE Shares",symbols,default=symbols[:min(10,len(symbols))])
    st.caption(f"নির্বাচিত শেয়ার: {len(selected)}")

with st.expander("Market Structure diagnostic settings",expanded=False):
    a,b=st.columns(2)
    left=a.number_input("Swing left bars (diagnostic)",2,10,3,1)
    right=b.number_input("Swing right confirmation bars (diagnostic)",2,10,3,1)
    st.caption("এই pivot parameters Standard SMC-এর exploratory implementation settings; user-approved fixed thresholds নয়। ফলাফল research-only।")

if st.button("Run Rule Validation",type="primary",disabled=not selected):
    rows=[]; reports={}
    progress=st.progress(0); status=st.empty()
    for i,sym in enumerate(selected):
        status.write(f"Loading {sym} — {i+1}/{len(selected)}")
        raw,sources,errors=load_symbol(sym)
        report=run_rule_validation(raw,sym,left,right)
        report["sources"]=sources; report["load_errors"]=errors
        reports[sym]=report
        q=report["data_quality"]; sm=report["summary"]
        rows.append({"Symbol":sym,"Candles":q["valid_rows"],"Invalid Rows":q["invalid_rows"],"Sources":" + ".join(sources) or "None","Demand Candidates":sm.get("demand_candidates",0),"Supply Candidates":sm.get("supply_candidates",0),"BOS/CHoCH":sm.get("structure_events",0),"FVG":sm.get("fvg_events",0),"Status":sm.get("status","INSUFFICIENT_DATA")})
        progress.progress((i+1)/len(selected))
    st.session_state["rule_validation_reports"]=reports
    st.session_state["rule_validation_summary"]=pd.DataFrame(rows)
    status.success("Validation run completed.")

summary=st.session_state.get("rule_validation_summary")
reports=st.session_state.get("rule_validation_reports",{})
if isinstance(summary,pd.DataFrame) and not summary.empty:
    st.subheader("Batch Summary")
    st.dataframe(summary,use_container_width=True,hide_index=True)
    st.download_button("Download batch CSV",summary.to_csv(index=False).encode("utf-8"),"rule_validation_batch.csv","text/csv")
    if mode=="একটি শেয়ার":
        selected_symbol=selected[0]
        report=reports.get(selected_symbol)
        if report:
            q=report["data_quality"]; sm=report["summary"]
            st.divider(); st.subheader(f"{selected_symbol} — Evidence Report")
            c=st.columns(4)
            c[0].metric("Valid Daily Candles",f'{q["valid_rows"]:,}')
            c[1].metric("Demand Candidates",sm.get("demand_candidates",0))
            c[2].metric("Supply Candidates",sm.get("supply_candidates",0))
            c[3].metric("Structure Events",sm.get("structure_events",0))
            st.write("**Data Quality**")
            st.write({"status":q["status"],"invalid_rows":q["invalid_rows"],"duplicate_dates":q["duplicate_dates"],"sources":report.get("sources"),"warnings":q["warnings"],"load_errors":report.get("load_errors")})
            if not report["zones"].empty:
                st.write("**Demand / Supply Zone Candidates**")
                st.dataframe(report["zones"],use_container_width=True,hide_index=True)
                st.download_button("Download zone evidence CSV",report["zones"].to_csv(index=False).encode("utf-8"),f"{selected_symbol}_zone_evidence.csv","text/csv")
            else:
                st.info("এই ডেটায় বর্তমান exploratory criteria-তে কোনো zone candidate পাওয়া যায়নি।")
            if not report["structure"].empty:
                st.write("**BOS / CHoCH Evidence**")
                st.dataframe(report["structure"],use_container_width=True,hide_index=True)
            if not report["fvg"].empty:
                st.write("**FVG Evidence**")
                st.dataframe(report["fvg"],use_container_width=True,hide_index=True)
            st.info(sm.get("trade_metrics","Trade metrics unavailable."))
