"""Shared causal Standard-SMC core for the DSE head-to-head lab.

This module exposes structure, liquidity, FVG, order-block, dealing-range and
supply/demand diagnostics. All events are emitted only after candle close.
Heuristic tolerances are explicit experimental parameters, not approved rules.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

COLS = ["Date", "Open", "High", "Low", "Close", "Volume"]

def prepare_ohlcv(data):
    if data is None or data.empty or not set(COLS).issubset(data.columns):
        return pd.DataFrame(columns=COLS)
    x=data[COLS].copy()
    x["Date"]=pd.to_datetime(x["Date"], errors="coerce", utc=True)
    for c in COLS[1:]: x[c]=pd.to_numeric(x[c], errors="coerce")
    x=x.dropna(subset=COLS).sort_values("Date").drop_duplicates("Date", keep="last")
    p=x[["Open","High","Low","Close"]]
    good=(p.gt(0).all(axis=1)&x.Volume.ge(0)&x.High.ge(p[["Open","Low","Close"]].max(axis=1))&x.Low.le(p[["Open","High","Close"]].min(axis=1)))
    return x.loc[good].reset_index(drop=True)

def confirmed_structure(data, left=3, right=3):
    x=prepare_ohlcv(data); n=len(x)
    cols=["Date","Swing High","Swing Low","BOS","CHoCH","Trend","Broken Level"]
    if n==0: return pd.DataFrame(columns=cols)
    left=max(1,int(left)); right=max(1,int(right))
    last_hi=last_lo=np.nan; trend=0; rows=[]
    for i in range(n):
        p=i-right
        if p>=left:
            hw=x.High.iloc[p-left:p+right+1]; lw=x.Low.iloc[p-left:p+right+1]
            if x.High.iloc[p]==hw.max() and (hw==x.High.iloc[p]).sum()==1: last_hi=float(x.High.iloc[p])
            if x.Low.iloc[p]==lw.min() and (lw==x.Low.iloc[p]).sum()==1: last_lo=float(x.Low.iloc[p])
        close=float(x.Close.iloc[i]); bos=choch=False; level=np.nan
        if np.isfinite(last_hi) and close>last_hi:
            bos=True; choch=trend<0; level=last_hi; trend=1
        elif np.isfinite(last_lo) and close<last_lo:
            bos=True; choch=trend>0; level=last_lo; trend=-1
        rows.append({"Date":x.Date.iloc[i],"Swing High":last_hi,"Swing Low":last_lo,
                     "BOS":bos,"CHoCH":choch,"Trend":trend,"Broken Level":level})
    return pd.DataFrame(rows)

def fair_value_gaps(data):
    x=prepare_ohlcv(data); out=[]
    for i in range(2,len(x)):
        if float(x.Low.iloc[i])>float(x.High.iloc[i-2]):
            out.append({"Date":x.Date.iloc[i],"Side":"Bullish","Start":float(x.High.iloc[i-2]),
                        "End":float(x.Low.iloc[i]),"Gap Size":float(x.Low.iloc[i]-x.High.iloc[i-2]),
                        "Start Candle":x.Date.iloc[i-2],"End Candle":x.Date.iloc[i]})
        if float(x.High.iloc[i])<float(x.Low.iloc[i-2]):
            out.append({"Date":x.Date.iloc[i],"Side":"Bearish","Start":float(x.High.iloc[i]),
                        "End":float(x.Low.iloc[i-2]),"Gap Size":float(x.Low.iloc[i-2]-x.High.iloc[i]),
                        "Start Candle":x.Date.iloc[i-2],"End Candle":x.Date.iloc[i]})
    return pd.DataFrame(out)

def liquidity_pools(data, lookback=20, tolerance_pct=0.15):
    """Experimental EQH/EQL clustering; tolerance is configurable, not approved."""
    x=prepare_ohlcv(data); out=[]; lb=max(3,int(lookback)); tol=max(0,float(tolerance_pct))/100
    for i in range(lb,len(x)):
        prior=x.iloc[i-lb:i]
        for side,series in (("EQH",prior.High),("EQL",prior.Low)):
            level=float(series.median())
            hits=series[(series-level).abs()<=max(abs(level)*tol,1e-12)]
            if len(hits)>=2:
                out.append({"Date":x.Date.iloc[i],"Type":side,"Level":level,
                            "Touches":int(len(hits)),"Window Start":x.Date.iloc[i-lb]})
    return pd.DataFrame(out).drop_duplicates(["Date","Type","Level"]) if out else pd.DataFrame()

def order_blocks(data, structure=None, lookback=12):
    """Last opposite-colour candle before a confirmed structure break."""
    x=prepare_ohlcv(data)
    s=structure if structure is not None else confirmed_structure(x)
    out=[]; lb=max(1,int(lookback))
    for i,row in s.iterrows():
        if not bool(row.get("BOS",False)): continue
        bullish=float(x.Close.iloc[i])>float(x.Open.iloc[i])
        start=max(0,i-lb); candidates=[]
        for j in range(start,i):
            opposite=(float(x.Close.iloc[j])<float(x.Open.iloc[j])) if bullish else (float(x.Close.iloc[j])>float(x.Open.iloc[j]))
            if opposite: candidates.append(j)
        if candidates:
            j=candidates[-1]
            out.append({"Break Date":x.Date.iloc[i],"Date":x.Date.iloc[j],
                        "Side":"Bullish OB" if bullish else "Bearish OB",
                        "High":float(x.High.iloc[j]),"Low":float(x.Low.iloc[j]),
                        "Break Type":"CHoCH" if bool(row.get("CHoCH",False)) else "BOS"})
    return pd.DataFrame(out)

def premium_discount(data, lookback=50):
    """Rolling dealing range; latest completed candle only."""
    x=prepare_ohlcv(data)
    if x.empty: return {"Range High":None,"Range Low":None,"Equilibrium":None,"Location":"Insufficient Data"}
    w=x.tail(max(2,int(lookback))); hi=float(w.High.max()); lo=float(w.Low.min()); eq=(hi+lo)/2
    close=float(x.Close.iloc[-1])
    return {"Range High":hi,"Range Low":lo,"Equilibrium":eq,
            "Location":"Premium" if close>eq else ("Discount" if close<eq else "Equilibrium"),
            "As Of":x.Date.iloc[-1]}

def run_standard_smc_core(data, *, pivot_left=3, pivot_right=3,
                          liquidity_lookback=20, equal_level_tolerance_pct=0.15,
                          ob_lookback=12, dealing_range_lookback=50):
    x=prepare_ohlcv(data)
    structure=confirmed_structure(x,pivot_left,pivot_right)
    return {"ohlcv":x,"structure":structure,"fvg":fair_value_gaps(x),
            "liquidity":liquidity_pools(x,liquidity_lookback,equal_level_tolerance_pct),
            "order_blocks":order_blocks(x,structure,ob_lookback),
            "premium_discount":premium_discount(x,dealing_range_lookback),
            "core_status":"EXECUTED",
            "experimental_assumptions":{"equal_level_tolerance_pct":float(equal_level_tolerance_pct),
                "liquidity_lookback":int(liquidity_lookback),
                "note":"EQH/EQL tolerance and rolling dealing-range window are experimental diagnostics, not approved Rule Book thresholds."}}
