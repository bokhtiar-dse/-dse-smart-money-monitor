"""Stage-by-stage, causal diagnostics for bullish SMC backtest signals."""
import pandas as pd


def _known_7of7_demand(signal_date, ob_low, ob_high, zones):
    required = {"Zone Type", "Zone Date", "Proximal", "Distal", "Core Qualification"}
    if zones is None or zones.empty or not required.issubset(zones.columns):
        return False, None
    z = zones.copy()
    z["_zone_date"] = pd.to_datetime(z["Zone Date"], utc=True, errors="coerce")
    known = z.loc[
        z["Zone Type"].eq("Demand")
        & z["Core Qualification"].eq("7/7 Qualified")
        & z["_zone_date"].le(signal_date)
    ]
    for idx, zone in known.iterrows():
        low, high = sorted((float(zone["Proximal"]), float(zone["Distal"])))
        if max(low, float(ob_low)) <= min(high, float(ob_high)):
            return True, idx
    return False, None


def build_signal_rejection_audit(engine_result, zones, sweep_window=10,
                                 displacement_multiple=1.25):
    """Return one row per bullish internal BOS/CHoCH and cumulative stage counts.

    Stages are sequential and mutually exclusive at the first rejection point.
    This function deliberately does not alter entries, exits, or the backtest.
    """
    x = engine_result.get("ohlcv", pd.DataFrame()).copy().reset_index(drop=True)
    internal = engine_result.get("internal_structure", pd.DataFrame())
    obs = engine_result.get("internal_order_blocks", pd.DataFrame())
    sweeps = engine_result.get("liquidity_sweeps", pd.DataFrame())

    empty_cols = [
        "Signal Date", "Structure", "Displacement Pass", "Recent Sweep Pass",
        "Internal Bullish OB Pass", "7/7 Demand Match", "First Rejection Stage",
        "Rejection Reason", "Sweep Date", "OB Date", "OB Low", "OB High",
        "Next Session Available",
    ]
    if x.empty or internal.empty:
        return pd.DataFrame(columns=empty_cols), {
            "bullish_structure_events": 0, "displacement_pass": 0,
            "recent_sweep_pass": 0, "bullish_internal_ob_pass": 0,
            "complete_smc_setups": 0, "demand_7of7_match": 0,
            "no_next_session": 0,
        }

    x["Date"] = pd.to_datetime(x["Date"], utc=True, errors="coerce")
    x["Range"] = pd.to_numeric(x["High"], errors="coerce") - pd.to_numeric(x["Low"], errors="coerce")
    x["Body"] = (pd.to_numeric(x["Close"], errors="coerce") - pd.to_numeric(x["Open"], errors="coerce")).abs()
    avg_range = x["Range"].rolling(20, min_periods=10).mean()
    date_to_index = {pd.Timestamp(d): i for i, d in enumerate(x["Date"])}
    sweep_dates = []
    if not sweeps.empty and {"Date", "Type"}.issubset(sweeps.columns):
        sweep_dates = [
            pd.Timestamp(d) for d in sweeps.loc[
                sweeps["Type"].eq("Bullish Liquidity Sweep"), "Date"
            ] if pd.notna(d)
        ]
    ob_by_break = {}
    if not obs.empty and {"Side", "Stream", "Break Date", "Low", "High"}.issubset(obs.columns):
        bull_obs = obs.loc[obs["Side"].eq("Bullish OB") & obs["Stream"].eq("Internal")]
        for _, ob in bull_obs.iterrows():
            key = pd.Timestamp(ob["Break Date"])
            ob_by_break.setdefault(key, []).append(ob)

    events = internal.loc[
        internal["Structure"].isin(["BOS", "CHoCH"])
        & internal["Direction"].eq("Bullish")
    ]
    rows = []
    counts = {
        "bullish_structure_events": int(len(events)),
        "displacement_pass": 0, "recent_sweep_pass": 0,
        "bullish_internal_ob_pass": 0, "complete_smc_setups": 0,
        "demand_7of7_match": 0, "no_next_session": 0,
    }
    for _, event in events.iterrows():
        signal_date = pd.Timestamp(event["Date"])
        i = date_to_index.get(signal_date)
        reason = None
        disp_ok = sweep_ok = ob_ok = zone_ok = False
        sweep_date = ob_date = ob_low = ob_high = None
        next_available = bool(i is not None and i < len(x) - 1)

        if i is None:
            reason = "Structure date not found in validated OHLCV"
        elif i >= len(x) - 1:
            counts["no_next_session"] += 1
            reason = "No next-session candle for entry"
        else:
            bar = x.iloc[i]
            rng = float(bar["Range"])
            body_ratio = float(bar["Body"] / rng) if rng > 0 else 0.0
            disp_ok = bool(
                float(bar["Close"]) > float(bar["Open"])
                and pd.notna(avg_range.iloc[i])
                and rng >= float(displacement_multiple) * float(avg_range.iloc[i])
                and body_ratio >= 0.55
            )
            if disp_ok:
                counts["displacement_pass"] += 1
                recent = [
                    d for d in sweep_dates
                    if d in date_to_index
                    and 0 <= i - date_to_index[d] <= int(sweep_window)
                ]
                sweep_ok = bool(recent)
                if sweep_ok:
                    counts["recent_sweep_pass"] += 1
                    sweep_date = max(recent, key=lambda d: date_to_index[d])
                    candidates = ob_by_break.get(signal_date, [])
                    ob_ok = bool(candidates)
                    if ob_ok:
                        counts["bullish_internal_ob_pass"] += 1
                        ob = candidates[-1]
                        ob_date = pd.Timestamp(ob["Date"])
                        ob_low, ob_high = float(ob["Low"]), float(ob["High"])
                        zone_ok, _ = _known_7of7_demand(
                            signal_date, ob_low, ob_high, zones
                        )
                        counts["complete_smc_setups"] += 1
                        if zone_ok:
                            counts["demand_7of7_match"] += 1
                    else:
                        reason = "No bullish Internal OB linked to this break date"
                else:
                    reason = f"No bullish liquidity sweep within prior {int(sweep_window)} candles"
            else:
                reason = (
                    "Displacement failed: needs bullish candle, range >= "
                    f"{float(displacement_multiple):.2f}x 20-bar average, and body/range >= 55%"
                )

        if reason is None and not ob_ok:
            reason = "No matching Internal Bullish OB"
        first_stage = (
            "OHLCV/date validation" if i is None else
            "Next-session availability" if i >= len(x) - 1 else
            "Displacement" if not disp_ok else
            "Recent bullish sweep" if not sweep_ok else
            "Internal bullish OB" if not ob_ok else
            "Passed SMC setup filters"
        )
        rows.append({
            "Signal Date": signal_date,
            "Structure": str(event["Structure"]),
            "Displacement Pass": disp_ok,
            "Recent Sweep Pass": sweep_ok,
            "Internal Bullish OB Pass": ob_ok,
            "7/7 Demand Match": zone_ok,
            "First Rejection Stage": first_stage,
            "Rejection Reason": reason or "Passed SMC setup filters",
            "Sweep Date": sweep_date, "OB Date": ob_date,
            "OB Low": ob_low, "OB High": ob_high,
            "Next Session Available": next_available,
        })

    return pd.DataFrame(rows, columns=empty_cols), counts
