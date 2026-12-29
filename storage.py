"""R2 archive and Supabase fast storage for daily DSE OHLCV."""
import base64, gzip, hashlib, io, json, logging, math, os, time
import pandas as pd
import streamlit as st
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
 key_id,app_key,bucket,endpoint=(setting(k) for k in ("B2_KEY_ID","B2_APPLICATION_KEY","B2_BUCKET","B2_ENDPOINT_URL"))
 if not all((key_id,app_key,bucket,endpoint)): return None,None
 import boto3
 return boto3.client("s3",endpoint_url=endpoint,aws_access_key_id=key_id,aws_secret_access_key=app_key,region_name="us-east-005"),bucket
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
@st.cache_data(ttl=86400, show_spinner=False)
def _load_supabase_history_cached(symbol, source_version):
 """Fetch permanent OHLCV history; a changed source signature creates a fresh cache key."""
 client=supabase_client()
 if client is None: return pd.DataFrame(columns=COLUMNS)
 rows=[]
 start=0
 while True:
  response=client.table("daily_candles").select("trade_date,open,high,low,close,volume").eq("symbol",symbol).order("trade_date").range(start,start+999).execute()
  batch=response.data or []
  rows.extend(batch)
  if len(batch)<1000: break
  start+=1000
 if not rows: return pd.DataFrame(columns=COLUMNS)
 return normalise(pd.DataFrame(rows).rename(columns={"trade_date":"Date","open":"Open","high":"High","low":"Low","close":"Close","volume":"Volume"}))


@st.cache_data(ttl=30, show_spinner=False)
def _supabase_history_source_version(symbol):
 """Read a tiny per-symbol revision; fall back to latest-row signature before migration."""
 client=supabase_client()
 if client is None:
  return "supabase-unavailable"
 try:
  revision=client.table("daily_candles_cache_revision").select(
   "revision"
  ).eq("symbol",symbol).limit(1).execute()
  revision_rows=revision.data or []
  if revision_rows:
   return "revision:" + str(revision_rows[0].get("revision"))
 except Exception:
  # Migration may not have been run yet; keep the app usable with a weaker signature.
  pass
 try:
  latest=client.table("daily_candles").select(
   "trade_date,open,high,low,close,volume"
  ).eq("symbol",symbol).order("trade_date",desc=True).limit(1).execute()
  count=client.table("daily_candles").select(
   "trade_date",count="exact",head=True
  ).eq("symbol",symbol).execute()
  row=(latest.data or [{}])[0]
  return json.dumps({
   "count":getattr(count,"count",None),
   "latest":{k:row.get(k) for k in ("trade_date","open","high","low","close","volume")}
  },sort_keys=True,default=str,separators=(",",":"))
 except Exception as error:
  logging.warning("Supabase history version check skipped for %s: %s",symbol,error)
  return "version-check-unavailable"


def load_supabase_history(symbol):
 """Reuse history until its source signature changes; check for new/changed latest candles every 30s."""
 normalized=str(symbol).strip().upper()
 version=_supabase_history_source_version(normalized)
 return _load_supabase_history_cached(normalized,version)

def save_supabase_history(symbol,df):
 c=supabase_client()
 if c is None: return 0
 symbol = str(symbol).strip().upper()
 d=normalise(df)
 records=[{"symbol":symbol,"trade_date":r.Date.date().isoformat(),"open":float(r.Open),"high":float(r.High),"low":float(r.Low),"close":float(r.Close),"volume":float(r.Volume)} for r in d.itertuples(index=False)]
 for i in range(0,len(records),500):
  c.table("daily_candles").upsert(records[i:i+500],on_conflict="symbol,trade_date").execute()
 # Invalidate only this symbol's cached history after a successful write.
 _load_supabase_history_cached.clear()
 _supabase_history_source_version.clear()
 return len(records)


# ---------------------------------------------------------------------
# ALL-SHARE PERMANENT SUPABASE STORAGE
# ---------------------------------------------------------------------
def get_share_universe():
    """Return registered DSE symbols and their storage status."""
    c = supabase_client()
    if c is None:
        raise RuntimeError("Supabase credentials missing.")
    r = c.table("share_universe").select(
        "symbol,status,first_seen_at,updated_at,note"
    ).order("symbol").execute()
    return r.data or []


def upsert_share_universe(symbols, status="active", note=None):
    """Register newly discovered symbols without changing existing statuses."""
    c = supabase_client()
    if c is None:
        raise RuntimeError("Supabase credentials missing.")
    values = sorted(set(str(s).strip().upper() for s in symbols if str(s).strip()))
    if not values:
        return 0
    existing = {str(x["symbol"]).upper() for x in get_share_universe()}
    new_values = [s for s in values if s not in existing]
    if new_values:
        records = [{"symbol": s, "status": status, "note": note} for s in new_values]
        for i in range(0, len(records), 500):
            c.table("share_universe").upsert(records[i:i+500], on_conflict="symbol", ignore_duplicates=True).execute()
    return len(new_values)


def set_share_status(symbol, status, note=None):
    """Change a symbol's inclusion status; historical candles are preserved."""
    allowed = {"active", "suspended", "excluded", "delisted"}
    status = str(status).strip().lower()
    if status not in allowed:
        raise ValueError("Invalid share status.")
    c = supabase_client()
    if c is None:
        raise RuntimeError("Supabase credentials missing.")
    c.table("share_universe").upsert(
        {"symbol": str(symbol).strip().upper(), "status": status, "note": note},
        on_conflict="symbol"
    ).execute()


def get_active_share_symbols():
    return [x["symbol"] for x in get_share_universe() if x.get("status") == "active"]


def get_symbols_with_history():
    """Return symbols that already have at least one stored daily candle."""
    c = supabase_client()
    if c is None:
        raise RuntimeError("Supabase credentials missing.")
    r = c.table("daily_candles_symbol_stats").select("symbol").execute()
    return [str(row["symbol"]).upper() for row in (r.data or [])]


def get_symbol_history_stats():
    """Return per-symbol candle counts, date bounds, and possible large date gaps."""
    c = supabase_client()
    if c is None:
        raise RuntimeError("Supabase credentials missing.")
    r = c.table("daily_candles_completeness_stats").select("*").order("symbol").execute()
    return r.data or []


def get_chart_drawings(symbol, timeframe):
    """Load a user's chart drawings for one symbol and timeframe."""
    c = supabase_client()
    if c is None:
        raise RuntimeError("Supabase credentials missing.")
    response = c.table("chart_drawings").select("drawing_json").eq(
        "symbol", str(symbol).strip().upper()
    ).eq("timeframe", str(timeframe).strip()).limit(1).execute()
    rows = response.data or []
    return rows[0].get("drawing_json") if rows else None


def save_chart_drawings(symbol, timeframe, drawing_json):
    """Persist a complete drawing snapshot; empty snapshots are valid saves."""
    c = supabase_client()
    if c is None:
        raise RuntimeError("Supabase credentials missing.")
    if isinstance(drawing_json, str):
        import json
        drawing_json = json.loads(drawing_json)
    if not isinstance(drawing_json, list):
        raise ValueError("Drawing JSON must be an array.")
    record = {
        "symbol": str(symbol).strip().upper(),
        "timeframe": str(timeframe).strip(),
        "drawing_json": drawing_json,
    }
    c.table("chart_drawings").upsert(record, on_conflict="symbol,timeframe").execute()
    return len(drawing_json)


def get_supabase_storage_stats():
    """Read physical table size and row coverage from a SQL view."""
    c = supabase_client()
    if c is None:
        raise RuntimeError("Supabase credentials missing.")
    r = c.table("daily_candles_storage_stats").select("*").limit(1).execute()
    return (r.data or [{}])[0]


# ---------------------------------------------------------------------
# PERMANENT, DATA-FINGERPRINTED ANALYSIS CACHE
# ---------------------------------------------------------------------
def analysis_data_fingerprint(df):
    """Stable SHA-256 fingerprint for the exact DataFrame content and schema."""
    if df is None:
        return hashlib.sha256(b"<NONE>").hexdigest()
    digest = hashlib.sha256()
    digest.update(json.dumps(
        [(str(column), str(dtype)) for column, dtype in zip(df.columns, df.dtypes)],
        ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8"))
    digest.update(pd.util.hash_pandas_object(df, index=True).values.tobytes())
    return digest.hexdigest()


def _pack_cache_value(value):
    """Encode nested DataFrames/scalars as compact JSON-safe tagged values."""
    if isinstance(value, pd.DataFrame):
        return {
            "__type__": "dataframe",
            "orient": "table",
            "value": value.to_json(orient="table", date_format="iso", date_unit="ns")
        }
    if isinstance(value, pd.Series):
        return {
            "__type__": "series",
            "name": str(value.name) if value.name is not None else None,
            "value": value.to_json(date_format="iso", date_unit="ns")
        }
    if isinstance(value, tuple):
        return {"__type__": "tuple", "value": [_pack_cache_value(x) for x in value]}
    if isinstance(value, list):
        return [_pack_cache_value(x) for x in value]
    if isinstance(value, dict):
        return {str(k): _pack_cache_value(v) for k, v in value.items()}
    if value is pd.NaT:
        return {"__type__": "nat"}
    if isinstance(value, (pd.Timestamp,)):
        return {"__type__": "timestamp", "value": value.isoformat()}
    if hasattr(value, "item") and callable(value.item):
        try:
            return _pack_cache_value(value.item())
        except Exception:
            pass
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    try:
        import numpy as np
        if isinstance(value, np.ndarray):
            return {"__type__": "ndarray", "value": value.tolist()}
    except Exception:
        pass
    return {"__type__": "string", "value": str(value)}


def _unpack_cache_value(value):
    if isinstance(value, list):
        return [_unpack_cache_value(x) for x in value]
    if not isinstance(value, dict):
        return value
    kind = value.get("__type__")
    if kind == "dataframe":
        return pd.read_json(io.StringIO(value["value"]), orient="table")
    if kind == "series":
        result = pd.read_json(io.StringIO(value["value"]), typ="series")
        result.name = value.get("name")
        return result
    if kind == "tuple":
        return tuple(_unpack_cache_value(x) for x in value.get("value", []))
    if kind == "timestamp":
        return pd.Timestamp(value["value"])
    if kind == "nat":
        return pd.NaT
    if kind == "ndarray":
        import numpy as np
        return np.asarray(value.get("value", []))
    if kind == "string":
        return value.get("value")
    return {k: _unpack_cache_value(v) for k, v in value.items()}


def _analysis_cache_key(cache_type, symbol, timeframe, data_hash, settings_hash="v1"):
    # One current payload per result type/symbol/timeframe/settings avoids
    # accumulating obsolete data versions indefinitely.
    raw = "|".join((
        str(cache_type), str(symbol or "*").strip().upper(),
        str(timeframe or "ALL"), str(settings_hash)
    ))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def load_persistent_analysis_cache(cache_type, symbol, timeframe, data_hash, settings_hash="v1"):
    """Read an exact-version cached result from Supabase; misses safely fall back to calculation."""
    _started = time.perf_counter()
    client = supabase_client()
    if client is None:
        logging.info("SMC_DIAG persistent_cache type=%s status=NO_CLIENT elapsed_s=%.3f", cache_type, time.perf_counter()-_started)
        return None
    key = _analysis_cache_key(cache_type, symbol, timeframe, data_hash, settings_hash)
    try:
        response = client.table("smc_persistent_cache").select(
            "payload_gzip_b64"
        ).eq("cache_key", key).eq("data_hash", str(data_hash)).limit(1).execute()
        rows = response.data or []
        if not rows:
            logging.info("SMC_DIAG persistent_cache type=%s status=MISS elapsed_s=%.3f", cache_type, time.perf_counter()-_started)
            return None
        _decode_started = time.perf_counter()
        compressed = base64.b64decode(rows[0]["payload_gzip_b64"])
        payload = gzip.decompress(compressed).decode("utf-8")
        value = _unpack_cache_value(json.loads(payload))
        logging.info("SMC_DIAG persistent_cache type=%s status=HIT elapsed_s=%.3f decode_unpack_s=%.3f compressed_bytes=%s", cache_type, time.perf_counter()-_started, time.perf_counter()-_decode_started, len(compressed))
        return value
    except Exception as error:
        logging.warning("Persistent SMC cache read skipped (%s): %s", cache_type, error)
        logging.info("SMC_DIAG persistent_cache type=%s status=ERROR elapsed_s=%.3f", cache_type, time.perf_counter()-_started)
        return None


def save_persistent_analysis_cache(cache_type, symbol, timeframe, data_hash, value, settings_hash="v1"):
    """Persist a compressed result; failures never block live calculation or chart rendering."""
    _started = time.perf_counter()
    client = supabase_client()
    if client is None:
        logging.info("SMC_DIAG persistent_cache_write type=%s status=NO_CLIENT elapsed_s=%.3f", cache_type, time.perf_counter()-_started)
        return False
    key = _analysis_cache_key(cache_type, symbol, timeframe, data_hash, settings_hash)
    try:
        _pack_started = time.perf_counter()
        payload = json.dumps(
            _pack_cache_value(value), ensure_ascii=False,
            separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
        compressed = gzip.compress(payload, compresslevel=6)
        encoded = base64.b64encode(compressed).decode("ascii")
        _pack_s = time.perf_counter() - _pack_started
        record = {
            "cache_key": key,
            "cache_type": str(cache_type),
            "symbol": str(symbol or "*").strip().upper(),
            "timeframe": str(timeframe or "ALL"),
            "data_hash": str(data_hash),
            "settings_hash": str(settings_hash),
            "payload_gzip_b64": encoded,
            "payload_bytes": len(compressed),
        }
        _upsert_started = time.perf_counter()
        client.table("smc_persistent_cache").upsert(record, on_conflict="cache_key").execute()
        logging.info("SMC_DIAG persistent_cache_write type=%s status=OK pack_compress_s=%.3f supabase_upsert_s=%.3f raw_bytes=%s compressed_bytes=%s", cache_type, _pack_s, time.perf_counter()-_upsert_started, len(payload), len(compressed))
        return True
    except Exception as error:
        logging.warning("Persistent SMC cache write skipped (%s): %s", cache_type, error)
        logging.info("SMC_DIAG persistent_cache_write type=%s status=ERROR elapsed_s=%.3f", cache_type, time.perf_counter()-_started)
        return False
