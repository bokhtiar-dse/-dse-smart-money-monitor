import numpy as np
import pandas as pd
import pytest

from trend_momentum_liquidity_engine import add_indicators, run_trend_momentum_liquidity


def sample_ohlcv(n=220):
    dates = pd.bdate_range("2024-01-01", periods=n, tz="UTC")
    close = np.empty(n, dtype=float)
    close[:55] = 100.0 + np.sin(np.arange(55) / 3.0)
    for i in range(55, n):
        # Strong sustained trend followed by a controlled pullback.
        if i < 155:
            close[i] = close[i - 1] * 1.006
        else:
            close[i] = close[i - 1] * (0.992 if i < 170 else 1.001)
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) * 1.012
    low = np.minimum(open_, close) * 0.988
    volume = np.full(n, 100_000.0)
    volume[::13] = 350_000.0
    return pd.DataFrame({
        "Date": dates, "Open": open_, "High": high, "Low": low,
        "Close": close, "Volume": volume,
    })


def test_indicators_and_engine_run_without_lookahead_fields():
    data = sample_ohlcv()
    indicators = add_indicators(data)
    assert {"EMA 20", "EMA 50", "MACD", "MACD Signal", "ATR 14",
            "Average Volume 20", "Turnover", "Entry Signal", "Exit Signal"}.issubset(indicators.columns)
    result = run_trend_momentum_liquidity(data, fee_pct_per_side=0.40)
    assert result["data_audit"]["valid_rows"] == len(data)
    assert result["diagnostics"]["status"] == "OK"
    trades = result["trades"]
    if not trades.empty:
        assert (pd.to_datetime(trades["Entry Date"]) > pd.to_datetime(trades["Signal Date"])).all()
        assert (pd.to_datetime(trades["Exit Date"]) >= pd.to_datetime(trades["Entry Date"])).all()
        assert trades["Direction"].eq("Bullish").all()
        assert (trades["Entry"] > trades["Initial Stop"]).all()
        assert trades["Exit Reason"].notna().all()


def test_duplicate_dates_are_rejected_not_silently_deduplicated():
    data = sample_ohlcv(80)
    data.loc[1, "Date"] = data.loc[0, "Date"]
    with pytest.raises(ValueError, match="Duplicate dates"):
        add_indicators(data)


def test_invalid_ohlcv_rows_are_counted_and_excluded_without_repair():
    data = sample_ohlcv(80)
    data.loc[10, "High"] = data.loc[10, "Low"] - 1
    result = run_trend_momentum_liquidity(data)
    assert result["data_audit"]["invalid_rows"] == 1
    assert result["data_audit"]["valid_rows"] == 79
