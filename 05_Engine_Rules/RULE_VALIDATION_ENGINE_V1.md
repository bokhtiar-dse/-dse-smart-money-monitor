# Rule Validation Engine — Experimental v1

**Status:** Research-only prototype; not a live signal or order engine.  
**Engine:** `rule_validation_engine.py`  
**Dashboard:** `pages/4_Rule_Validation_Lab.py`

## Included
- Single-symbol and multi-symbol daily OHLCV diagnostics using existing Supabase and B2 loaders.
- Data quality gate: missing fields, invalid OHLCV, duplicate dates, and explicit excluded-row counts. Source records are not modified.
- Demand and Supply zone candidate detection using the currently measurable Base Candle combined-wick condition, >50% Exciting Candle anatomy, direction, and the documented standard PL/DL boundary formulas.
- Causal swing-pivot BOS / CHoCH diagnostics. Pivot left/right settings are exposed as research parameters, not approved thresholds.
- Three-candle bullish/bearish FVG diagnostics.
- Zone evidence export and batch summary export.

## Important implementation boundaries
- Candidate labels are not confirmed Trade Qualified setups.
- Supply candidate rules are mirrored experimental rules; unresolved items remain REVIEW_REQUIRED.
- Standard SMC Order Block, liquidity equal-high/low tolerance, inducement, and premium/discount trade decisions are not promoted to signals because their operational thresholds/definitions are not yet fixed in the approved project rules. They remain future research work.
- No win rate, profit factor, or drawdown is reported. The complete Time-at-Base definition, invalidation, and deterministic trade exit model are not fully specified. Reporting those metrics now would fabricate a backtest.
- Intraday MTA is not fabricated from Daily OHLCV. This v1 uses genuine Daily data only.
- No synthetic candles, forward-filled prices, or silent OHLCV repairs.
- No changes to legacy backtest pages or live dashboard behaviour.

## Next validation work
1. Verify zone grouping edge cases against source examples.
2. Resolve Supply DBD exceptional marking and lifecycle/invalidation.
3. Complete Time-at-Base 2/2 operational definition.
4. Confirm tick-size schedule and one-tick Entry/SL calculation.
5. Define deterministic trade exits and costs before computing trade performance metrics.
6. Add validated OB/liquidity/inducement/premium-discount modules after their operational rules are documented.
