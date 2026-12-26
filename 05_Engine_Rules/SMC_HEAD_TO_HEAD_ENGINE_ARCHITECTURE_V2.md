# Traditional SMC vs Our Custom SMC — Corrected Architecture

**Version:** 2.1  
**Status:** Implementation branch; tests and runtime verification pending.

## Engine A — Traditional SMC
- Remains the unchanged baseline engine.
- Uses the existing causal Standard-SMC core and deterministic Traditional baseline execution model.
- Its own Traditional qualification, entry, stop, target and exit assumptions remain independent of the Custom 7/7 gate.

## Engine B — Our Custom SMC
- Starts with the complete Traditional SMC foundation.
- Adds every applicable approved Custom Rule Book rule. A Custom rule overrides the corresponding Traditional default only where the approved rule explicitly defines a different behaviour.
- If the Custom Rule Book has no separate rule for a parameter, use the Traditional SMC default for that parameter.
- If neither an operational Custom rule nor a usable Traditional default exists, mark it REVIEW_REQUIRED; never invent a value.
- Mandatory qualification gate: Freshness 3/3 + Strength 2/2 + Time-at-Base 2/2 = exactly 7/7.
- Optional points are additional diagnostics/score only. They cannot compensate for a Core score below 7/7.
- Passing 7/7 is a qualification gate, not an entry signal. All applicable entry and execution conditions must also be satisfied.

## Current operational boundary
- The code attaches explicit Core 7/7 evidence to Custom zone candidates.
- Time-at-Base 2/2 has no final operational definition in the current approved material. Therefore it is REVIEW_REQUIRED and no candidate is marked Trade Qualified.
- Traditional fallback execution is run with the same pivot, target, holding-period and fee settings as Engine A. Those rows are displayed only as fallback candidate opportunities, never mislabelled as Custom trades.
- Until a zone passes all 7 Core points, the Custom trade series remains empty and Custom Win Rate, Average R, Profit Factor, Net Return and Drawdown remain N/A / REVIEW_REQUIRED.
- Current zone detector's one-exciting-leg-out implementation does not yet cover the full approved multi-leg-out / qualifying-gap strength matrix. It must not award 2/2 by assumption.

## Shared comparison integrity
- Same symbol, exact same OHLCV rows, date window, pivot settings, target R, maximum holding sessions and fees are passed to both engines.
- Supabase is primary; B2 is fallback only. Sources are not merged.
- No look-ahead data is used for formation-date qualification.
- Retrospective Price Achievement and retest history remain diagnostics and cannot be backdated into a formation-time signal.
- Insufficient or unresolved metrics are labelled N/A / REVIEW_REQUIRED, not fabricated zeros.

## Remaining implementation gates
1. Finalize and approve the Time-at-Base 2/2 operational definition.
2. Complete multi-leg-out and Gap Theory strength scoring, including Episode 18 gap-zone start and no-double-count rules.
3. Implement all remaining approved Custom overrides for zone lifecycle, invalidation, entry buffers/tick schedule, targets and exits.
4. Complete bearish/supply-side trade execution and verify that the default fallback is used only where no Custom override exists.
5. Run Python unit tests, Streamlit runtime tests and real Supabase sample tests before merging or declaring the Lab ready.
