"""Non-destructive corporate-action adjustment engine for DSE OHLCV.

Raw input is never mutated. Returns an adjusted copy and an audit table.
Supported actions: face-value denomination changes, bonus/stock dividends,
and cash dividends. Only rows marked status='verified' are applied.
"""
from __future__ import annotations

import pandas as pd

PRICE_COLUMNS = ("Open", "High", "Low", "Close")
VOLUME_COLUMNS = ("Volume",)
EVENT_COLUMNS = {
    "symbol", "ex_date", "action_type", "cash_amount", "bonus_percent",
    "new_face_value", "old_face_value", "status", "source_url", "notes",
}


def load_events(events):
    frame = events.copy() if isinstance(events, pd.DataFrame) else pd.read_csv(events)
    missing = EVENT_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError("Corporate-action file missing columns: " + ", ".join(sorted(missing)))
    frame["symbol"] = frame["symbol"].astype(str).str.strip().str.upper()
    frame["ex_date"] = pd.to_datetime(frame["ex_date"], errors="coerce")
    frame["action_type"] = frame["action_type"].astype(str).str.lower().str.strip()
    frame["status"] = frame["status"].astype(str).str.lower().str.strip()
    return frame


def adjust_ohlcv(raw_df: pd.DataFrame, symbol: str, events,
                 date_col: str = "Date", close_col: str = "Close"):
    """Adjust all pre-ex-date bars to the latest share basis; preserve raw_df.

    Cash dividend factor = (previous close - cash dividend) / previous close.
    Bonus factor = 1 / (1 + bonus_percent/100); volume factor = 1/factor.
    Face-value factor = new_face_value / old_face_value.
    """
    if raw_df is None or raw_df.empty:
        return (pd.DataFrame() if raw_df is None else raw_df.copy(),
                pd.DataFrame(columns=["ex_date", "action_type", "status", "applied", "factor", "note"]))
    if date_col not in raw_df.columns or close_col not in raw_df.columns:
        raise ValueError(f"Required columns not found: {date_col}, {close_col}")

    base = raw_df.copy()
    out = raw_df.copy()
    dates = pd.to_datetime(out[date_col], errors="coerce")
    if getattr(dates.dt, "tz", None) is not None:
        dates = dates.dt.tz_localize(None)
    out["_ca_date"] = dates
    event_frame = load_events(events)
    event_frame = event_frame[(event_frame.symbol == str(symbol).strip().upper())].copy()
    event_frame = event_frame.sort_values("ex_date", ascending=False)

    # Corporate-action factors are fractional. Keep the adjusted working copy
    # in float dtype so assigning scaled NumPy arrays never targets int64
    # columns (which raises on recent pandas versions). The caller's raw_df
    # remains untouched because out is an independent copy.
    for col in (*PRICE_COLUMNS, *VOLUME_COLUMNS):
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce").astype("float64")

    audit = []
    for _, event in event_frame.iterrows():
        ex_date = event.ex_date
        kind = event.action_type
        status = event.status
        if pd.isna(ex_date) or status != "verified":
            audit.append({"ex_date": str(ex_date.date()) if not pd.isna(ex_date) else "",
                          "action_type": kind, "status": status, "applied": False,
                          "factor": None, "note": "Skipped: event date missing or not verified"})
            continue

        before = out["_ca_date"] < ex_date
        factor = None
        volume_factor = 1.0
        note = ""

        if kind in ("bonus", "stock_dividend"):
            pct = pd.to_numeric(pd.Series([event.bonus_percent]), errors="coerce").iloc[0]
            if pd.isna(pct) or pct < 0:
                note = "Skipped: invalid bonus_percent"
            else:
                factor = 1.0 / (1.0 + float(pct) / 100.0)
                volume_factor = 1.0 / factor
                note = f"Bonus {pct:g}%"
        elif kind in ("face_value", "face_value_change"):
            old = pd.to_numeric(pd.Series([event.old_face_value]), errors="coerce").iloc[0]
            new = pd.to_numeric(pd.Series([event.new_face_value]), errors="coerce").iloc[0]
            if pd.isna(old) or pd.isna(new) or old <= 0 or new <= 0:
                note = "Skipped: invalid old/new face value"
            else:
                factor = float(new) / float(old)
                volume_factor = 1.0 / factor
                note = f"Face value {old:g} to {new:g}"
        elif kind in ("cash_dividend", "cash"):
            cash = pd.to_numeric(pd.Series([event.cash_amount]), errors="coerce").iloc[0]
            base_dates = pd.to_datetime(base[date_col], errors="coerce")
            if getattr(base_dates.dt, "tz", None) is not None:
                base_dates = base_dates.dt.tz_localize(None)
            prior = base.loc[base_dates < ex_date].copy()
            prior["_ca_date"] = base_dates.loc[prior.index]
            prior = prior.sort_values("_ca_date")
            if pd.isna(cash) or prior.empty:
                note = "Skipped: cash amount or pre-ex-date close unavailable"
            else:
                prev_close = pd.to_numeric(prior.iloc[-1][close_col], errors="coerce")
                if pd.isna(prev_close) or prev_close <= 0 or cash < 0 or cash >= prev_close:
                    note = "Skipped: invalid dividend/previous close"
                else:
                    factor = (float(prev_close) - float(cash)) / float(prev_close)
                    note = f"Cash dividend {cash:g}; previous close {float(prev_close):g}"
        else:
            note = "Skipped: unsupported action_type"

        if factor is not None and factor > 0 and before.any():
            for col in PRICE_COLUMNS:
                if col in out.columns:
                    out.loc[before, col] = pd.to_numeric(out.loc[before, col], errors="coerce") * factor
            for col in VOLUME_COLUMNS:
                if col in out.columns and volume_factor != 1.0:
                    out.loc[before, col] = pd.to_numeric(out.loc[before, col], errors="coerce") * volume_factor
            applied = True
        else:
            applied = False
            if not note:
                note = "No historical rows before ex-date"

        audit.append({"ex_date": ex_date.date().isoformat(), "action_type": kind,
                      "status": status, "applied": applied, "factor": factor, "note": note})

    out = out.drop(columns=["_ca_date"])
    return out, pd.DataFrame(audit)


def validate_ohlcv(df: pd.DataFrame):
    """Return rows with impossible OHLC ranges; does not repair or delete them."""
    required = {"Open", "High", "Low", "Close"}
    if not required.issubset(df.columns):
        return pd.DataFrame()
    x = df.copy()
    numeric = x[list(required)].apply(pd.to_numeric, errors="coerce")
    invalid = (numeric["High"] < numeric[["Open", "Low", "Close"]].max(axis=1)) | (
        numeric["Low"] > numeric[["Open", "High", "Close"]].min(axis=1))
    invalid |= (numeric <= 0).any(axis=1)
    return x.loc[invalid].copy()
