# Head-to-Head SMC Engines — Architecture and Test Readiness

**Branch:** `feature/head-to-head-smc-engine-lab`  
**Status:** Experimental implementation; not production-ready until runtime tests pass.

## Engine A — Traditional SMC
- Shared causal Standard-SMC diagnostics: confirmed swing structure, BOS/CHoCH, FVG, Order Block references, EQH/EQL liquidity pools, rolling premium/discount.
- Existing mechanical trade baseline: bullish liquidity sweep + confirmed BOS/CHoCH + displacement + bearish-candle OB reference.
- Long-only trade execution in this version. It is a deterministic baseline proxy, not a complete encoding of all discretionary Traditional SMC practice.
- Experimental assumptions (not universal rules): equal-level tolerance, lookback windows, fixed target R, next-session entry, stop-first same-bar collision.

## Engine B — Our Custom SMC
- Runs the same Standard-SMC core first.
- Applies the project Rule Validation layer on the same OHLCV input.
- Implements the approved Base Candle / Exciting Candle anatomy and Demand/Supply candidate detection currently executable in the rule engine.
- Implements BC-C17 adjacent Base Candle price-envelope exception.
- Preserves candidate zone evidence, PL/DL, Price Achievement, retest/test history, and explicit review statuses.
- No zone is labelled Trade Qualified while Core 7/7 is not fully computable.

## Shared comparison rules
- Same selected share, source, raw rows, date window and common pivot settings are passed to both engines.
- Supabase is the primary historical source; B2 archive is fallback only. The two sources are not merged.
- Duplicate source rows are preserved into the audit input; downstream engines report or handle them according to their validation logic.
- Invalid OHLCV is excluded from analysis, not silently repaired.
- No synthetic candles or look-ahead execution signals are created.

## Metrics deliberately not fabricated
- Composite Total Main Points: no approved common scoring rubric exists for both engines.
- Zone success/failure and Zone Accuracy: outcome/invalidation definition is not fully approved.
- Custom trades, Win Rate, R:R, PF, Net Profit and Drawdown: Time-at-Base 2/2, complete Core 7/7 execution, tick/buffer, invalidation and target/exit policy are not all operationally resolved.
- Such fields remain `N/A` or `REVIEW_REQUIRED`, not zero.

## Remaining implementation / validation gates
1. Full Traditional-SMC bearish short-side and complete standard supply/demand zone model.
2. Full Custom Rule Book operationalisation: Gap Theory (including Episode 18 gap-zone start formula), gap eligibility/no-double-count, MTA data alignment, lower-timeframe base search, Time-at-Base, invalidation/lifecycle and entry/exit.
3. Common trade execution policy once approved or explicitly configured as experimental by the user.
4. Python syntax/import tests, unit tests, Streamlit runtime test and real Supabase sample run.
5. Compare engines on identical selected DSE samples only after the above readiness gates are visible.

**Important:** This branch is a research implementation. It has not been runtime-verified or deployed. Do not interpret its current outputs as validated trading performance.
