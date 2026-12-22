"""DSE market-universe helpers for all-share scanning."""
import pandas as pd

SYMBOL_ALIASES = ("TRADING CODE", "TRADING_CODE", "SYMBOL", "CODE")

def find_symbol_column(frame):
    if frame is None or frame.empty:
        return None
    lookup = {str(c).strip().upper(): c for c in frame.columns}
    return next((lookup[k] for k in SYMBOL_ALIASES if k in lookup), None)

def extract_symbols(frame):
    col = find_symbol_column(frame)
    if col is None:
        return []
    values = (frame[col].dropna().astype(str).str.strip().str.upper())
    values = values[values.str.fullmatch(r"[A-Z0-9&._-]{2,30}")]
    return sorted(values.drop_duplicates().tolist())

def quote_lookup(frame):
    if frame is None or frame.empty:
        return {}
    col = find_symbol_column(frame)
    if col is None:
        return {}
    ltp_col = next((c for c in frame.columns if str(c).strip().upper() in ("LTP", "LAST TRADED PRICE")), None)
    volume_col = next((c for c in frame.columns if str(c).strip().upper() in ("VOLUME", "TRADE VOLUME")), None)
    result = {}
    for _, row in frame.iterrows():
        symbol = str(row[col]).strip().upper()
        result[symbol] = {
            "ltp": pd.to_numeric(row[ltp_col], errors="coerce") if ltp_col else None,
            "market_volume": pd.to_numeric(row[volume_col], errors="coerce") if volume_col else None
        }
    return result
