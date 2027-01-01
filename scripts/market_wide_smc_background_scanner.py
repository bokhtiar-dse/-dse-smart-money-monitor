"""Headless background runner for the Market-wide SMC Opportunity Scanner.

Uses the existing Core SMC zone detector unchanged. It is intentionally independent
of Streamlit UI so a scan continues after the browser session closes.
"""
from __future__ import annotations

import json
import logging
import math
import os
import re
import sys
from pathlib import Path
from datetime import datetime, timedelta, timezone

# A script launched from scripts/ has that folder as sys.path[0]; add the
# repository root so the existing project modules can be imported unchanged.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from supabase import create_client

from corporate_action_engine import adjust_ohlcv
from data_quality import prepare_analysis_data
from smc_core import identify_supply_demand_zones
from storage import (
    analysis_data_fingerprint,
    load_persistent_analysis_cache,
    load_supabase_history,
    save_persistent_analysis_cache,
)
from zone_lifecycle import apply_zone_lifecycle

TIMEFRAMES = ("Daily", "Weekly", "Monthly")
STALE_JOB_MINUTES = 15
PROGRESS_WRITE_EVERY = 5


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def get_client():
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY") or os.environ.get("SUPABASE_SECRET_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL/SUPABASE_KEY GitHub Actions secrets are missing.")
    return create_client(url, key)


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


def json_safe(value):
    if value is None or value is pd.NaT:
        return None
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()
    if isinstance(value, np.generic):
        return json_safe(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, (str, int, float, bool)):
        return value
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    return str(value)


def separate_invalid_ohlc_candles(df):
    """Same non-destructive source-candle validation used by the Streamlit scanner."""
    if df is None or df.empty:
        return pd.DataFrame(), pd.DataFrame(), "No historical data available."
    required = ["Date", "Open", "High", "Low", "Close", "Volume"]
    missing = [column for column in required if column not in df.columns]
    if missing:
        return pd.DataFrame(), pd.DataFrame(), f"Missing required columns: {missing}"
    data = df.copy()
    for column in ["Open", "High", "Low", "Close", "Volume"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if data[required].isna().any().any():
        bad = data[data[required].isna().any(axis=1)].head(5)
        return pd.DataFrame(), pd.DataFrame(), (
            "Missing/non-numeric OHLCV values found: " + bad[required].to_string(index=False)
        )
    if data["Date"].duplicated().any():
        return pd.DataFrame(), pd.DataFrame(), "Duplicate timestamps found."
    if not data["Date"].is_monotonic_increasing:
        return pd.DataFrame(), pd.DataFrame(), "Dates are not sorted."
    if (data["Volume"] < 0).any():
        return pd.DataFrame(), pd.DataFrame(), "Negative volume found."
    invalid_mask = (
        (data["High"] < data[["Open", "Low", "Close"]].max(axis=1))
        | (data["Low"] > data[["Open", "High", "Close"]].min(axis=1))
        | (data["High"] < data["Low"])
        | (data[["Open", "High", "Low", "Close"]] <= 0).any(axis=1)
    )
    invalid = data.loc[invalid_mask].copy().reset_index(drop=True)
    valid = data.loc[~invalid_mask].copy().reset_index(drop=True)
    return valid, invalid, None


def apply_verified_data_rules(df, symbol):
    """Mirror the existing verified metadata preparation path without importing UI code."""
    try:
        analysis_df, _audit = prepare_analysis_data(
            df,
            symbol,
            corporate_actions=None,
            suspensions="data/suspensions.csv",
            date_col="Date",
        )
        adjusted_df, _event_audit = adjust_ohlcv(
            analysis_df,
            symbol,
            events="data/corporate_action_events.csv",
            date_col="Date",
            close_col="Close",
        )
        return adjusted_df, None
    except FileNotFoundError as error:
        return df.copy(), f"Metadata file unavailable: {error}"
    except Exception as error:
        return df.copy(), f"Corporate-action adjustment skipped safely: {error}"


def prepare_history(symbol, raw):
    if raw is None or raw.empty:
        return pd.DataFrame(), "No historical data available.", 0
    data_hash = analysis_data_fingerprint(raw)
    cached = load_persistent_analysis_cache(
        "prepared_history", symbol, "Daily", data_hash, "verified-adjustments-v1"
    )
    if cached is not None:
        prepared, _invalid, warning, source_rows = cached
        return prepared, warning, source_rows

    source_rows = int(len(raw))
    data = raw.copy()
    if "Date" not in data.columns:
        return pd.DataFrame(), "Supabase Data-তে Date column নেই।", source_rows
    data["Date"] = pd.to_datetime(data["Date"], utc=True, errors="coerce")
    data = data.sort_values("Date").reset_index(drop=True)
    valid, invalid, error = separate_invalid_ohlc_candles(data)
    warning = None
    if error:
        prepared = pd.DataFrame()
        warning = error
    elif valid.empty:
        prepared = pd.DataFrame()
        warning = "কোনো structurally valid OHLCV candle পাওয়া যায়নি।"
    else:
        prepared, warning = apply_verified_data_rules(valid, symbol)
        required = ["Date", "Open", "High", "Low", "Close", "Volume"]
        if prepared.empty or not set(required).issubset(prepared.columns):
            prepared = pd.DataFrame()
            warning = warning or "Analysis Data validation failed."
        else:
            numeric = prepared[["Open", "High", "Low", "Close", "Volume"]].apply(
                pd.to_numeric, errors="coerce"
            )
            if numeric.isna().any().any() or prepared["Date"].isna().any():
                prepared = pd.DataFrame()
                warning = "Analysis Data validation failed: missing/non-numeric OHLCV values."
            elif prepared["Date"].duplicated().any() or not prepared["Date"].is_monotonic_increasing:
                prepared = pd.DataFrame()
                warning = "Analysis Data validation failed: duplicate or unsorted dates."
            elif (numeric["Volume"] < 0).any():
                prepared = pd.DataFrame()
                warning = "Analysis Data validation failed: negative volume."
    save_persistent_analysis_cache(
        "prepared_history",
        symbol,
        "Daily",
        data_hash,
        (prepared, invalid, warning, source_rows),
        "verified-adjustments-v1",
    )
    return prepared, warning, source_rows


def resample_ohlcv(df, timeframe):
    """Same DSE exchange-calendar resampling used by the existing SMC module."""
    if df is None or df.empty:
        return pd.DataFrame()
    data = df.copy()
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data = data.dropna(subset=["Date"]).sort_values("Date")
    if data.empty:
        return pd.DataFrame()
    data = data.set_index("Date")
    agg = {
        "Open": "first",
        "High": "max",
        "Low": "min",
        "Close": "last",
        "Volume": "sum",
    }
    if timeframe == "Weekly":
        result = data.resample("W-THU", label="right", closed="right").agg(agg)
    elif timeframe == "Monthly":
        result = data.resample("ME", label="right", closed="right").agg(agg)
    else:
        return data.reset_index()
    result = result.dropna(subset=["Open", "High", "Low", "Close"])
    return result.reset_index()


def get_resampled(df, timeframe):
    data_hash = analysis_data_fingerprint(df)
    cached = load_persistent_analysis_cache(
        "resampled_ohlcv", "*", timeframe, data_hash, "resample-v1"
    )
    if cached is not None:
        return cached
    result = resample_ohlcv(df, timeframe)
    save_persistent_analysis_cache(
        "resampled_ohlcv", "*", timeframe, data_hash, result, "resample-v1"
    )
    return result


def get_core_zones(df):
    data_hash = analysis_data_fingerprint(df)
    cached = load_persistent_analysis_cache(
        "core_smc_zones", "*", "Daily", data_hash, "core-detector-pure-v1"
    )
    if cached is not None:
        return cached
    # Existing Core SMC detector is called as-is; no rule or calculation is modified.
    result = identify_supply_demand_zones(df)
    save_persistent_analysis_cache(
        "core_smc_zones", "*", "Daily", data_hash, result, "core-detector-pure-v1"
    )
    return result


def fetch_live_quote_map():
    from bdshare import get_current_trade_data

    frame = get_current_trade_data()
    if frame is None:
        return {}
    if not isinstance(frame, pd.DataFrame):
        frame = pd.DataFrame(frame)
    if frame.empty:
        return {}
    norm = lambda value: "".join(ch for ch in str(value).lower() if ch.isalnum())
    columns = {norm(column): column for column in frame.columns}
    code_col = next(
        (columns[norm(alias)] for alias in
         ("Trading Code", "Trading_Code", "Symbol", "Code", "TradingCode")
         if norm(alias) in columns),
        None,
    )
    price_col = next(
        (columns[norm(alias)] for alias in
         ("LTP", "Last Traded Price", "Last Price", "Close", "Closing Price")
         if norm(alias) in columns),
        None,
    )
    if code_col is None or price_col is None:
        return {}
    result = {}
    for _, row in frame.iterrows():
        symbol = str(row.get(code_col, "")).strip().upper()
        price = as_number(row.get(price_col))
        if symbol and symbol != "NAN":
            result[symbol] = price
    return result


def empty_result(symbol, price, status):
    return {
        "Share": symbol,
        "Current Price": price,
        "Demand TF": "—",
        "Demand Zone": "—",
        "Demand Distance (%)": None,
        "Demand Distance (ATR)": None,
        "Demand Proximity": "Unavailable",
        "EMA 20": None,
        "RSI 14": None,
        "Supply TF": "—",
        "Supply Zone": "—",
        "Entry": None,
        "Target": None,
        "Risk %": None,
        "Reward %": None,
        "Risk:Reward": None,
        "Scan Status": status,
        "_Core Qualified": False,
    }



def ema_value(close_series, period=20):
    """Latest EMA seeded with the first-period SMA; uses Daily Close prices."""
    close = pd.to_numeric(close_series, errors="coerce").dropna()
    if len(close) < period:
        return np.nan
    alpha = 2.0 / (period + 1.0)
    ema = float(close.iloc[:period].mean())
    for value in close.iloc[period:]:
        ema = float(value) * alpha + ema * (1.0 - alpha)
    return ema


def rsi_value(close_series, period=14):
    """Latest Wilder RSI from Daily Close prices."""
    close = pd.to_numeric(close_series, errors="coerce").dropna()
    if len(close) < period + 1:
        return np.nan
    changes = close.diff().dropna()
    gains = changes.clip(lower=0.0)
    losses = -changes.clip(upper=0.0)
    avg_gain = float(gains.iloc[:period].mean())
    avg_loss = float(losses.iloc[:period].mean())
    for index in range(period, len(changes)):
        avg_gain = ((avg_gain * (period - 1)) + float(gains.iloc[index])) / period
        avg_loss = ((avg_loss * (period - 1)) + float(losses.iloc[index])) / period
    if avg_loss == 0:
        return 50.0 if avg_gain == 0 else 100.0
    rs = avg_gain / avg_loss
    return 100.0 - (100.0 / (1.0 + rs))


def zone_gap(first, second):
    """Absolute price gap between two zone ranges; zero means overlap."""
    first_low, first_high = sorted((float(first["Distal"]), float(first["Proximal"])))
    second_low, second_high = sorted((float(second["Distal"]), float(second["Proximal"])))
    if first_high >= second_low and second_high >= first_low:
        return 0.0
    return max(second_low - first_high, first_low - second_high, 0.0)


def timeframe_atr(frame, period=14):
    """ATR(14) from the selected higher-timeframe OHLC candles."""
    if frame is None or frame.empty or not {"High", "Low", "Close"}.issubset(frame.columns):
        return np.nan
    high = pd.to_numeric(frame["High"], errors="coerce")
    low = pd.to_numeric(frame["Low"], errors="coerce")
    close = pd.to_numeric(frame["Close"], errors="coerce")
    previous_close = close.shift(1)
    true_range = pd.concat(
        [(high - low).abs(), (high - previous_close).abs(), (low - previous_close).abs()],
        axis=1,
    ).max(axis=1)
    atr = true_range.rolling(period, min_periods=period).mean()
    value = atr.iloc[-1] if len(atr) else np.nan
    if pd.isna(value) or value <= 0:
        value = true_range.tail(period).mean()
    return float(value) if pd.notna(value) and value > 0 else np.nan


def higher_timeframe_location(daily_demand, higher_zones, atr):
    """Describe a Daily demand zone relative to active higher-timeframe demand/supply."""
    if daily_demand is None:
        return {"Location": "No Daily Demand", "Demand Distance ATR": None, "Supply Distance ATR": None}
    demand_zones = [z for z in higher_zones if z.get("Zone Type") == "Demand"]
    supply_zones = [z for z in higher_zones if z.get("Zone Type") == "Supply"]
    demand_gaps = [zone_gap(daily_demand, z) for z in demand_zones]
    supply_gaps = [zone_gap(daily_demand, z) for z in supply_zones]
    demand_gap = min(demand_gaps) if demand_gaps else np.nan
    supply_gap = min(supply_gaps) if supply_gaps else np.nan
    demand_overlap = pd.notna(demand_gap) and demand_gap == 0
    supply_overlap = pd.notna(supply_gap) and supply_gap == 0
    demand_atr = demand_gap / atr if pd.notna(demand_gap) and pd.notna(atr) else np.nan
    supply_atr = supply_gap / atr if pd.notna(supply_gap) and pd.notna(atr) else np.nan

    if demand_overlap and supply_overlap:
        label = "Overlap Demand & Supply"
    elif demand_overlap:
        label = "Inside/Overlap Demand"
    elif supply_overlap:
        label = "Inside/Overlap Supply"
    elif pd.notna(demand_atr) and demand_atr <= 1.0 and (
        pd.isna(supply_atr) or demand_atr <= supply_atr
    ):
        label = "Near Demand"
    elif pd.notna(supply_atr) and supply_atr <= 1.0 and (
        pd.isna(demand_atr) or supply_atr < demand_atr
    ):
        label = "Near Supply"
    elif pd.notna(demand_atr) and pd.notna(supply_atr):
        label = "Between Zones"
    elif pd.notna(demand_atr):
        label = "Demand Side"
    elif pd.notna(supply_atr):
        label = "Supply Side"
    else:
        label = "No Relevant Zone"
    return {
        "Location": label,
        "Demand Distance ATR": round(float(demand_atr), 3) if pd.notna(demand_atr) else None,
        "Supply Distance ATR": round(float(supply_atr), 3) if pd.notna(supply_atr) else None,
    }


def overall_location_assessment(weekly_location, monthly_location):
    demand_side = {"Inside/Overlap Demand", "Near Demand", "Demand Side"}
    supply_side = {"Inside/Overlap Supply", "Near Supply", "Supply Side"}
    if weekly_location in demand_side and monthly_location in demand_side:
        return "Strong Location"
    if weekly_location in supply_side and monthly_location in supply_side:
        return "High Risk"
    if (weekly_location in demand_side and monthly_location not in supply_side) or (
        monthly_location in demand_side and weekly_location not in supply_side
    ):
        return "Favorable"
    if weekly_location == "No Daily Demand" and monthly_location == "No Daily Demand":
        return "Unavailable"
    return "Mixed"



def scan_symbol(symbol, price, client):
    if pd.isna(price) or price <= 0:
        return empty_result(symbol, None, "Live Price নেই")

    raw = load_supabase_history(symbol)
    if raw is None or raw.empty:
        return empty_result(symbol, float(price), "Historical Data নেই")

    prepared, _warning, _source_rows = prepare_history(symbol, raw)
    if prepared is None or prepared.empty:
        return empty_result(symbol, float(price), "Valid History নেই")

    demand_candidates = []
    supply_candidates = []
    zones_by_tf = {timeframe: [] for timeframe in TIMEFRAMES}
    for timeframe in TIMEFRAMES:
        frame = prepared if timeframe == "Daily" else get_resampled(prepared, timeframe)
        if frame is None or frame.empty:
            continue
        zones = get_core_zones(frame)
        if zones is None or zones.empty:
            continue
        zones = apply_zone_lifecycle(zones, frame)
        for _, zone in zones.iterrows():
            if str(zone.get("Lifecycle Status", "Active")) != "Active":
                continue
            side = str(zone.get("Zone Type", "")).strip().title()
            proximal = as_number(zone.get("Proximal"))
            distal = as_number(zone.get("Distal"))
            if pd.isna(proximal) or pd.isna(distal) or proximal <= 0 or distal <= 0:
                continue
            candidate = {
                "Timeframe": timeframe,
                "Proximal": float(proximal),
                "Distal": float(distal),
                "Freshness Score": zone.get("Forward Freshness Score", zone.get("Freshness Score")),
                "Strength Score": zone.get("Strength Score"),
                "Core Score": zone.get("Forward Core Score", zone.get("Core Score")),
                "Core Qualification": zone.get(
                    "Forward Core Qualification", zone.get("Core Qualification", "Not 7/7")
                ),
                "Test Status": zone.get("Test Status", "Unavailable"),
                "Pattern": zone.get("Pattern", ""),
                "Zone Date": zone.get("Zone Date"),
                "Zone Type": side,
            }
            zones_by_tf[timeframe].append(candidate)
            if side == "Demand" and distal < proximal:
                # Keep both approaching zones and zones currently containing price.
                # Pending Test zones must remain visible because an entry can be taken inside the zone.
                if distal <= price <= proximal:
                    candidate["Distance %"] = 0.0
                    candidate["Price Position"] = "Inside Demand Zone"
                    candidate["Entry Price"] = float(price)
                elif proximal < price:
                    candidate["Distance %"] = (price - proximal) / price * 100.0
                    candidate["Price Position"] = "Above Demand Zone"
                    candidate["Entry Price"] = float(proximal)
                else:
                    continue
                demand_candidates.append(candidate)
            elif side == "Supply" and price < proximal < distal:
                candidate["Distance %"] = (proximal - price) / price * 100.0
                supply_candidates.append(candidate)

    demand = min(demand_candidates, key=lambda zone: zone["Distance %"]) if demand_candidates else None
    daily_atr = timeframe_atr(prepared)
    daily_ema20 = ema_value(prepared["Close"], 20)
    daily_rsi14 = rsi_value(prepared["Close"], 14)
    if demand is None:
        demand_distance_pct = None
        demand_distance_atr = None
        demand_proximity = "No Demand Zone"
    elif demand.get("Price Position") == "Inside Demand Zone":
        demand_distance_pct = 0.0
        demand_distance_atr = 0.0
        demand_proximity = "Inside Demand"
    else:
        _distance_price = max(float(price) - float(demand["Proximal"]), 0.0)
        demand_distance_pct = (
            _distance_price / float(demand["Proximal"]) * 100.0
            if float(demand["Proximal"]) > 0 else None
        )
        demand_distance_atr = (
            _distance_price / daily_atr
            if pd.notna(daily_atr) and daily_atr > 0 else None
        )
        if demand_distance_atr is None:
            demand_proximity = "Unavailable"
        elif demand_distance_atr <= 0.5:
            demand_proximity = "Very Near"
        elif demand_distance_atr <= 1.0:
            demand_proximity = "Near"
        elif demand_distance_atr <= 2.0:
            demand_proximity = "Moderate"
        elif demand_distance_atr <= 3.0:
            demand_proximity = "Far"
        else:
            demand_proximity = "Very Far"
    daily_demand_candidates = [zone for zone in demand_candidates if zone.get("Timeframe") == "Daily"]
    daily_demand = min(daily_demand_candidates, key=lambda zone: zone["Distance %"]) if daily_demand_candidates else None
    supply = min(supply_candidates, key=lambda zone: zone["Distance %"]) if supply_candidates else None
    weekly_frame = get_resampled(prepared, "Weekly")
    monthly_frame = get_resampled(prepared, "Monthly")
    weekly_location = higher_timeframe_location(
        daily_demand,
        zones_by_tf.get("Weekly", []),
        timeframe_atr(weekly_frame),
    )
    monthly_location = higher_timeframe_location(
        daily_demand,
        zones_by_tf.get("Monthly", []),
        timeframe_atr(monthly_frame),
    )
    overall_location = overall_location_assessment(
        weekly_location["Location"], monthly_location["Location"]
    )
    entry = demand["Entry Price"] if demand else np.nan
    stop = demand["Distal"] if demand else np.nan
    target = supply["Proximal"] if supply else np.nan
    risk = entry - stop if pd.notna(entry) and pd.notna(stop) else np.nan
    reward = target - entry if pd.notna(entry) and pd.notna(target) else np.nan
    rr = reward / risk if pd.notna(risk) and pd.notna(reward) and risk > 0 and reward > 0 else np.nan

    return {
        "Share": symbol,
        "Current Price": float(price),
        "Demand TF": demand["Timeframe"] if demand else "Not Found",
        "Demand Zone": f'{demand["Distal"]:.2f} – {demand["Proximal"]:.2f}' if demand else "Not Found",
        "Demand Distance (%)": round(float(demand_distance_pct), 2) if demand_distance_pct is not None else None,
        "Demand Distance (ATR)": round(float(demand_distance_atr), 3) if demand_distance_atr is not None else None,
        "Demand Proximity": demand_proximity,
        "EMA 20": round(float(daily_ema20), 4) if pd.notna(daily_ema20) else None,
        "RSI 14": round(float(daily_rsi14), 2) if pd.notna(daily_rsi14) else None,
        "Price Position": demand.get("Price Position") if demand else "No Demand Zone",
        "Demand Test Status": demand.get("Test Status") if demand else "No Demand Zone",
        "Weekly Location": weekly_location["Location"],
        "Weekly Demand Distance (ATR)": weekly_location["Demand Distance ATR"],
        "Weekly Supply Distance (ATR)": weekly_location["Supply Distance ATR"],
        "Monthly Location": monthly_location["Location"],
        "Monthly Demand Distance (ATR)": monthly_location["Demand Distance ATR"],
        "Monthly Supply Distance (ATR)": monthly_location["Supply Distance ATR"],
        "Overall Location Assessment": overall_location,
        "Supply Test Status": supply.get("Test Status") if supply else "No Supply Zone",
        "Freshness Score": demand.get("Freshness Score") if demand else None,
        "Strength Score": demand.get("Strength Score") if demand else None,
        "Core Score": demand.get("Core Score") if demand else None,
        "Core Qualification": demand.get("Core Qualification") if demand else "No Demand Zone",
        "Test Status": demand.get("Test Status") if demand else None,
        "Entry": entry,
        "Stop Loss Reference (Distal)": stop,
        "Entry Distance %": demand.get("Distance %") if demand else None,
        "Supply TF": supply["Timeframe"] if supply else "Not Found",
        "Supply Zone": f'{supply["Proximal"]:.2f} – {supply["Distal"]:.2f}' if supply else "Not Found",
        "Target": target,
        "Risk %": risk / entry * 100.0 if pd.notna(risk) and pd.notna(entry) and entry > 0 else None,
        "Reward %": reward / entry * 100.0 if pd.notna(reward) and pd.notna(entry) and entry > 0 else None,
        "Risk:Reward": rr,
        "Scan Status": "Complete",
        "_Core Qualified": bool(demand and str(demand.get("Core Qualification", "")) == "7/7 Qualified"),
    }


def load_job(client):
    jobs = client.table("market_smc_scan_jobs").select("*").eq(
        "status", "queued"
    ).order("created_at").limit(1).execute().data or []
    if jobs:
        return jobs[0]

    cutoff = (datetime.now(timezone.utc) - timedelta(minutes=STALE_JOB_MINUTES)).isoformat()
    stale = client.table("market_smc_scan_jobs").select("*").eq(
        "status", "running"
    ).lt("updated_at", cutoff).order("updated_at").limit(1).execute().data or []
    return stale[0] if stale else None


def update_job(client, job_id, values):
    values["updated_at"] = utc_now()
    client.table("market_smc_scan_jobs").update(values).eq("id", job_id).execute()


def run_once():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    client = get_client()
    job = load_job(client)
    if not job:
        logging.info("No queued Market-wide SMC scan job.")
        return

    job_id = job["id"]
    now = utc_now()
    claim = client.table("market_smc_scan_jobs").update({
        "status": "running",
        "started_at": job.get("started_at") or now,
        "last_error": None,
        "updated_at": now,
    }).eq("id", job_id).in_("status", ["queued", "running"]).execute()
    if not claim.data:
        logging.info("Job %s was claimed by another runner.", job_id)
        return

    try:
        symbols = [str(value).strip().upper() for value in (job.get("symbols") or []) if str(value).strip()]
        total = len(symbols)
        if total == 0:
            raise RuntimeError("Scan Job-এ কোনো active Share নেই।")
        update_job(client, job_id, {"total_symbols": total})

        previous = client.table("market_smc_scan_results").select(
            "symbol,result_payload"
        ).eq("job_id", job_id).range(0, 999).execute().data or []
        completed_symbols = {row["symbol"] for row in previous}
        quote_map = fetch_live_quote_map()
        logging.info(
            "Starting job %s: %s shares; %s already completed.",
            job_id, total, len(completed_symbols)
        )

        records = [row["result_payload"] for row in previous]
        errors = [
            f'{row.get("symbol")}: {row.get("result_payload", {}).get("Scan Status", "Error")}'
            for row in previous
            if str(row.get("result_payload", {}).get("Scan Status", "")).startswith("Error")
        ]
        history_count = sum(
            1 for row in records if row.get("Scan Status") == "Complete"
        )
        no_history_count = sum(
            1 for row in records if row.get("Scan Status") in ("Historical Data নেই", "Valid History নেই")
        )
        no_quote_count = sum(1 for row in records if row.get("Scan Status") == "Live Price নেই")

        processed = len(completed_symbols)
        for symbol in symbols:
            if symbol in completed_symbols:
                continue
            try:
                result = scan_symbol(symbol, quote_map.get(symbol, np.nan), client)
            except Exception as error:
                message = f"{symbol}: {str(error)[:160]}"
                errors.append(message)
                result = empty_result(symbol, as_number(quote_map.get(symbol)), f"Error: {str(error)[:100]}")

            safe_result = json_safe(result)
            client.table("market_smc_scan_results").upsert({
                "job_id": job_id,
                "symbol": symbol,
                "result_payload": safe_result,
                "updated_at": utc_now(),
            }, on_conflict="job_id,symbol").execute()

            records.append(safe_result)
            processed += 1
            if safe_result.get("Scan Status") == "Complete":
                history_count += 1
            elif safe_result.get("Scan Status") in ("Historical Data নেই", "Valid History নেই"):
                no_history_count += 1
            elif safe_result.get("Scan Status") == "Live Price নেই":
                no_quote_count += 1

            if processed % PROGRESS_WRITE_EVERY == 0 or processed == total:
                update_job(client, job_id, {
                    "completed_symbols": processed,
                    "history_count": history_count,
                    "no_history_count": no_history_count,
                    "no_quote_count": no_quote_count,
                    "error_count": len(errors),
                    "error_examples": json_safe(errors[:5]),
                })
                logging.info("Job %s progress %s/%s", job_id, processed, total)

        update_job(client, job_id, {
            "status": "completed",
            "completed_symbols": total,
            "history_count": history_count,
            "no_history_count": no_history_count,
            "no_quote_count": no_quote_count,
            "error_count": len(errors),
            "error_examples": json_safe(errors[:5]),
            "completed_at": utc_now(),
            "last_error": None,
        })
        logging.info("Job %s completed. errors=%s", job_id, len(errors))
    except Exception as error:
        logging.exception("Background SMC scan job failed: %s", error)
        update_job(client, job_id, {
            "status": "failed",
            "last_error": str(error)[:1000],
            "completed_at": utc_now(),
        })
        raise


if __name__ == "__main__":
    run_once()
