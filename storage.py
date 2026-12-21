"""R2 archive and Supabase fast storage for daily DSE OHLCV."""
import gzip, io, os
import pandas as pd
COLUMNS=["Date","Open","High","Low","Close","Volume"]
def setting(k):
 v=os.getenv(k)
 if v: return v
 try:
  import streamlit as st
  return st.secrets.get(k)
 except Exception: return None
def supabase_client():
 url,key=setting("SUPABASE_URL"),setting("SUPABASE_KEY")
 if not url or not key: return None
 from supabase import create_client
 return create_client(url,key)
def r2_client():
 account,ak,sk,bucket=(setting(k) for k in ("R2_ACCOUNT_ID","R2_ACCESS_KEY_ID","R2_SECRET_ACCESS_KEY","R2_BUCKET"))
 if not all((account,ak,sk,bucket)): return None,None
 import boto3
 return boto3.client("s3",endpoint_url=f"https://{account}.r2.cloudflarestorage.com",aws_access_key_id=ak,aws_secret_access_key=sk,region_name="auto"),bucket
def storage_status():
 try: sb=supabase_client() is not None
 except Exception: sb=False
 try: r2=r2_client()[0] is not None
 except Exception: r2=False
 return {"supabase":sb,"r2":r2}
def normalise(df):
 if df is None or df.empty: return pd.DataFrame(columns=COLUMNS)
 x=df.copy(); x["Date"]=pd.to_datetime(x["Date"],utc=True,errors="coerce")
 for c in COLUMNS[1:]: x[c]=pd.to_numeric(x[c],errors="coerce")
 return x.dropna(subset=COLUMNS).drop_duplicates("Date",keep="last").sort_values("Date").reset_index(drop=True)
def get_priority_symbols():
 c=supabase_client()
 if c is None: return []
 r=c.table("priority_symbols").select("symbol").order("symbol").execute()
 return [str(x["symbol"]).upper() for x in (r.data or [])]
def set_priority_symbols(symbols):
 values=list(dict.fromkeys(str(x).strip().upper() for x in symbols if str(x).strip()))
 if len(values)>20: raise ValueError("Maximum 20 priority symbols.")
 c=supabase_client()
 if c is None: raise RuntimeError("Supabase credentials missing.")
 c.table("priority_symbols").delete().neq("symbol","").execute()
 if values: c.table("priority_symbols").upsert([{"symbol":x} for x in values],on_conflict="symbol").execute()
 return values
def load_r2_history(symbol):
 c,b=r2_client()
 if c is None: return pd.DataFrame(columns=COLUMNS)
 frames=[]
 for page in c.get_paginator("list_objects_v2").paginate(Bucket=b,Prefix=f"history/{symbol.upper()}/"):
  for item in page.get("Contents",[]):
   obj=c.get_object(Bucket=b,Key=item["Key"])
   frames.append(pd.read_csv(io.BytesIO(gzip.decompress(obj["Body"].read())),parse_dates=["Date"]))
 return normalise(pd.concat(frames,ignore_index=True)) if frames else pd.DataFrame(columns=COLUMNS)
def save_r2_history(symbol,df):
 c,b=r2_client()
 if c is None: return 0
 d=normalise(df)
 if d.empty: return 0
 d=d.copy(); d["Y"]=d.Date.dt.year; d["M"]=d.Date.dt.month
 for (y,m),g in d.groupby(["Y","M"]):
  key=f"history/{symbol.upper()}/{int(y):04d}/{int(m):02d}.csv.gz"
  try:
   obj=c.get_object(Bucket=b,Key=key)
   old=pd.read_csv(io.BytesIO(gzip.decompress(obj["Body"].read())),parse_dates=["Date"])
   merged=normalise(pd.concat([old,g[COLUMNS]],ignore_index=True))
  except Exception as e:
   code=getattr(e,"response",{}).get("Error",{}).get("Code")
   if code not in ("NoSuchKey","404","NotFound"): raise
   merged=normalise(g[COLUMNS])
  c.put_object(Bucket=b,Key=key,Body=gzip.compress(merged.to_csv(index=False).encode()),ContentType="application/gzip")
 return len(d)
def load_supabase_history(symbol):
 c=supabase_client()
 if c is None: return pd.DataFrame(columns=COLUMNS)
 rows=[]
 start=0
 while True:
  r=c.table("daily_candles").select("trade_date,open,high,low,close,volume").eq("symbol",symbol.upper()).order("trade_date").range(start,start+999).execute()
  batch=r.data or []
  rows.extend(batch)
  if len(batch)<1000: break
  start+=1000
 if not rows: return pd.DataFrame(columns=COLUMNS)
 return normalise(pd.DataFrame(rows).rename(columns={"trade_date":"Date","open":"Open","high":"High","low":"Low","close":"Close","volume":"Volume"}))
def save_supabase_history(symbol,df):
 c=supabase_client()
 if c is None: return 0
 d=normalise(df)
 records=[{"symbol":symbol.upper(),"trade_date":r.Date.date().isoformat(),"open":float(r.Open),"high":float(r.High),"low":float(r.Low),"close":float(r.Close),"volume":float(r.Volume)} for r in d.itertuples(index=False)]
 for i in range(0,len(records),500):
  c.table("daily_candles").upsert(records[i:i+500],on_conflict="symbol,trade_date").execute()
 return len(records)
