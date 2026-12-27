import streamlit as st
import pandas as pd

from smc_core import run_standard_smc_core
from smc_backtest import run_smc_backtest
from storage import load_supabase_history, load_r2_history, get_active_share_symbols

st.set_page_config(page_title="Universal SMC Engine", page_icon="🧭", layout="wide")
st.title("⚖️ Traditional SMC Proxy vs Custom 7/7 Demand Gate")
st.caption("একই causal bullish SMC setup • একই Daily OHLCV • Long-only comparison")

st.info(
    "এই Lab-এ Short Selling নেই। Traditional SMC proxy-তে সব qualifying bullish setup পরীক্ষা হবে; "
    "Custom gate-এ একই setup কেবল Formation-time 7/7 Demand Zone থাকলেই গ্রহণ হবে। "
    "Supply Zone শনাক্ত ও দেখানো হবে, কিন্তু Supply-এর 7/7 score কোনো Entry gate নয়। "
    "গুরুত্বপূর্ণ: বর্তমান setup একটি rule-based causal SMC proxy; পূর্ণ Traditional SMC engine নয়।"
)

@st.cache_data(ttl=300, show_spinner=False)
def load_symbol(symbol):
    errors = []
    for label, loader in (("Supabase", load_supabase_history), ("B2 archive", load_r2_history)):
        try:
            data = loader(symbol)
            if data is not None and not data.empty:
                return data.copy(), label, errors
        except Exception as exc:
            errors.append(f"{label}: {type(exc).__name__}: {exc}")
    return pd.DataFrame(columns=["Date", "Open", "High", "Low", "Close", "Volume"]), "None", errors

try:
    symbols = sorted(set(str(s).upper() for s in get_active_share_symbols() if s))
except Exception as exc:
    symbols = []
    st.error(f"DSE share registry load failed: {type(exc).__name__}: {exc}")

if not symbols:
    st.error("Active DSE share list পাওয়া যায়নি। Supabase share_universe registry পরীক্ষা করুন।")
    st.stop()

symbol = st.selectbox("DSE Share", symbols)
with st.expander("Universal SMC Core settings", expanded=True):
    c1, c2, c3 = st.columns(3)
    pivot_left = c1.number_input("Pivot left bars", min_value=1, max_value=10, value=3, step=1)
    pivot_right = c2.number_input("Pivot confirmation bars", min_value=1, max_value=10, value=3, step=1)
    liquidity_lookback = c3.number_input("Liquidity lookback", min_value=3, max_value=100, value=20, step=1)
    c4, c5, c6 = st.columns(3)
    equal_tolerance = c4.number_input("EQH/EQL tolerance (%)", min_value=0.01, max_value=2.0, value=0.15, step=0.01)
    ob_lookback = c5.number_input("Order Block lookback", min_value=1, max_value=50, value=12, step=1)
    dealing_lookback = c6.number_input("Dealing range lookback", min_value=5, max_value=200, value=50, step=5)
    st.caption("EQH/EQL tolerance ও rolling dealing-range lookback configurable research parameters; এগুলো Universal SMC-এর স্থায়ী/অনুমোদিত threshold দাবি করে না।")

if st.button("Run Universal SMC Engine", type="primary"):
    with st.spinner(f"{symbol} historical candles load ও analyze করা হচ্ছে..."):
        raw, source, errors = load_symbol(symbol)
        if raw.empty:
            st.error(f"{symbol}-এর historical OHLCV পাওয়া যায়নি।")
            for err in errors:
                st.warning(err)
            st.stop()

        data = raw.copy()
        data["Date"] = pd.to_datetime(data["Date"], errors="coerce", utc=True)
        for col in ["Open", "High", "Low", "Close", "Volume"]:
            data[col] = pd.to_numeric(data[col], errors="coerce")
        # Keep source rows for visibility; the core performs its own validation.
        data = data.dropna(subset=["Date"]).sort_values("Date").reset_index(drop=True)
        result = run_standard_smc_core(
            data,
            pivot_left=int(pivot_left),
            pivot_right=int(pivot_right),
            liquidity_lookback=int(liquidity_lookback),
            equal_level_tolerance_pct=float(equal_tolerance),
            ob_lookback=int(ob_lookback),
            dealing_range_lookback=int(dealing_lookback),
        )
        st.session_state["universal_smc_result"] = result
        st.session_state["universal_smc_meta"] = {
            "symbol": symbol, "source": source, "input_rows": len(data),
            "first_date": str(data["Date"].min().date()),
            "last_date": str(data["Date"].max().date()),
        }

result = st.session_state.get("universal_smc_result")
meta = st.session_state.get("universal_smc_meta", {})
if result and meta.get("symbol") == symbol:
    x = result["ohlcv"]
    structure = result["structure"]
    fvg = result["fvg"]
    liquidity = result["liquidity"]
    obs = result["order_blocks"]
    zones = result["supply_demand_zones"]
    demand_zones = zones.loc[zones["Zone Type"] == "Demand"] if not zones.empty else zones
    supply_zones = zones.loc[zones["Zone Type"] == "Supply"] if not zones.empty else zones
    qualified_7 = zones.loc[
        (zones["Zone Type"] == "Demand") &
        (zones["Core Qualification"] == "7/7 Qualified")
    ] if not zones.empty and "Core Qualification" in zones.columns else zones.iloc[0:0]
    non_7 = zones.loc[
        (zones["Zone Type"] == "Demand") &
        (zones["Core Qualification"] != "7/7 Qualified")
    ] if not zones.empty and "Core Qualification" in zones.columns else zones.iloc[0:0]
    pd_state = result["premium_discount"]

    # Compact first-screen summary: run status, dataset, counts and Premium/Discount together.
    st.success(f"Universal SMC analysis completed for {symbol}.")
    st.caption(
        f"Source: {meta.get('source')} · Input rows: {meta.get('input_rows'):,} · "
        f"Validated core candles: {len(x):,} · {meta.get('first_date')} to {meta.get('last_date')}"
    )

    st.subheader("Analysis Summary")
    st.markdown("**A. Market Structure & SMC Components**")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Confirmed Structure Bars", len(structure))
    m2.metric("BOS Events", int(structure["BOS"].sum()) if not structure.empty else 0)
    m3.metric("CHoCH Events", int(structure["CHoCH"].sum()) if not structure.empty else 0)
    m4.metric("FVGs", len(fvg))
    m5.metric("Order Blocks", len(obs))
    st.markdown("**B. Demand/Supply Zone Detection & Demand-only 7/7 Qualification**")
    z1, z2, z3, z4 = st.columns(4)
    z1.metric("All Demand Zones", len(demand_zones))
    z2.metric("All Supply Zones", len(supply_zones))
    z3.metric("7/7 Demand Zones", len(qualified_7))
    z4.metric("Non-7/7 Demand Zones", len(non_7))
    st.caption("7/7 বাধ্যতামূলক শুধু Demand Zone-এর জন্য। Supply Zone শনাক্ত হবে, কিন্তু Supply-এর 7/7 qualification দিয়ে কোনো trade নেওয়া/বাদ দেওয়া হবে না।")

    st.markdown("**C. Historical 7/7 Backward–Forward Test Results**")
    st.info("**Entry/Exit Logic:** Standard SMC Entry Setup তৈরি করবে এবং Standard SMC Exit Rule অনুসরণ করবে। তবে Entry নেওয়ার আগে Zone-কে অবশ্যই Formation-এর সময় 7/7 Core Qualification পেতে হবে। Zone 7/7 না হলে Entry নেওয়া যাবে না। 7/7 হলো বাধ্যতামূলক qualification gate—এটি নিজে Entry Signal নয়।")
    st.caption("এই অংশে সব শনাক্ত Zone-এর মধ্যে 7/7 at Formation Zone-গুলোর পরবর্তী price movement-এর গড় দেখানো হয়; এটি trade return বা Win Rate নয়।")

    st.markdown("**C1. Long-only SMC Trade Backtest — All Demand vs Formation-time 7/7 Demand**")
    st.caption("দুই পাশেই একই bullish SMC Entry/Exit setup থাকবে। Baseline-এ সব qualifying bullish setup; Custom-এ Signal Date-এর আগে তৈরি হওয়া সর্বশেষ Formation-time 7/7 Demand Zone-টিই gate হিসেবে বিবেচিত হবে। Supply Zone কোনো short trade বা 7/7 gate তৈরি করবে না।")
    if st.button("Run Standard SMC + 7/7 Gate Backtest", type="primary"):
        qualified_zones = zones.loc[
            zones["Core Qualification"].astype(str).eq("7/7 Qualified")
        ].copy() if not zones.empty else pd.DataFrame()
        if not qualified_zones.empty:
            qualified_zones = qualified_zones.reset_index(drop=True)
            qualified_zones["_Zone ID"] = [
                f"{str(row['Zone Date'])}|{row['Pattern']}|{float(row['Distal']):.6f}|{float(row['Proximal']):.6f}"
                for _, row in qualified_zones.iterrows()
            ]
        qualified_demand = qualified_zones.loc[
            qualified_zones["Zone Type"].eq("Demand")
        ].copy() if not qualified_zones.empty else pd.DataFrame()

        # The only added condition is that at least one 7/7 Demand Zone
        # must already have formed by the Standard SMC signal date.
        # Do not add an OB-price-overlap, OB-date-in-base, or new entry condition.
        zone_match_events = []
        zone_match_lookup = {}
        zone_rejection_lookup = {}

        def demand_zone_fresh_at_entry(zone, signal_i, candles):
            """Check freshness using only candles known before the next-open entry."""
            zone_date = pd.to_datetime(zone["Zone Date"], utc=True)
            signal_date = pd.to_datetime(candles["Date"].iloc[signal_i], utc=True)
            entry_i = signal_i + 1
            if zone_date > signal_date or entry_i >= len(candles):
                return False, "Zone was not confirmed before entry."

            proximal = float(zone["Proximal"])
            zone_pos = int(candles["Date"].searchsorted(zone_date, side="left"))
            pending_touch = False

            # Match the approved completed-test definition: proximal touch,
            # followed by a later close back above the Demand proximal line.
            for k in range(zone_pos + 1, signal_i + 1):
                candle = candles.iloc[k]
                if pending_touch:
                    if float(candle["Close"]) > proximal:
                        return False, "Demand Zone completed a test before entry."
                    continue
                if float(candle["Low"]) <= proximal:
                    pending_touch = True

            # The next session Open is the actual entry price. If it opens at
            # or below the proximal line, the Demand Zone is no longer fresh
            # at the instant the entry would be placed.
            entry_open = float(candles["Open"].iloc[entry_i])
            if entry_open <= proximal:
                return False, "Entry-session Open already touched/entered the Demand Zone."
            return True, "Fresh at entry."

        def formation_7of7_gate(signal_i, ob_i, candles):
            signal_date = pd.to_datetime(candles["Date"].iloc[signal_i], utc=True)
            if qualified_demand.empty:
                return False

            zone_dates = pd.to_datetime(qualified_demand["Zone Date"], utc=True)
            eligible = qualified_demand.loc[zone_dates <= signal_date].copy()
            if eligible.empty:
                return False

            # Select the newest 7/7 Demand Zone that is still Fresh at the
            # actual next-session entry point. No Supply 7/7 check is applied.
            eligible = eligible.sort_values("Zone Date", ascending=False)
            matched_zone = None
            rejected = []
            for _, candidate in eligible.iterrows():
                is_fresh, freshness_reason = demand_zone_fresh_at_entry(
                    candidate, signal_i, candles
                )
                if is_fresh:
                    matched_zone = candidate
                    break
                rejected.append({
                    "Zone ID": candidate["_Zone ID"],
                    "Reason": freshness_reason,
                })

            for item in rejected:
                zone_rejection_lookup.setdefault(item["Zone ID"], []).append({
                    "Signal Date": signal_date,
                    "OB Date": pd.to_datetime(candles["Date"].iloc[ob_i], utc=True),
                    "Reason": item["Reason"],
                })
            if matched_zone is None:
                return False

            event = {
                "Signal Date": signal_date,
                "OB Date": pd.to_datetime(candles["Date"].iloc[ob_i], utc=True),
                "Matched Zone IDs": [matched_zone["_Zone ID"]],
                "Entry Freshness": "Fresh",
            }
            zone_match_events.append(event)
            for zid in event["Matched Zone IDs"]:
                zone_match_lookup.setdefault(zid, []).append(event)
            return True

        with st.spinner("প্রতিটি Formation-time 7/7 Demand Zone-এর সঙ্গে Standard SMC setup মিলিয়ে পরীক্ষা চলছে..."):
            trade_result = run_smc_backtest(
                x,
                pivot_left=int(pivot_left),
                pivot_right=int(pivot_right),
                ob_lookback=int(ob_lookback),
                sweep_window=10,
                displacement_multiple=1.25,
                target_r=2.0,
                max_holding=30,
                fee_pct_per_side=0.40,
                entry_allowed=formation_7of7_gate,
            )

        # Run the identical Standard SMC proxy without the 7/7 gate on the same candles/settings.
        with st.spinner("একই AAMRATECH candles-এ 7/7 ছাড়া Standard SMC baseline গণনা হচ্ছে..."):
            baseline_result = run_smc_backtest(
                x,
                pivot_left=int(pivot_left),
                pivot_right=int(pivot_right),
                ob_lookback=int(ob_lookback),
                sweep_window=10,
                displacement_multiple=1.25,
                target_r=2.0,
                max_holding=30,
                fee_pct_per_side=0.40,
                entry_allowed=None,
            )
        st.session_state["standard_smc_baseline_result"] = baseline_result
        st.session_state["standard_smc_baseline_symbol"] = symbol

        trade_rows = trade_result.get("trades", pd.DataFrame()).copy()
        # Assign each unique executed trade to the most recently formed
        # matching zone. A setup shared by overlapping zones is still one trade.
        if not trade_rows.empty and not qualified_demand.empty:
            assigned_zone_ids = []
            for _, trade in trade_rows.iterrows():
                sig = pd.to_datetime(trade["Signal Date"], utc=True)
                ob_date = pd.to_datetime(trade["OB Date"], utc=True)
                matches = [
                    ev for ev in zone_match_events
                    if ev["Signal Date"] == sig and ev["OB Date"] == ob_date
                ]
                matched_ids = matches[-1]["Matched Zone IDs"] if matches else []
                candidates = qualified_demand.loc[
                    qualified_demand["_Zone ID"].isin(matched_ids)
                ].sort_values("Zone Date")
                if candidates.empty:
                    assigned_zone_ids.append(None)
                else:
                    assigned_zone_ids.append(candidates.iloc[-1]["_Zone ID"])
            trade_rows["Matched 7/7 Demand Zone"] = assigned_zone_ids
            trade_result["trades"] = trade_rows

        # Zone-by-zone audit: show why each 7/7 zone did or did not produce a trade.
        zone_audit_rows = []
        executed_ids = set(trade_rows["Matched 7/7 Demand Zone"].dropna().tolist()) if not trade_rows.empty else set()
        trade_signal_keys = set()
        if not trade_rows.empty:
            trade_signal_keys = {
                (pd.to_datetime(row["Signal Date"], utc=True), pd.to_datetime(row["OB Date"], utc=True))
                for _, row in trade_rows.iterrows()
            }

        for _, zone in qualified_demand.iterrows():
            zid = zone["_Zone ID"] if "_Zone ID" in zone.index else None
            events = zone_match_lookup.get(zid, [])
            rejected_events = zone_rejection_lookup.get(zid, [])
            event_keys = {(ev["Signal Date"], ev["OB Date"]) for ev in events}
            if not events and rejected_events:
                status = "Rejected — Demand not Fresh"
                reason = "; ".join(sorted(set(ev["Reason"] for ev in rejected_events)))
                matched = "No"
            elif not events:
                status = "No matching SMC setup"
                reason = "No Standard SMC bullish setup (liquidity sweep + BOS/CHoCH + displacement + OB) occurred after this zone formed."
                matched = "No"
            elif zid in executed_ids:
                status = "Trade executed"
                reason = "Standard SMC setup matched; this zone was assigned the unique executed trade."
                matched = "Yes"
            elif any(key in trade_signal_keys for key in event_keys):
                status = "Setup matched — shared zone"
                reason = "A Standard SMC setup occurred after this zone formed, but the unique trade is attributed to the newest eligible 7/7 Demand Zone and counted once."
                matched = "Yes"
            else:
                status = "Setup matched — no fill"
                reason = "SMC setup passed the 7/7 gate, but no valid non-overlapping trade was executed (for example invalid risk or an occupied position)."
                matched = "Yes"

            zone_audit_rows.append({
                "Zone Date": zone["Zone Date"], "Zone Type": zone["Zone Type"],
                "Pattern": zone["Pattern"], "Core Score": zone["Core Score"],
                "Distal": zone["Distal"], "Proximal": zone["Proximal"],
                "SMC Setup Match": matched, "Entry Status": status, "Reason": reason
            })

        zone_audit = pd.DataFrame(zone_audit_rows)
        trade_result["zone_audit"] = zone_audit
        trade_result["zone_diagnostics"] = {
            "qualified_zones_total": int(len(qualified_demand)),
            "qualified_demand_zones": int(len(qualified_demand)),
            "qualified_supply_zones": 0,
            "demand_zones_matched": int(zone_audit.loc[(zone_audit["Zone Type"] == "Demand") & (zone_audit["SMC Setup Match"] == "Yes")].shape[0]) if not zone_audit.empty else 0,
            "demand_zones_without_setup": int(zone_audit.loc[(zone_audit["Zone Type"] == "Demand") & (zone_audit["SMC Setup Match"] == "No")].shape[0]) if not zone_audit.empty else 0,
            "demand_zones_traded": int(len(executed_ids)),
        }
        st.session_state["universal_smc_7of7_trade_result"] = trade_result
        st.session_state["universal_smc_7of7_trade_symbol"] = symbol

    trade_result = st.session_state.get("universal_smc_7of7_trade_result")
    if trade_result and st.session_state.get("universal_smc_7of7_trade_symbol") == symbol:
        trade_summary = trade_result.get("summary", {})
        trade_rows = trade_result.get("trades", pd.DataFrame())
        diag = trade_result.get("signal_diagnostics", {})
        zd = trade_result.get("zone_diagnostics", {})
        t1, t2, t3, t4, t5, t6, t7 = st.columns(7)
        t1.metric("7/7 Demand Total", zd.get("qualified_zones_total", 0))
        t2.metric("7/7 Demand Zones", zd.get("qualified_demand_zones", 0))
        t3.metric("Demand Zones Matched", zd.get("demand_zones_matched", 0))
        t4.metric("Demand Zones Traded", zd.get("demand_zones_traded", 0))
        t5.metric("No SMC Setup", zd.get("demand_zones_without_setup", 0))
        t6.metric("Raw SMC Setups", diag.get("raw_setup_signals", 0))
        t7.metric("7/7 Gate Passed", diag.get("filter_passed_signals", 0))

        has_trades = not trade_rows.empty
        r1, r2, r3, r4, r5 = st.columns(5)
        r1.metric("Executed Trades", trade_summary.get("trade_count", 0))
        r2.metric("Win Rate", f'{trade_summary.get("win_rate_pct", 0):.1f}%' if has_trades else "—")
        r3.metric("Profit Factor (PF)", f'{trade_summary.get("profit_factor", 0):.2f}' if has_trades else "—")
        r4.metric("Net Strategy Return", f'{trade_summary.get("net_equity_return_pct", 0):.2f}%' if has_trades else "—")
        r5.metric("Max Drawdown", f'{trade_summary.get("max_drawdown_pct", 0):.2f}%' if has_trades else "—")
        if not has_trades:
            st.warning(trade_summary.get("warning", "এই ডেটায় Formation-time 7/7 gate পাস করা কোনো SMC trade পাওয়া যায়নি।"))

        zone_audit = trade_result.get("zone_audit", pd.DataFrame())

        st.caption("Long-only setup: bullish liquidity sweep + BOS/CHoCH + displacement + latest bearish OB; entry next session open; OB-low stop with existing buffer; 2R target; bearish structure / max-holding exit. Custom gate: exactly one latest 7/7 Demand Zone formed by the signal date is assigned to each accepted setup. No Supply Zone short trade is run. Each executed trade is counted once.")
        st.warning("এটি এখনো পূর্ণ Traditional SMC Engine নয়; বর্তমান causal SMC proxy ও বর্তমান Universal Zone Detector দিয়ে গবেষণামূলক তুলনা। Gap Theory-এর পূর্ণ অনুমোদিত formula detector-এ সম্পূর্ণ যুক্ত না হওয়ায় 7/7 ফলাফল চূড়ান্ত Rule Book validation নয়.")

    a1, a2, a3, a4, a5 = st.columns(5)
    a1.metric("Total Zones Tested", len(zones))
    a2.metric("7/7 at Formation", len(qualified_7))
    a3.metric("7/7 Share", f"{(len(qualified_7) / len(zones) * 100):.1f}%" if len(zones) else "—")
    a4.metric("7/7 Avg. Favorable Move", f'{qualified_7["Forward Max Favorable Move %"].mean():.2f}%' if not qualified_7.empty and qualified_7["Forward Max Favorable Move %"].notna().any() else "—")
    a5.metric("7/7 Avg. Adverse Move", f'{qualified_7["Forward Max Adverse Move %"].mean():.2f}%' if not qualified_7.empty and qualified_7["Forward Max Adverse Move %"].notna().any() else "—")

    st.markdown("**Premium / Discount**")
    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Range High", f"{pd_state['Range High']:,.2f}" if pd_state["Range High"] is not None else "—")
    p2.metric("Equilibrium", f"{pd_state['Equilibrium']:,.2f}" if pd_state["Equilibrium"] is not None else "—")
    p3.metric("Range Low", f"{pd_state['Range Low']:,.2f}" if pd_state["Range Low"] is not None else "—")
    p4.metric("Latest Location", pd_state["Location"])

    # Same-engine baseline comparison: isolates the effect of the 7/7 gate only.
    baseline_result = st.session_state.get("standard_smc_baseline_result")
    baseline_symbol = st.session_state.get("standard_smc_baseline_symbol")
    gated_result_for_compare = st.session_state.get("universal_smc_7of7_trade_result")
    if baseline_result and baseline_symbol == symbol and gated_result_for_compare and st.session_state.get("universal_smc_7of7_trade_symbol") == symbol:
        base_summary = baseline_result.get("summary", {})
        gate_summary = gated_result_for_compare.get("summary", {})
        base_has = not baseline_result.get("trades", pd.DataFrame()).empty
        gate_has = not gated_result_for_compare.get("trades", pd.DataFrame()).empty
        base_trades = baseline_result.get("trades", pd.DataFrame())
        gate_trades = gated_result_for_compare.get("trades", pd.DataFrame())
        base_wins = int((base_trades["Net Return %"] > 0).sum()) if not base_trades.empty else 0
        base_losses = int((base_trades["Net Return %"] <= 0).sum()) if not base_trades.empty else 0
        gate_wins = int((gate_trades["Net Return %"] > 0).sum()) if not gate_trades.empty else 0
        gate_losses = int((gate_trades["Net Return %"] <= 0).sum()) if not gate_trades.empty else 0
        comparison = pd.DataFrame([
            {"Performance": "Total Identified Zones", "Standard SMC Proxy — All Zones": len(zones), "Same Proxy + 7/7 Demand Gate": len(zones)},
            {"Performance": "Demand Zones", "Standard SMC Proxy — All Zones": len(demand_zones), "Same Proxy + 7/7 Demand Gate": len(qualified_demand)},
            {"Performance": "Supply Zones (identified; no 7/7)", "Standard SMC Proxy — All Zones": len(supply_zones), "Same Proxy + 7/7 Demand Gate": len(supply_zones)},
            {"Performance": "Total Trades", "Standard SMC Proxy — All Zones": base_summary.get("trade_count", 0), "Same Proxy + 7/7 Demand Gate": gate_summary.get("trade_count", 0)},
            {"Performance": "Winning Trades", "Standard SMC Proxy — All Zones": base_wins, "Same Proxy + 7/7 Demand Gate": gate_wins},
            {"Performance": "Losing Trades", "Standard SMC Proxy — All Zones": base_losses, "Same Proxy + 7/7 Demand Gate": gate_losses},
            {"Performance": "Win Rate", "Standard SMC Proxy — All Zones": f'{base_summary.get("win_rate_pct", 0):.1f}%' if base_has else "—", "Same Proxy + 7/7 Demand Gate": f'{gate_summary.get("win_rate_pct", 0):.1f}%' if gate_has else "—"},
            {"Performance": "Profit Factor", "Standard SMC Proxy — All Zones": f'{base_summary.get("profit_factor", 0):.2f}' if base_has else "—", "Same Proxy + 7/7 Demand Gate": f'{gate_summary.get("profit_factor", 0):.2f}' if gate_has else "—"},
            {"Performance": "Net Return", "Standard SMC Proxy — All Zones": f'{base_summary.get("net_equity_return_pct", 0):.2f}%' if base_has else "—", "Same Proxy + 7/7 Demand Gate": f'{gate_summary.get("net_equity_return_pct", 0):.2f}%' if gate_has else "—"},
            {"Performance": "Max Drawdown", "Standard SMC Proxy — All Zones": f'{base_summary.get("max_drawdown_pct", 0):.2f}%' if base_has else "—", "Same Proxy + 7/7 Demand Gate": f'{gate_summary.get("max_drawdown_pct", 0):.2f}%' if gate_has else "—"},
        ])
        st.markdown("**C2. Same-Data Long-only Comparison — All Zones vs 7/7 Demand Selection**")
        st.dataframe(comparison, use_container_width=True, hide_index=True)
        st.caption("Supply Zone উভয় পাশে Traditional SMC detector দিয়ে শনাক্ত ও গণনা করা হয়েছে; Supply-এর 7/7 gate নেই। নির্বাচিত Demand-এর সঙ্গে Supply-এর পূর্ণ BOS/CHoCH association এই proxy-তে এখনো বাস্তবায়িত নয়। তাই এই টেবিলটি একই causal SMC proxy-তে Demand 7/7 gate-এর প্রভাব দেখায়—পূর্ণ Traditional SMC Engine comparison নয়।")

    # Keep every result table after all Analysis Summary metrics.
    if trade_result and st.session_state.get("universal_smc_7of7_trade_symbol") == symbol:
        trade_rows_for_display = trade_result.get("trades", pd.DataFrame())
        zone_audit_for_display = trade_result.get("zone_audit", pd.DataFrame())
        if not trade_rows_for_display.empty:
            st.markdown("**7/7-Gated Standard SMC Trade Log**")
            st.dataframe(trade_rows_for_display.sort_values("Entry Date", ascending=False), use_container_width=True, hide_index=True)
            st.download_button("Download 7/7-gated SMC Trade Log CSV", trade_rows_for_display.to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_smc_7of7_trade_log.csv", mime="text/csv")
        st.markdown("**7/7 Zone-by-Zone Entry Audit**")
        if not zone_audit_for_display.empty:
            st.dataframe(zone_audit_for_display.sort_values("Zone Date", ascending=False), use_container_width=True, hide_index=True)
            st.download_button("Download 7/7 Zone Audit CSV", zone_audit_for_display.to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_7of7_zone_entry_audit.csv", mime="text/csv")
        else:
            st.info("7/7 zone audit-এর জন্য কোনো zone পাওয়া যায়নি।")

    st.divider()
    st.subheader("1. Latest Market Structure")
    if not structure.empty:
        st.dataframe(structure.tail(100).sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("পর্যাপ্ত candle না থাকায় structure পাওয়া যায়নি।")

    st.subheader("2. Fair Value Gaps")
    if not fvg.empty:
        st.dataframe(fvg.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("কোনো FVG শনাক্ত হয়নি।")

    st.subheader("3. Liquidity Pools — EQH / EQL")
    if not liquidity.empty:
        st.dataframe(liquidity.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("নির্বাচিত lookback ও tolerance-এ EQH/EQL pool পাওয়া যায়নি।")

    st.subheader("4. Order Blocks")
    if not obs.empty:
        st.dataframe(obs.sort_values("Break Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("নির্বাচিত lookback-এ confirmed structure break-এর আগে বিপরীত রঙের candle পাওয়া যায়নি।")

    st.subheader("5. Demand Zones")
    if not demand_zones.empty:
        st.dataframe(demand_zones.sort_values("Zone Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("এই ডেটায় অনুমোদিত DBR/RBR formation criteria অনুযায়ী কোনো Demand Zone পাওয়া যায়নি।")

    st.subheader("6. Supply Zones")
    if not supply_zones.empty:
        st.dataframe(supply_zones.sort_values("Zone Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("এই ডেটায় অনুমোদিত RBD/DBD formation criteria অনুযায়ী কোনো Supply Zone পাওয়া যায়নি।")

    st.subheader("7. Historical Backward–Forward 7/7 Test")
    st.caption("Backward score is calculated at each zone confirmation date using only information available by that close. Forward columns count completed proximal-touch-and-exit tests after confirmation; they are zone-behaviour observations, not trade Win Rate or Profit Factor.")
    if not zones.empty:
        score_cols = ["Zone Type", "Pattern", "Zone Date", "Base Candle Count", "Freshness Score", "Strength Score", "Time at Base Score", "Core Score", "Core Qualification", "Forward Test Count", "Test Status", "Forward Max Favorable Move %", "Forward Max Adverse Move %", "Last Test Date"]
        st.dataframe(zones[score_cols].sort_values("Zone Date", ascending=False), use_container_width=True, hide_index=True)
        st.download_button("Download Backward–Forward Zone Test CSV", zones[score_cols].to_csv(index=False).encode("utf-8"), file_name=f"{symbol}_zone_7of7_backward_forward.csv", mime="text/csv")
    else:
        st.info("এই শেয়ারে পরীক্ষার জন্য কোনো Demand/Supply Zone পাওয়া যায়নি।")

    st.subheader("8. Close Price")
    if not x.empty:
        st.line_chart(x.set_index("Date")["Close"])

    st.download_button(
        "Download Structure CSV", structure.to_csv(index=False).encode("utf-8"),
        file_name=f"{symbol}_universal_smc_structure.csv", mime="text/csv"
    )
    st.caption(
        "7/7 গবেষণার সীমাবদ্ধতা: Freshness 3/3 এবং Time-at-Base score প্রয়োগ করা হয়েছে; Strength 2/2 পেতে base-এর পরপর দুইটি একই দিকের exciting candle দিয়ে confirmation ধরা হয়েছে। Gap-ভিত্তিক Strength 2/2 এখনো বাদ, কারণ Gap Theory start formula আলাদাভাবে সম্পূর্ণভাবে যুক্ত হয়নি। অতএব এটি পূর্ণ Rule Book-এর চূড়ান্ত validation নয়। Forward test এখনো zone retest behaviour; Trade Win Rate/PF কেবল C1 Historical SMC Trade Backtest চালানোর পর গণনা করা হয়; Zone Forward Movement থেকে Win Rate/PF গণনা করা হয় না.\n\nগুরুত্বপূর্ণ সীমাবদ্ধতা: এটি Standard SMC diagnostic core। EQH/EQL ও Premium/Discount-এর "
        "কিছু threshold গবেষণামূলক parameter। এটি নিজে থেকে validated buy/sell signal বা লাভের নিশ্চয়তা দেয় না।"
    )
else:
    st.caption("একটি শেয়ার নির্বাচন করে Run Universal SMC Engine চাপুন।")
