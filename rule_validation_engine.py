"""Research-only Rule Validation Engine for DSE daily OHLCV.

This module reports observable SMC / project-rule evidence. It deliberately does
not turn incomplete rules into trade signals or fabricate backtest outcomes.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

COLS = ["Date", "Open", "High", "Low", "Close", "Volume"]
ENGINE_VERSION = "RV-1.0.0"
RULESET_VERSION = "Demand mirror + Supply mirror v1.0 + Standard SMC diagnostics"

def validate_ohlcv(data):
    if data is None or not isinstance(data, pd.DataFrame) or data.empty:
        return pd.DataFrame(columns=COLS), {"status":"INSUFFICIENT_DATA","rows_in":0,"valid_rows":0,"invalid_rows":0,"duplicate_dates":0,"warnings":["No OHLCV data loaded."]}
    missing=[c for c in COLS if c not in data.columns]
    if missing:
        return pd.DataFrame(columns=COLS), {"status":"INSUFFICIENT_DATA","rows_in":len(data),"valid_rows":0,"invalid_rows":len(data),"duplicate_dates":0,"warnings":[f"Missing columns: {', '.join(missing)}"]}
    x=data[COLS].copy()
    x["Date"]=pd.to_datetime(x["Date"],errors="coerce",utc=True)
    for c in COLS[1:]: x[c]=pd.to_numeric(x[c],errors="coerce")
    duplicate_dates=int(x.duplicated("Date",keep="last").sum())
    valid_date=x["Date"].notna()
    valid_num=x[COLS[1:]].notna().all(axis=1)
    positive=x[["Open","High","Low","Close"]].gt(0).all(axis=1)
    valid_vol=x["Volume"].ge(0)
    envelope=x["High"].ge(x[["Open","Low","Close"]].max(axis=1)) & x["Low"].le(x[["Open","High","Close"]].min(axis=1))
    mask=valid_date & valid_num & positive & valid_vol & envelope
    invalid=int((~mask).sum())
    clean=x.loc[mask].sort_values("Date").drop_duplicates("Date",keep="last").reset_index(drop=True)
    warnings=[]
    if invalid: warnings.append(f"{invalid} invalid OHLCV rows excluded from analysis; source records were not modified.")
    if duplicate_dates: warnings.append(f"{duplicate_dates} duplicate-date rows found; latest row retained for analysis.")
    if len(clean)<60: warnings.append("Fewer than 60 valid daily candles; structural evidence may be insufficient.")
    return clean, {"status":"PASS" if len(clean)>=60 and invalid==0 else ("WARNING" if len(clean)>=20 else "INSUFFICIENT_DATA"),"rows_in":len(data),"valid_rows":len(clean),"invalid_rows":invalid,"duplicate_dates":duplicate_dates,"warnings":warnings}

def _pivots(x,left=3,right=3):
    n=len(x); hi=np.full(n,np.nan); lo=np.full(n,np.nan)
    last_hi=last_lo=np.nan; hi_idx=lo_idx=None
    for i in range(n):
        p=i-right
        if p>=left:
            hs=x.High.iloc[p-left:p+right+1]; ls=x.Low.iloc[p-left:p+right+1]
            if x.High.iloc[p]==hs.max() and (hs==x.High.iloc[p]).sum()==1: last_hi=float(x.High.iloc[p]); hi_idx=p
            if x.Low.iloc[p]==ls.min() and (ls==x.Low.iloc[p]).sum()==1: last_lo=float(x.Low.iloc[p]); lo_idx=p
        hi[i]=last_hi; lo[i]=last_lo
    return hi,lo

def _smc_diagnostics(x,left=3,right=3):
    if len(x)<left+right+5: return pd.DataFrame()
    sh,sl=_pivots(x,left,right); trend=0; events=[]; used_hi=None; used_lo=None
    for i,row in x.iterrows():
        bos_up=np.isfinite(sh[i]) and row.Close>sh[i] and (used_hi is None or used_hi!=sh[i])
        bos_dn=np.isfinite(sl[i]) and row.Close<sl[i] and (used_lo is None or used_lo!=sl[i])
        if bos_up:
            kind="CHoCH" if trend<0 else "BOS"
            events.append({"Date":row.Date,"Event":kind,"Direction":"Bullish","Level":sh[i],"Close":row.Close,"Rule":"SMC-MS-01"})
            used_hi=sh[i]; trend=1
        if bos_dn:
            kind="CHoCH" if trend>0 else "BOS"
            events.append({"Date":row.Date,"Event":kind,"Direction":"Bearish","Level":sl[i],"Close":row.Close,"Rule":"SMC-MS-01"})
            used_lo=sl[i]; trend=-1
    return pd.DataFrame(events)

def _find_zones(x, side):
    zones=[]
    # A base candle uses the approved combined-wick > real-body condition.
    body=(x.Close-x.Open).abs(); upper=x.High-x[["Open","Close"]].max(axis=1); lower=x[["Open","Close"]].min(axis=1)-x.Low
    base=(upper+lower)>body
    # Expand each seed run using approved BC-C17: an adjacent candle wholly
    # inside the existing base-group price envelope is included even when its
    # combined wick is not greater than its body. No candle outside the envelope
    # is admitted. This is a local structural rule, not a look-ahead signal.
    starts=np.where(base & ~base.shift(1,fill_value=False))[0]
    runs=[]
    for seed in starts:
        if any(a <= seed <= b for a,b in runs): continue
        start=end=int(seed)
        while end+1<len(x) and bool(base.iloc[end+1]): end+=1
        changed=True
        while changed:
            changed=False
            env_hi=float(x.High.iloc[start:end+1].max())
            env_lo=float(x.Low.iloc[start:end+1].min())
            if start>0 and float(x.Low.iloc[start-1])>=env_lo and float(x.High.iloc[start-1])<=env_hi:
                start-=1; changed=True
            env_hi=float(x.High.iloc[start:end+1].max())
            env_lo=float(x.Low.iloc[start:end+1].min())
            if end+1<len(x) and float(x.Low.iloc[end+1])>=env_lo and float(x.High.iloc[end+1])<=env_hi:
                end+=1; changed=True
        runs.append((start,end))
    for start,end in runs:
        if start==0 or end>=len(x)-1: continue
        pre=x.iloc[start-1]; post=x.iloc[end+1]
        legin_up=pre.Close>pre.Open; legin_dn=pre.Close<pre.Open
        body_post=abs(float(post.Close-post.Open)); rng_post=float(post.High-post.Low)
        exciting=(rng_post>0 and body_post/rng_post>0.5)
        if side=="Demand":
            valid=(legin_dn or legin_up) and post.Close>post.Open and exciting
            if not valid: continue
            pl=float(x.loc[start:end,["Open","Close"]].max(axis=1).max())
            dl=float(x.Low.iloc[start:end+1].min())
            pattern="DBR" if legin_dn else "RBR"
            # First leg-out measurement runs until first later PL touch (inclusive).
            retest=None; end_measure=len(x)-1
            for j in range(end+2,len(x)):
                if x.Low.iloc[j]<=pl<=x.High.iloc[j]:
                    retest=j; end_measure=j-1; break
            ach=max(0.0,float(x.High.iloc[end+1:end_measure+1].max()-pl)) if end_measure>=end+1 else np.nan
            test_event=None
            if retest is not None:
                for k in range(retest,len(x)):
                    if x.Close.iloc[k]>pl:
                        test_event=k; break
            zones.append({"Side":side,"Pattern":pattern,"Base Start":x.Date.iloc[start],"Base End":x.Date.iloc[end],"Leg-out Date":post.Date,"Proximal":pl,"Distal":dl,"Base Candles":end-start+1,"Price Achievement":ach,"First Retest":x.Date.iloc[retest] if retest is not None else pd.NaT,"Completed Test Date":x.Date.iloc[test_event] if test_event is not None else pd.NaT,"Rule Status":"CANDIDATE — REVIEW_REQUIRED","Rule IDs":"DZ-C01,C02,C04,C07 / BC-C05,EC-C01"})
        else:
            valid=(legin_up or legin_dn) and post.Close<post.Open and exciting
            if not valid: continue
            pl=float(x.loc[start:end,["Open","Close"]].min(axis=1).min())
            dl=float(x.High.iloc[start:end+1].max())
            pattern="RBD" if legin_up else "DBD"
            retest=None; end_measure=len(x)-1
            for j in range(end+2,len(x)):
                if x.Low.iloc[j]<=pl<=x.High.iloc[j]:
                    retest=j; end_measure=j-1; break
            ach=max(0.0,float(pl-x.Low.iloc[end+1:end_measure+1].min())) if end_measure>=end+1 else np.nan
            test_event=None
            if retest is not None:
                for k in range(retest,len(x)):
                    if x.Close.iloc[k]<pl:
                        test_event=k; break
            zones.append({"Side":side,"Pattern":pattern,"Base Start":x.Date.iloc[start],"Base End":x.Date.iloc[end],"Leg-out Date":post.Date,"Proximal":pl,"Distal":dl,"Base Candles":end-start+1,"Price Achievement":ach,"First Retest":x.Date.iloc[retest] if retest is not None else pd.NaT,"Completed Test Date":x.Date.iloc[test_event] if test_event is not None else pd.NaT,"Rule Status":"CANDIDATE — REVIEW_REQUIRED","Rule IDs":"SZ-C01,C02,C04,C07 / BC-C05,EC-C01"})
    return zones

def _fvg_events(x):
    out=[]
    for i in range(2,len(x)):
        if x.Low.iloc[i]>x.High.iloc[i-2]:
            out.append({"Date":x.Date.iloc[i],"Type":"Bullish FVG","Lower":x.High.iloc[i-2],"Upper":x.Low.iloc[i],"Rule":"SMC-FVG-DIAGNOSTIC"})
        if x.High.iloc[i]<x.Low.iloc[i-2]:
            out.append({"Date":x.Date.iloc[i],"Type":"Bearish FVG","Lower":x.High.iloc[i],"Upper":x.Low.iloc[i-2],"Rule":"SMC-FVG-DIAGNOSTIC"})
    return pd.DataFrame(out)

def run_rule_validation(data, symbol="UNKNOWN", pivot_left=3, pivot_right=3):
    x,quality=validate_ohlcv(data)
    result={"engine_version":ENGINE_VERSION,"ruleset_version":RULESET_VERSION,"symbol":symbol,"data_quality":quality,"candles":x,"zones":pd.DataFrame(),"structure":pd.DataFrame(),"fvg":pd.DataFrame(),"summary":{}}
    if len(x)<20:
        result["summary"]={"status":"INSUFFICIENT_DATA","message":"At least 20 valid daily candles are required for exploratory diagnostics."}
        return result
    result["zones"]=pd.DataFrame(_find_zones(x,"Demand")+_find_zones(x,"Supply"))
    result["structure"]=_smc_diagnostics(x,int(pivot_left),int(pivot_right))
    result["fvg"]=_fvg_events(x)
    result["summary"]={"status":"RESEARCH_ONLY","valid_candles":len(x),"demand_candidates":int((result["zones"].Side=="Demand").sum()) if not result["zones"].empty else 0,"supply_candidates":int((result["zones"].Side=="Supply").sum()) if not result["zones"].empty else 0,"structure_events":len(result["structure"]),"fvg_events":len(result["fvg"]),"trade_metrics":"NOT COMPUTED — complete deterministic entry/exit and unresolved qualification rules are required."}
    return result
