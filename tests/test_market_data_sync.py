import pandas as pd

from market_data_sync import normalize_dse_history, valid_ohlcv_mask


def test_normalize_historical_frame_with_date_index():
    source = pd.DataFrame(
        {
            "symbol": ["SQURPHARMA", "BATBC"],
            "open": [210.0, 300.0],
            "high": [215.0, 305.0],
            "low": [208.0, 298.0],
            "close": [214.0, 302.0],
            "volume": [1000, 2000],
        },
        index=pd.Index(["2026-12-24", "2026-12-27"], name="date"),
    )
    result = normalize_dse_history(source)
    assert list(result.columns) == [
        "Date", "Symbol", "Open", "High", "Low", "Close", "Volume"
    ]
    assert result["Date"].tolist() == ["2026-12-24", "2026-12-27"]
    assert result["Symbol"].tolist() == ["SQURPHARMA", "BATBC"]


def test_normalize_fills_symbol_only_when_explicitly_provided():
    source = pd.DataFrame(
        {
            "date": ["2026-12-24"],
            "open": [10],
            "high": [12],
            "low": [9],
            "close": [11],
            "volume": [100],
        }
    )
    result = normalize_dse_history(source, default_symbol="GP")
    assert result.iloc[0]["Symbol"] == "GP"


def test_incomplete_ohlcv_rows_are_not_materialized():
    source = pd.DataFrame(
        {
            "date": ["2026-12-24"],
            "symbol": ["GP"],
            "open": [10],
            "high": [12],
            "low": [9],
            "close": [11],
            "volume": [None],
        }
    )
    assert normalize_dse_history(source).empty


def test_ohlcv_validator_rejects_impossible_candles():
    frame = pd.DataFrame(
        [
            {"Open": 10, "High": 12, "Low": 9, "Close": 11, "Volume": 100},
            {"Open": 10, "High": 9, "Low": 8, "Close": 11, "Volume": 100},
            {"Open": 10, "High": 12, "Low": 9, "Close": 11, "Volume": -1},
        ]
    )
    assert valid_ohlcv_mask(frame).tolist() == [True, False, False]
