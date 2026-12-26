# SMC Head-to-Head Lab — V1

## Purpose
Run two independent SMC research engines against the same DSE symbol, identical daily OHLCV rows, and identical date window, then compare their evidence and performance without mixing rule sets.

## Engine A — Traditional SMC baseline
V1 reuses the existing causal long-only baseline in `smc_backtest.py`:
- confirmed swing pivots (right bars are waited for);
- bullish liquidity sweep;
- bullish BOS/CHoCH;
- bullish displacement;
- prior bearish candle as Order Block stop reference;
- next-session-open entry;
- fixed configurable R target, maximum holding period, and per-side cost assumption.

This is an explicitly simplified mechanical Traditional-SMC proxy. It is not a claim to encode every discretionary SMC interpretation. It currently produces long-side trade metrics only; it does not yet provide a complete independent bullish-and-bearish Order Block zone catalogue.

## Engine B — Our Custom SMC
V1 reuses `rule_validation_engine.py` to expose candidate Demand/Supply zones and supporting BOS/CHoCH/FVG evidence based on the currently implemented subset of the project rule book.

Important: the current implementation is not yet a complete executable version of every approved rule. In particular, the complete Core 7/7 qualification gate, BC-C17 adjacent-base envelope exception, DSE tick-size schedule, Time-at-Base operational scoring, full invalidation/lifecycle, and complete trade exit/target policy are not fully implemented.

Therefore Custom Engine trade Win Rate, Risk:Reward, Profit Factor, Net Return, and Drawdown are deliberately reported as unavailable / REVIEW_REQUIRED. No fabricated trades or performance figures are generated.

## Comparison integrity
- Both engines receive the same merged and deduplicated source data for each selected symbol.
- Both engines use the same selected pivot confirmation settings and the same selected date window.
- Engine-specific signal rules remain separate.
- Data-source and quality warnings are exposed in the report.
- No look-ahead is permitted; the Traditional baseline uses confirmed pivots.
- Results are research evidence, not a promise of future performance.

## Next implementation gates
1. Complete an independent Traditional SMC zone catalogue (bullish/bearish OB, FVG and liquidity context) with explicit mechanical definitions.
2. Finish translating the approved Custom Rule Book into deterministic executable rules; do not silently fill unresolved rules.
3. Confirm DSE tick-size schedule and entry/stop rounding.
4. Approve a common trade exit/target evaluation policy before comparing Custom Engine trade metrics.
5. Add paired zone outcome scoring with a predeclared evaluation horizon and touch/invalidation definitions.
6. Add tests for causality, same-data parity, same-bar stop/target conflicts, fees, and no-look-ahead behavior.

## Scoreboard policy
V1 displays measured metrics side by side. It does not invent a weighted “overall score” or award a winner when the two engines do not yet produce comparable trade series. A composite score can be added only after the user approves metric weights and eligibility rules.
