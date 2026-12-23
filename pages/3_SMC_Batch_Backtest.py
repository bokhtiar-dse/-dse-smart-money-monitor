import streamlit as st
import pandas as pd

from smc_backtest import run_smc_backtest
from storage import load_supabase_history, load_r2_history

st.set_page_config(page_title="DSE 16-Share SMC Batch Backtest", page_icon="🧪", layout="wide")
st.title("🧪 DSE 16-Share SMC Batch Backtest")
st.caption("Same causal, long-only SMC rules applied independently to the selected 16 securities.")

# Transcribed exactly from the user's uploaded marginal/non-marginal list.
MARGINAL = ["MJLBD", "UPGDCL"]
NON_MARGINAL = [
    "AAMRATECH", "ACMEPL", "BBS", "BDTHAI", "CENTRALPHL",
    "DESHBANDHU", "FORTUNE", "FUWANGCER", "GOLDENSON",
    "KEYACOSMET", "ORIONPHARM", "RELIANCE1", "SILVAPHL", "TALLUSPIN"
]
SYMBOLS = MARGINAL + NON_MARGINAL

st.write("**Marginal:** " + ", ".join(MARGINAL))
st.write("**Non-marginal:** " + ", ".join(NON_MARGINAL))
st.info("প্রতিটি শেয়ারের Supabase ও Backblaze archive-এর ডেটা একত্র করে duplicate বাদ দিয়ে পরীক্ষা করা হবে। কোনো শেয়ারের পর্যাপ্ত ডেটা না থাকলে সেটিকে আলাদা করে দেখানো হবে; ফলাফল বানানো হবে না।")

with st.expander("Backtest settings", expanded=True):
    c1, c2, c3 = st.columns(3)
    left = c1.number_input("Pivot left bars", 2, 10, 3, 1)
    right = c2.number_input("Pivot right bars", 2, 10, 3, 1)
    ob = c3.number_input("Order Block lookback", 3, 30, 12, 1)
    c4, c5, c6 = st.columns(3)
    sweep = c4.number_input("Sweep validity window", 2, 30, 10, 1)
    disp = c5.number_input("Displacement range multiple", 1.0, 3.0, 1.25, 0.05)
    target = c6.number_input("Target R multiple", 1.0, 5.0, 2.0, 0.25)
    c7, c8 = st.columns(2)
    holding = c7.number_input("Maximum holding sessions", 5, 90, 30, 5)
    fee = c8.number_input("Brokerage + fees per side (%)", 0.0, 2.0, 0.40, 0.05)

def load_combined(symbol):
    frames = []
    sources = []
    errors = []
    for label, loader in (("Supabase", load_supabase_history), ("Backblaze archive", load_r2_history)):
        try:
            df = loader(symbol)
            if df is not None and not df.empty:
                frames.append(df)
                sources.append(label)
        except Exception as exc:
            errors.append(f"{label}: {exc}")
    if not frames:
        return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"]), sources, errors
    data = pd.concat(frames, ignore_index=True)
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce", utc=True)
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    data = data.dropna(subset=["Date", "Open", "High", "Low", "Close", "Volume"])
    data = data.sort_values("Date").drop_duplicates("Date", keep="last").reset_index(drop=True)
    return data, sources, errors

if st.button("Run 16-Share SMC Batch Backtest", type="primary"):
    results = []
    all_trades = []
    coverage = []
    progress = st.progress(0)
    status = st.empty()

    for idx, symbol in enumerate(SYMBOLS):
        status.write(f"Loading and testing {symbol} ({idx + 1}/{len(SYMBOLS)})...")
        data, sources, errors = load_combined(symbol)
        row = {
            "Symbol": symbol,
            "Group": "Marginal" if symbol in MARGINAL else "Non-marginal",
            "Valid Candles": len(data),
            "Data Sources": " + ".join(sources) if sources else "None",
            "First Date": str(data["Date"].iloc[0].date()) if not data.empty else "",
            "Last Date": str(data["Date"].iloc[-1].date()) if not data.empty else "",
        }
        if len(data) < 80:
            row.update({"Trades": 0, "Win Rate %": None, "Profit Factor": None,
                        "Net Return %": None, "Max Drawdown %": None, "Average R": None,
                        "Status": "Insufficient / no data"})
        else:
            try:
                result = run_smc_backtest(
                    data, pivot_left=left, pivot_right=right, ob_lookback=ob,
                    sweep_window=sweep, displacement_multiple=disp,
                    target_r=target, max_holding=holding, fee_pct_per_side=fee
                )
                summary = result.get("summary", {})
                trades = result.get("trades", pd.DataFrame())
                row.update({
                    "Trades": int(summary.get("trade_count", len(trades))),
                    "Win Rate %": summary.get("win_rate_pct"),
                    "Profit Factor": summary.get("profit_factor"),
                    "Net Return %": summary.get("net_equity_return_pct"),
                    "Max Drawdown %": summary.get("max_drawdown_pct"),
                    "Average R": summary.get("average_r"),
                    "Status": "Completed" if not trades.empty else "No qualifying setup"
                })
                if not trades.empty:
                    trades = trades.copy()
                    trades.insert(0, "Symbol", symbol)
                    trades.insert(1, "Group", row["Group"])
                    all_trades.append(trades)
            except Exception as exc:
                row.update({"Trades": 0, "Win Rate %": None, "Profit Factor": None,
                            "Net Return %": None, "Max Drawdown %": None, "Average R": None,
                            "Status": f"Error: {exc}"})
        if errors:
            row["Load Notes"] = " | ".join(errors)
        results.append(row)
        coverage.append({"Symbol": symbol, "Candles": len(data), "Sources": row["Data Sources"],
                         "Status": row["Status"]})
        progress.progress((idx + 1) / len(SYMBOLS))

    result_df = pd.DataFrame(results)
    trade_df = pd.concat(all_trades, ignore_index=True) if all_trades else pd.DataFrame()
    st.session_state["smc_batch_summary"] = result_df
    st.session_state["smc_batch_trades"] = trade_df
    status.success("Batch run finished.")

    st.subheader("16-share comparison")
    st.dataframe(result_df, use_container_width=True, hide_index=True)
    st.download_button("Download 16-share summary CSV", result_df.to_csv(index=False).encode("utf-8"),
                       "dse_16_share_smc_summary.csv", "text/csv")
    if not trade_df.empty:
        st.subheader("All SMC trades")
        st.dataframe(trade_df, use_container_width=True, hide_index=True)
        st.download_button("Download all trades CSV", trade_df.to_csv(index=False).encode("utf-8"),
                           "dse_16_share_smc_trades.csv", "text/csv")
    st.caption("No-trade shares remain in the summary. Profit Factor is calculated from net R multiples by the SMC engine. Returns use the engine's fixed 1% equity-risk-per-trade model, not a buy-and-hold portfolio return.")
else:
    prior = st.session_state.get("smc_batch_summary")
    if prior is not None:
        st.subheader("Last batch result")
        st.dataframe(prior, use_container_width=True, hide_index=True)
        prior_trades = st.session_state.get("smc_batch_trades", pd.DataFrame())
        if prior_trades is not None and not prior_trades.empty:
            st.dataframe(prior_trades, use_container_width=True, hide_index=True)

st.warning("Research-only proxy: next-session-open entries; no OB retest entry; daily OHLC-only fills; no circuit-lock/queue, partial-fill, price-band or survivorship-bias modelling. Results are not a guarantee of future performance.")
