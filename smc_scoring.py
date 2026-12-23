"""Causal SMC setup and 13-point technical scoring for DSE daily OHLCV."""
from __future__ import annotations
import numpy as np
import pandas as pd

COLS = ["Date", "Open", "High", "Low", "Close", "Volume"]

def _clean(data):
    if data is None or data.empty or not set(COLS).issubset(data.columns):
        return pd.DataFrame(columns=COLS)
    x=data[COLS].copy()
    x["Date"]=pd.to_datetime(x["Date"],errors="coerce",utc=True)
    for c in COLS[1:]:
        x[c]=pd.to_numeric(x[c],errors="coerce")
    x=x.dropna(subset=COLS).sort_values("Date").drop_duplicates("Date",keep="last")
    good=(x[["Open","High","Low","Close"]].gt(0).all(axis=1)&x.Volume.ge(0)&
          x.High.ge(x[["Open","Low","Close"]].max(axis=1))&
          x.Low.le(x[["Open","High","Close"]].min(axis=1)))
    return x.loc[good].reset_index(drop=True)

def _atr(x, period=14):
    prev=x.Close.shift(1)
    tr=pd.concat([(x.High-x.Low),(x.High-prev).abs(),(x.Low-prev).abs()],axis=1).max(axis=1)
    return tr.ewm(alpha=1/period,adjust=False,min_periods=period).mean()

def _trend(x, left=3, right=3):
    last_hi=last_lo=np.nan
    state=0
    for i in range(len(x)):
        p=i-right
        if p>=left:
            hw=x.High.iloc[p-left:p+right+1]
            lw=x.Low.iloc[p-left:p+right+1]
            if x.High.iloc[p]==hw.max() and (hw==x.High.iloc[p]).sum()==1: last_hi=float(x.High.iloc[p])
            if x.Low.iloc[p]==lw.min() and (lw==x.Low.iloc[p]).sum()==1: last_lo=float(x.Low.iloc[p])
        close=float(x.Close.iloc[i])
        if np.isfinite(last_hi) and close>last_hi: state=1
        elif np.isfinite(last_lo) and close<last_lo: state=-1
    return state

def _higher_trend(x, rule):
    last_date=x.Date.max()
    y=x.set_index("Date").resample(rule,label="right",closed="right").agg(
        {"Open":"first","High":"max","Low":"min","Close":"last","Volume":"sum"}
    ).dropna().reset_index()
    # Higher-timeframe alignment must use only fully completed candles.
    if rule=="W-THU" and pd.Timestamp(last_date).weekday()<3:
        y=y.iloc[:-1]
    if rule=="ME" and pd.Timestamp(last_date).normalize() < (pd.Timestamp(last_date)+pd.offsets.MonthEnd(0)).normalize():
        y=y.iloc[:-1]
    if len(y)<10: return None
    return _trend(y)

def score_smc_trades(data, trades):
    """Attach signal-date-only SMC Quality (0-100) and user Technical Points (0-13)."""
    x=_clean(data)
    if trades is None or trades.empty or x.empty: return trades.copy() if trades is not None else pd.DataFrame()
    out=trades.copy()
    date_index={pd.Timestamp(d):i for i,d in enumerate(x.Date)}
    scores=[]
    for _,t in out.iterrows():
        sd=pd.to_datetime(t.get("Signal Date"),errors="coerce",utc=True)
        si=date_index.get(sd)
        if si is None:
            scores.append({})
            continue
        p=x.iloc[:si+1].copy().reset_index(drop=True)
        signal_i=len(p)-1
        ob_date=pd.to_datetime(t.get("OB Date"),errors="coerce",utc=True)
        oi=date_index.get(ob_date)
        if oi is None or oi>si: oi=max(0,si-1)
        oi=min(oi,si)
        direction="Bullish"
        zone_low=float(t.get("Stop",p.Low.iloc[oi]))/0.998 if pd.notna(t.get("Stop")) else float(p.Low.iloc[oi])
        zone_high=float(p.High.iloc[oi])
        if zone_high<zone_low: zone_high,zone_low=zone_low,zone_high
        atr=_atr(p)
        exciting=[]
        for k in range(oi+1,si+1):
            av=float(atr.iloc[k]) if pd.notna(atr.iloc[k]) else 0.0
            body=abs(float(p.Close.iloc[k])-float(p.Open.iloc[k]))
            if av>0 and p.Close.iloc[k]>p.Open.iloc[k] and body>=av: exciting.append(k)
        gap=False
        for k in exciting:
            if k>0 and float(p.Low.iloc[k])>float(p.High.iloc[k-1]): gap=True
        strength=2 if len(exciting)>=2 or (len(exciting)==1 and gap) else (1 if len(exciting)==1 else 0)
        first_impulse=exciting[0] if exciting else si
        base_count=0
        for k in range(oi+1,first_impulse):
            av=float(atr.iloc[k]) if pd.notna(atr.iloc[k]) else 0.0
            if av>0 and abs(float(p.Close.iloc[k])-float(p.Open.iloc[k]))<=0.5*av: base_count+=1
        base=2 if 1<=base_count<=3 else (1 if 4<=base_count<=5 else 0)
        # Count distinct retest episodes after OB formation, up to (not beyond) signal date.
        touches=0; was_inside=False
        for k in range(oi+1,si):
            inside=float(p.High.iloc[k])>=zone_low and float(p.Low.iloc[k])<=zone_high
            if inside and not was_inside: touches+=1
            was_inside=inside
        fresh=3 if touches==0 else (1.5 if touches==1 else 0)
        wk=_higher_trend(p,"W-THU")
        mo=_higher_trend(p,"ME")
        available=[v for v in (wk,mo) if v is not None]
        mtf=1 if available and all(v==1 for v in available) else 0
        close=float(p.Close.iloc[si])
        ema20=p.Close.ewm(span=20,adjust=False,min_periods=20).mean().iloc[-1]
        ema=1 if pd.notna(ema20) and close>float(ema20) else 0
        delta=p.Close.diff()
        gain=delta.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
        loss=(-delta.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
        rs=gain/loss.replace(0,np.nan)
        rsi=float((100-100/(1+rs)).iloc[-1]) if pd.notna((100-100/(1+rs)).iloc[-1]) else 50.0
        rsi_pts=1 if rsi>=50 else 0
        # Sector support cannot be verified until a dependable sector-index feed/mapping exists.
        sector=0
        origin=1 if pd.notna(ob_date) and str(t.get("Structure Event","")) in ("BOS","CHoCH","MSS") else 0
        daily_trend=_trend(p)
        trend_pts=1 if daily_trend==1 else 0
        technical=float(strength+base+fresh+mtf+ema+rsi_pts+sector+origin+trend_pts)
        # Setup quality is scored only with information available on the signal candle.
        event=str(t.get("Structure Event",""))
        q=0
        if exciting: q+=25
        q+=20 if event=="MSS" else 15 if event=="CHoCH" else 10 if event=="BOS" else 0
        q+=20 if touches==0 else 8 if touches==1 else 0
        bars=max(0,si-oi)
        q+=max(0,int(round(15*(1-min(bars,120)/120))))
        av=float(atr.iloc[-1]) if pd.notna(atr.iloc[-1]) and float(atr.iloc[-1])>0 else max(abs(close)*0.01,0.01)
        width=abs(zone_high-zone_low)/av
        q+=10 if width<=1.5 else 5 if width<=2.5 else 0
        dist=0 if zone_low<=close<=zone_high else min(abs(close-zone_high),abs(close-zone_low))
        q+=10 if dist<=2*av else 0
        scores.append({
            "SMC Quality Score":min(100,int(q)),
            "SMC Quality Grade":"A+" if q>=85 else "A" if q>=75 else "B" if q>=60 else "C" if q>=45 else "Weak",
            "Technical Points":technical,"Technical Max":13,
            "Technical Grade":"Exceptional" if technical>=11.7 else "Very Strong" if technical>=10.4 else "Strong" if technical>=9.1 else "Moderate" if technical>=7.8 else "Weak",
            "Strength Pts":strength,"Base Candle Pts":base,"Freshness Pts":fresh,
            "MLTFA Pts":mtf,"EMA20 Pts":ema,"RSI Pts":rsi_pts,
            "Sector Support Pts":sector,"Sector Support Data":"Unavailable",
            "Origin Pts":origin,"Trend Pts":trend_pts,
            "Exciting Candles":len(exciting),"Base Candle Count":base_count,
            "Zone Retest Count":touches,"Signal RSI":round(rsi,2),
            "Signal EMA20":round(float(ema20),4) if pd.notna(ema20) else np.nan,
            "Signal Trend":"Bullish" if daily_trend==1 else "Bearish" if daily_trend==-1 else "Neutral",
            "MLTFA Data":"Weekly="+str(wk)+", Monthly="+str(mo)
        })
    score_df=pd.DataFrame(scores,index=out.index)
    return pd.concat([out,score_df],axis=1)
