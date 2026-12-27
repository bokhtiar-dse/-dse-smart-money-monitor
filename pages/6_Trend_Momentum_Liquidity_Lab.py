import json
import streamlit as st
import pandas as pd
import streamlit.components.v1 as components

st.set_page_config(page_title="Trend + Momentum + Liquidity Lab", page_icon="📈", layout="wide")
st.title("📈 Trend + Momentum + Liquidity Lab")
st.caption("DSE Daily OHLCV-তে একটি আলাদা experimental long-only strategy পরীক্ষা। SMC Engine বা 7/7 Rule পরিবর্তন করে না।")

from trend_momentum_liquidity_engine import run_trend_momentum_liquidity
from storage import storage_status, get_symbols_with_history, load_supabase_history, load_r2_history
from data_quality import prepare_analysis_data
from corporate_action_engine import adjust_ohlcv


def _copy_button(frame, key):
    if frame is None or frame.empty:
        return
    payload = json.dumps(frame.to_csv(index=False))
    html = f"""
    <button id="copy-{key}" style="padding:6px 14px;border:1px solid #888;border-radius:6px;background:transparent;cursor:pointer;">📋 Copy table</button>
    <span id="status-{key}" style="margin-left:10px;font-size:13px;"></span>
    <script>
    const csv = {payload};
    const btn = document.getElementById("copy-{key}");
    const status = document.getElementById("status-{key}");
    btn.addEventListener("click", async () => {{
      try {{
        if (navigator.clipboard && window.isSecureContext) await navigator.clipboard.writeText(csv);
        else {{
          const area = document.createElement("textarea"); area.value = csv;
          document.body.appendChild(area); area.select();
          const ok = document.execCommand("copy"); area.remove();
          if (!ok) throw new Error("copy failed");
        }}
        status.textContent = "Copied!";
      }} catch (e) {{ status.textContent = "Copy failed"; }}
    }});
    </script>
    """
    components.html(html, height=42)


current = st.session_state.get("historical_data")
if not isinstance(current, pd.DataFrame):
    current = pd.DataFrame()
current_symbol = str(st.session_state.get("selected_symbol", "") or "")

st.subheader("📥 Load Share Historical Data")
try:
    storage = storage_status()
    symbols = sorted(set(get_symbols_with_history())) if storage.get("supabase") else []
except Exception as exc:
    storage, symbols = {"supabase": False, "r2": False}, []
    st.warning(f"Stored share list পাওয়া যায়নি: {exc}")

if current_symbol and current_symbol not in symbols:
    symbols.append(current_symbol)
    symbols = sorted(set(symbols))

c1, c2 = st.columns([2, 1])
with c1:
    if symbols:
        default = symbols.index(current_symbol) if current_symbol in symbols else 0
        selected = st.selectbox("Share / Trading Code", symbols, index=default, key="tml_symbol")
    else:
        selected = st.text_input("Share / Trading Code", value=current_symbol or "1JANATAMF", key="tml_symbol_manual").strip().upper()
with c2:
    st.write("")
    load_clicked = st.button("📥 Load Historical Data", use_container_width=True, key="tml_load")

if load_clicked:
    symbol = str(selected).strip().upper()
    try:
        with st.spinner(f"{symbol}: Historical Data load হচ্ছে..."):
            history = pd.DataFrame()
            source = None
            if storage.get("supabase"):
                history = load_supabase_history(symbol)
                if not history.empty:
                    source = "Supabase"
            if history.empty and storage.get("r2"):
                history = load_r2_history(symbol)
                if not history.empty:
                    source = "Backblaze B2"
            if history.empty:
                raise ValueError("Supabase / Backblaze B2-তে Historical Data পাওয়া যায়নি।")
            history = history.copy()
            history["Date"] = pd.to_datetime(history["Date"], utc=True, errors="coerce")
            for col in ["Open", "High", "Low", "Close", "Volume"]:
                history[col] = pd.to_numeric(history[col], errors="coerce")
            required = ["Date", "Open", "High", "Low", "Close", "Volume"]
            if history[required].isna().any().any():
                raise ValueError("Missing / non-numeric OHLCV আছে; data silently সংশোধন করা হয়নি।")
            if history["Date"].duplicated().any():
                raise ValueError("Duplicate Date পাওয়া গেছে; আগে audit প্রয়োজন।")
            if (history["Volume"] < 0).any():
                raise ValueError("Negative Volume পাওয়া গেছে।")
            invalid = (
                (history["High"] < history[["Open", "Low", "Close"]].max(axis=1))
                | (history["Low"] > history[["Open", "High", "Close"]].min(axis=1))
                | (history["High"] < history["Low"])
                | (history[["Open", "High", "Low", "Close"]] <= 0).any(axis=1)
            )
            invalid_rows = history.loc[invalid].copy()
            valid = history.loc[~invalid].copy().sort_values("Date").reset_index(drop=True)
            if valid.empty:
                raise ValueError("কোনো structurally valid OHLCV candle নেই।")
            valid, _ = prepare_analysis_data(valid, symbol, corporate_actions=None,
                                              suspensions="data/suspensions.csv", date_col="Date")
            valid, _ = adjust_ohlcv(valid, symbol, events="data/corporate_action_events.csv",
                                    date_col="Date", close_col="Close")
            if valid.empty:
                raise ValueError("Verified metadata প্রয়োগের পর valid candle অবশিষ্ট নেই।")
            st.session_state.historical_data = valid.copy()
            st.session_state.raw_historical_data = history.copy()
            st.session_state.selected_symbol = symbol
            st.session_state.tml_invalid_rows = invalid_rows
            st.session_state.pop("tml_result", None)
            st.success(f"{symbol}: {source} থেকে {len(valid):,} valid candles load হয়েছে।")
            st.caption(f"Source rows: {len(history):,} | Invalid source candles excluded without correction: {len(invalid_rows):,} | {valid['Date'].min().date()} – {valid['Date'].max().date()}")
    except Exception as exc:
        st.error(f"Historical Data load failed: {exc}")

df = st.session_state.get("historical_data")
symbol = str(st.session_state.get("selected_symbol", "DSE"))
if not isinstance(df, pd.DataFrame) or df.empty:
    st.info("উপরে Share নির্বাচন করে Load Historical Data চাপুন, অথবা Main Dashboard থেকে আগে load করা data ব্যবহার করুন।")
    st.stop()

st.subheader(f"Selected Share: {symbol}")
st.markdown("""
**Entry (সব শর্ত একসঙ্গে):**
- EMA 20 > EMA 50 এবং Close > EMA 20
- MACD line > Signal line এবং Histogram > 0
- Volume > 20-session average Volume
- Turnover (Close × Volume) > 20-session average Turnover

**Exit:** Close < EMA 20, অথবা bearish MACD cross, অথবা EMA 20 < EMA 50 — পরের session-এর Open-এ।
**Risk:** Entry-র আগের signal candle-এর ATR(14) × stop multiplier দিয়ে initial stop; intraday stop ও gap-stop সক্রিয়।
**Execution:** Long-only, এক সময়ে একটি position, কোনো short selling নেই; fixed target নেই।
""")

p1, p2, p3, p4 = st.columns(4)
with p1:
    max_holding = st.number_input("Maximum Holding Sessions", 1, 180, 30, key="tml_max_hold")
with p2:
    fee = st.number_input("Brokerage + Fees per Side (%)", 0.0, 2.0, 0.40, 0.05, key="tml_fee")
with p3:
    atr_mult = st.number_input("ATR Stop Multiplier", 0.5, 6.0, 2.0, 0.25, key="tml_atr")
with p4:
    risk_pct = st.number_input("Equity Risk per Trade (%)", 0.1, 5.0, 1.0, 0.1, key="tml_risk")

if st.button("▶ Run Trend + Momentum + Liquidity Test", type="primary", key="tml_run"):
    try:
        with st.spinner(f"{symbol}: indicators ও historical backtest চলছে..."):
            result = run_trend_momentum_liquidity(
                df, max_holding=int(max_holding), fee_pct_per_side=float(fee),
                atr_stop_multiple=float(atr_mult), risk_pct_per_trade=float(risk_pct)
            )
        st.session_state.tml_result = result
        st.session_state.tml_result_symbol = symbol
        st.success("Backtest calculation সম্পন্ন হয়েছে।")
    except Exception as exc:
        st.exception(exc)

result = st.session_state.get("tml_result")
if result is not None and st.session_state.get("tml_result_symbol") == symbol:
    s = result["summary"]
    st.subheader("📊 Backtest Performance")
    metrics = pd.DataFrame([
        ["Total Executed Trades", s.get("trade_count", 0)],
        ["Winning Trades", s.get("wins", 0)],
        ["Losing Trades", s.get("losses", 0)],
        ["Win Rate (%)", s.get("win_rate_pct")],
        ["Profit Factor", s.get("profit_factor")],
        ["Net Equity Return (%)", s.get("net_equity_return_pct")],
        ["Maximum Drawdown (%)", s.get("max_drawdown_pct")],
        ["Average R", s.get("average_r")],
    ], columns=["Performance", "Result"])
    st.dataframe(metrics, use_container_width=True, hide_index=True)
    _copy_button(metrics, "tml-metrics")

    st.subheader("🔍 Data & Engine Audit")
    audit = result.get("data_audit", {})
    diag = result.get("diagnostics", {})
    audit_rows = [
        ["Input OHLCV Rows", audit.get("input_rows", 0)],
        ["Valid OHLCV Rows", audit.get("valid_rows", 0)],
        ["Invalid OHLCV Rows Excluded", audit.get("invalid_rows", 0)],
        ["Entry Signals", diag.get("entry_signals", 0)],
        ["Executed Trades", diag.get("executed_trades", 0)],
        ["Skipped: No Next Session", diag.get("skipped_entry_no_next_bar", 0)],
        ["Skipped: Invalid Risk", diag.get("skipped_invalid_risk", 0)],
    ]
    audit_df = pd.DataFrame(audit_rows, columns=["Audit Item", "Count"])
    st.dataframe(audit_df, use_container_width=True, hide_index=True)
    _copy_button(audit_df, "tml-audit")

    trades = result.get("trades", pd.DataFrame())
    st.subheader("📑 Executed Trades")
    if not trades.empty:
        st.dataframe(trades, use_container_width=True, hide_index=True)
        _copy_button(trades, "tml-trades")
        st.download_button("Download Trades CSV", trades.to_csv(index=False).encode("utf-8"),
                           file_name=f"{symbol}_trend_momentum_liquidity_trades.csv",
                           mime="text/csv", key="tml_download_trades")
        st.subheader("📈 Indicator & Signal Audit")
        cols = ["Date", "Close", "EMA 20", "EMA 50", "MACD", "MACD Signal",
                "MACD Histogram", "Volume", "Average Volume 20", "Turnover",
                "Average Turnover 20", "Trend OK", "Momentum OK", "Liquidity OK",
                "Entry Signal", "Exit Signal"]
        indicator_view = result["indicators"][cols].copy()
        st.dataframe(indicator_view.tail(300), use_container_width=True, hide_index=True)
        _copy_button(indicator_view.tail(300), "tml-indicators")
    else:
        st.info("এই Share ও parameter-এ কোনো trade execute হয়নি। Indicator Audit থেকে কারণ যাচাই করুন।")
elif result is not None:
    st.info("আগের ফল অন্য Share-এর; বর্তমান Share-এর জন্য আবার Run চাপুন।")
else:
    st.info("Parameter যাচাই করে Run Trend + Momentum + Liquidity Test চাপুন।")
