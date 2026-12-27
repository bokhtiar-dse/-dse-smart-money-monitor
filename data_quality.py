"""Non-destructive DSE historical data quality utilities.

Raw OHLCV archives are never modified. Only verified metadata is applied
to a copy used for analysis.
"""
from __future__ import annotations

import pandas as pd

DATE_COLUMNS = ("Date", "date", "datetime", "timestamp")
REQUIRED_METADATA_COLUMNS = {
    "symbol", "event_date", "event_type", "status", "source_url", "notes"
}


def _date_column(df: pd.DataFrame, date_col: str | None = None) -> str:
    if date_col and date_col in df.columns:
        return date_col
    for col in DATE_COLUMNS:
        if col in df.columns:
            return col
    raise ValueError("No recognized date column found in OHLCV data.")


def _load_metadata(metadata, required_columns):
    if metadata is None:
        # pandas requires an ordered sequence for the columns argument; callers
        # intentionally pass sets for membership validation.
        return pd.DataFrame(columns=sorted(required_columns))
    if isinstance(metadata, pd.DataFrame):
        frame = metadata.copy()
    else:
        frame = pd.read_csv(metadata)
    missing = required_columns - set(frame.columns)
    if missing:
        raise ValueError("Metadata missing columns: " + ", ".join(sorted(missing)))
    return frame


def prepare_analysis_data(raw_df: pd.DataFrame, symbol: str,
                          corporate_actions=None, suspensions=None,
                          date_col: str | None = None):
    """Return (analysis_df, audit); only verified metadata changes eligibility."""
    if raw_df is None or raw_df.empty:
        return pd.DataFrame() if raw_df is None else raw_df.copy(), {
            "raw_rows": 0, "analysis_rows": 0, "excluded_conversion_rows": 0,
            "excluded_suspension_rows": 0, "unverified_metadata_rows": 0
        }

    frame = raw_df.copy()
    col = _date_column(frame, date_col)
    frame["_analysis_date"] = pd.to_datetime(frame[col], errors="coerce").dt.date
    frame = frame.loc[frame["_analysis_date"].notna()].copy()
    symbol = str(symbol).strip().upper()

    actions = _load_metadata(
        corporate_actions,
        {"symbol", "effective_date", "action_type", "status", "source_url", "notes"}
    )
    actions["symbol"] = actions["symbol"].astype(str).str.strip().str.upper()
    actions = actions[(actions["symbol"] == symbol) &
                      (actions["action_type"].astype(str).str.lower() == "face_value_to_10")]

    unverified_action_count = int(
        (actions["status"].astype(str).str.lower() != "verified").sum()
    )
    verified_actions = actions[actions["status"].astype(str).str.lower() == "verified"].copy()
    verified_actions["effective_date"] = pd.to_datetime(
        verified_actions["effective_date"], errors="coerce"
    ).dt.date
    verified_dates = verified_actions["effective_date"].dropna()
    cutoff = min(verified_dates) if not verified_dates.empty else None

    before = len(frame)
    if cutoff is not None:
        frame = frame[frame["_analysis_date"] >= cutoff].copy()
    conversion_excluded = before - len(frame)

    suspension = _load_metadata(
        suspensions,
        {"symbol", "start_date", "end_date", "status", "source_url", "notes"}
    )
    suspension["symbol"] = suspension["symbol"].astype(str).str.strip().str.upper()
    suspension = suspension[suspension["symbol"] == symbol].copy()
    unverified_suspension_count = int(
        (suspension["status"].astype(str).str.lower() != "verified").sum()
    )
    suspension = suspension[
        suspension["status"].astype(str).str.lower() == "verified"
    ].copy()

    suspension_excluded = 0
    for _, event in suspension.iterrows():
        start = pd.to_datetime(event["start_date"], errors="coerce")
        end = pd.to_datetime(event["end_date"], errors="coerce")
        if pd.isna(start):
            continue
        start_date = start.date()
        end_date = end.date() if not pd.isna(end) else start_date
        old_len = len(frame)
        frame = frame[~frame["_analysis_date"].between(start_date, end_date)].copy()
        suspension_excluded += old_len - len(frame)

    audit = {
        "raw_rows": len(raw_df),
        "analysis_rows": len(frame),
        "face_value_cutoff": str(cutoff) if cutoff else "Not applied (no verified event)",
        "excluded_conversion_rows": conversion_excluded,
        "excluded_suspension_rows": suspension_excluded,
        "unverified_metadata_rows": unverified_action_count + unverified_suspension_count
    }
    frame = frame.drop(columns=["_analysis_date"])
    return frame.sort_values(col).reset_index(drop=True), audit


def audit_trading_gaps(df: pd.DataFrame, holidays=None, suspensions=None,
                       symbol: str | None = None, date_col: str | None = None):
    """Classify dates between candles; never fills or fabricates candles."""
    if df is None or df.empty:
        return pd.DataFrame(columns=["date", "classification"])
    col = _date_column(df, date_col)
    dates = pd.to_datetime(df[col], errors="coerce").dropna().dt.normalize()
    if dates.empty:
        return pd.DataFrame(columns=["date", "classification"])

    holiday_df = _load_metadata(
        holidays, {"date", "status", "source_url", "notes"}
    )
    holiday_set = set(pd.to_datetime(
        holiday_df.loc[holiday_df["status"].astype(str).str.lower() == "verified", "date"],
        errors="coerce"
    ).dropna().dt.date)

    suspension_df = _load_metadata(
        suspensions, {"symbol", "start_date", "end_date", "status", "source_url", "notes"}
    )
    if symbol:
        suspension_df = suspension_df[
            suspension_df["symbol"].astype(str).str.strip().str.upper()
            == str(symbol).strip().upper()
        ]
    suspension_df = suspension_df[
        suspension_df["status"].astype(str).str.lower() == "verified"
    ]

    suspended = set()
    for _, row in suspension_df.iterrows():
        start = pd.to_datetime(row["start_date"], errors="coerce")
        end = pd.to_datetime(row["end_date"], errors="coerce")
        if pd.isna(start):
            continue
        end = end if not pd.isna(end) else start
        suspended.update(pd.date_range(start.normalize(), end.normalize(), freq="D").date)

    observed = set(dates.dt.date)
    all_days = pd.date_range(dates.min(), dates.max(), freq="D")
    rows = []
    for day in all_days:
        d = day.date()
        if d in observed:
            continue
        if day.weekday() in (4, 5):
            continue
        if d in holiday_set:
            kind = "verified_exchange_holiday"
        elif d in suspended:
            kind = "verified_symbol_suspension"
        elif day.weekday() <= 3:
            kind = "candidate_missing_candle"
        else:
            continue
        rows.append({"date": d.isoformat(), "classification": kind})
    return pd.DataFrame(rows, columns=["date", "classification"])
