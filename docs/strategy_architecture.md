# DSE Smart Money Monitor — Hybrid Strategy Architecture

## Confirmed decisions
- Hybrid strategy: intraday, swing and position setups.
- Flexible holding period: exits follow structure and risk, not a fixed day count.
- All DSE shares are in scope, subject to available data and quality checks.
- No fundamental-analysis module and no holdings/watchlist-management module.
- No automated order execution; signals are research alerts only.

## Target pipeline
1. Market data ingestion: discover the DSE symbol universe and retrieve quotes and daily OHLCV from available free sources.
2. Data quality and freshness gate: validate OHLCV, duplicates, missing candles, stale timestamps, suspensions and corporate actions. Never fabricate candles.
3. SMC context: reuse BOS, CHoCH, MSS, internal/external structure, protected highs/lows, swing points, OB, FVG and liquidity outputs.
4. Hybrid Strategy Builder: classify trend/range/volatility and evaluate intraday, swing and position conditions.
5. Confluence and risk engine: score confirmations; calculate entry zone, invalidation/stop, target and R:R. Block Buy when data is incomplete or stale.
6. All-share scanner and ranking: rank risk-adjusted opportunities; show the best 10 only after scanning the available universe. Show coverage and excluded symbols.
7. Trade plan: proposed entry, stop, target, R:R and risk-based quantity.
8. Active trade monitor: monitor latest quote/structure against SL, target, bearish CHoCH, liquidity sweep and trailing-stop conditions. Label delayed data.
9. Trade performance ledger: calculate units, purchase cost, current market value, commission, total cost, gain/loss, percentage and duration.

## Proposed modules
- market_universe.py: DSE symbols and scan coverage.
- strategy_engine.py: reusable scoring, setup levels and ranking (initial core added).
- trade_calculator.py: transaction costs, P/L and position sizing.
- active_trade_monitor.py: alert conditions and trailing-stop suggestions.
- news_intelligence.py: DSE disclosures/PSI, dividends, AGM, results and news context.
- app.py: Streamlit presentation and orchestration.

## Signal controls
- No Buy signal from stale or invalid data.
- Missing volume, timeframe or SMC confirmation is disclosed; no silent assumptions.
- A high score is a setup candidate, not a profit guarantee.
- Ranking considers signal quality, liquidity and risk, not just upside.
- Every result should display source, last update time and delay status.
- No broker connection or automatic order execution.

## Development sequence
A. Build and test standalone strategy/ranking engine.
B. Connect all-share symbol source and data cache.
C. Add multi-timeframe and SMC confluence plus Best 10 dashboard.
D. Add trade calculator and trade ledger.
E. Add active trade monitoring and alerts.
F. Add news intelligence and end-to-end tests.

## Validation boundary
The initial scoring thresholds are provisional and must be tested on DSE historical data. This first release is transparent decision support, not a validated predictive model.
