"""Timeframe-aware validity windows for SMC events.

Windows are expressed in completed candles, not calendar days. Daily is the
currently supported execution timeframe; other presets are ready for future
intraday/higher-timeframe feeds.
"""
LOOKBACKS = {
    "15m": {"sweep": 40, "displacement": 20, "structure": 60},
    "1h": {"sweep": 25, "displacement": 15, "structure": 40},
    "4h": {"sweep": 15, "displacement": 10, "structure": 30},
    "Daily": {"sweep": 15, "displacement": 10, "structure": 30},
    "Weekly": {"sweep": 5, "displacement": 4, "structure": 8},
    "Monthly": {"sweep": 3, "displacement": 2, "structure": 4},
}

def get_lookbacks(timeframe="Daily"):
    """Return conservative candle-count windows for the selected timeframe."""
    return dict(LOOKBACKS.get(str(timeframe), LOOKBACKS["Daily"]))

def filter_events_by_candles(events, candles, lookback, date_col="Date"):
    """Filter timestamped events to the last N available candles, no calendar math."""
    import pandas as pd
    if events is None or events.empty or candles is None or candles.empty:
        return pd.DataFrame() if events is None else events.iloc[0:0].copy()
    if date_col not in events.columns or "Date" not in candles.columns:
        return events.iloc[0:0].copy()
    dates = pd.to_datetime(candles["Date"], errors="coerce", utc=True).dropna()
    if dates.empty:
        return events.iloc[0:0].copy()
    n = max(1, int(lookback))
    cutoff = dates.iloc[max(0, len(dates) - n)]
    result = events.copy()
    result[date_col] = pd.to_datetime(result[date_col], errors="coerce", utc=True)
    return result[result[date_col].notna() & (result[date_col] >= cutoff)].copy()
