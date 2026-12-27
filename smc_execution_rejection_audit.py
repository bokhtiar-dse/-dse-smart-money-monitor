"""Execution-stage rejection reasons matching the current long-only simulator."""
import numpy as np
import pandas as pd


def classify_execution_rejections(engine_result, event_audit, target_r=2.0,
                                  max_holding=30):
    x = engine_result.get("ohlcv", pd.DataFrame()).copy().reset_index(drop=True)
    if x.empty or event_audit is None or event_audit.empty:
        return {"complete_setups": 0, "position_occupied": 0,
                "invalid_entry_or_risk": 0, "execution_candidates": 0}

    x["Date"] = pd.to_datetime(x["Date"], utc=True, errors="coerce")
    date_to_index = {pd.Timestamp(d): i for i, d in enumerate(x["Date"])}
    setups = event_audit.loc[
        event_audit["First Rejection Stage"].eq("Passed SMC setup filters")
    ].sort_values("Signal Date")
    next_free = -1
    position_occupied = invalid = executable = 0

    for _, row in setups.iterrows():
        signal_i = date_to_index.get(pd.Timestamp(row["Signal Date"]))
        if signal_i is None:
            invalid += 1
            continue
        entry_i = signal_i + 1
        if entry_i >= len(x):
            invalid += 1
            continue
        if entry_i <= next_free:
            position_occupied += 1
            continue

        entry = float(x["Open"].iloc[entry_i])
        stop = float(row["OB Low"]) * 0.998
        risk = entry - stop
        if not np.isfinite(entry) or not np.isfinite(risk) or risk <= 0:
            invalid += 1
            continue

        target = entry + float(target_r) * risk
        last_i = min(len(x) - 1, entry_i + max(1, int(max_holding)) - 1)
        exit_i = None
        for j in range(entry_i, last_i + 1):
            bar = x.iloc[j]
            if float(bar["Open"]) <= stop or float(bar["Open"]) >= target:
                exit_i = j
                break
            hit_stop = float(bar["Low"]) <= stop
            hit_target = float(bar["High"]) >= target
            if hit_stop or hit_target:
                exit_i = j
                break
        if exit_i is None:
            exit_i = last_i
        next_free = exit_i
        executable += 1

    return {
        "complete_setups": int(len(setups)),
        "position_occupied": int(position_occupied),
        "invalid_entry_or_risk": int(invalid),
        "execution_candidates": int(executable),
    }
