"""Independent post-detection Supply/Demand zone lifecycle validation.

This module consumes existing Core SMC zone output and OHLCV data.
It does not change zone detection, scoring, test status, or Core SMC rules.
"""
from __future__ import annotations

import pandas as pd


def apply_zone_lifecycle(zones: pd.DataFrame, ohlcv: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of detected zones with separate close-based lifecycle fields.

    Demand invalidates on a candle close below Distal; Supply invalidates
    on a candle close above Distal. A wick through Distal alone is ignored.
    Only candles strictly after Zone Date are checked.
    """
    if zones is None:
        return pd.DataFrame()
    result = zones.copy()
    result["Lifecycle Status"] = "Not Evaluated"
    result["Invalidation Date"] = pd.Series(index=result.index, dtype="datetime64[ns, UTC]")
    result["Invalidation Reason"] = None

    required_zone = {"Zone Type", "Zone Date", "Distal"}
    required_ohlcv = {"Date", "Close"}
    if result.empty or not required_zone.issubset(result.columns):
        return result
    if ohlcv is None or ohlcv.empty or not required_ohlcv.issubset(ohlcv.columns):
        return result

    candles = ohlcv[["Date", "Close"]].copy()
    candles["Date"] = pd.to_datetime(candles["Date"], errors="coerce", utc=True)
    candles["Close"] = pd.to_numeric(candles["Close"], errors="coerce")
    candles = candles.dropna(subset=["Date", "Close"]).sort_values("Date")

    for idx, zone in result.iterrows():
        side = str(zone.get("Zone Type", "")).strip().title()
        try:
            distal = float(zone.get("Distal"))
            zone_date = pd.to_datetime(zone.get("Zone Date"), errors="coerce", utc=True)
        except (TypeError, ValueError):
            continue
        if side not in {"Demand", "Supply"} or pd.isna(zone_date) or pd.isna(distal):
            continue

        later = candles[candles["Date"] > zone_date]
        result.at[idx, "Lifecycle Status"] = "Active"
        if later.empty:
            continue

        if side == "Demand":
            broken = later[later["Close"] < distal]
            reason = "Close below Distal"
        else:
            broken = later[later["Close"] > distal]
            reason = "Close above Distal"

        if not broken.empty:
            first_break = broken.iloc[0]
            result.at[idx, "Lifecycle Status"] = "Invalidated"
            result.at[idx, "Invalidation Date"] = first_break["Date"]
            result.at[idx, "Invalidation Reason"] = reason

    return result
