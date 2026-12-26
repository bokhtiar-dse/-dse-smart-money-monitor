# Traditional SMC vs Custom SMC Engine V2 — Architecture

**Version:** 3.0  
**Branch:** `feature/custom-smc-engine-v2`  
**Status:** Updated implementation; GitHub Actions compile and synthetic test workflow passed (run 51930419697). Live Supabase/Streamlit validation remains pending.

## Engine A — Traditional SMC
- Remains unchanged by this implementation.
- Uses the existing causal Standard-SMC diagnostics and deterministic Traditional baseline execution model.
- Its own Traditional qualification, entry, stop, target and exit assumptions remain independent of Custom Core 7/7.
- The current baseline is explicitly a long-only mechanical proxy, not a complete encoding of every discretionary Traditional SMC interpretation.

## Engine B — Custom SMC Engine V2
- Implemented as a separate module: `custom_smc_engine_v2.py`.
- Uses the existing Standard-SMC diagnostic foundation and project Rule Validation zone candidates.
- Uses the exact same Traditional SMC backtest execution function as Engine A; the only additional filter is a linked, fresh Core 7/7 Demand zone overlapping the signal's Order Block.
- The old `custom_smc_engine.py` is retained as a legacy module; the Head-to-Head Lab now imports V2.
- Custom Rule Book overrides apply only where the approved rule explicitly defines a different operational behaviour. Where no custom override exists, retain the Traditional default; where neither is operational, show REVIEW_REQUIRED.

## Mandatory Core 7/7 scoring

### Freshness — maximum 3
| Zone state | Score |
|---|---:|
| Fresh / no completed test | 3 |
| Tested once | 1.5 |
| Tested twice or more | 0 |

A completed test is counted when price touches the Proximal Line and subsequently closes out in the zone's departure direction. The detector counts each completed touch/exit cycle once. Demand and Supply are mirrored.

### Strength — maximum 2
| Leg-out evidence | Score |
|---|---:|
| Base-to-leg-out range gap | 2 |
| Two or more consecutive exciting candles | 2 |
| One exciting candle, no gap | 1 |

Exciting Candle anatomy uses the approved strict body/range greater-than-50% test and directional close. A gap takes precedence; strength is capped at 2 and is never double-counted.

**Gap limitation:** V2 currently uses a transparent Base-to-Leg-out range non-overlap proxy. Episode 18's detailed Gap Zone Start formula and remaining Gap Theory refinement are still outstanding. The output labels this proxy explicitly; it is not presented as a fully validated Episode 18 implementation.

### Time at Base — maximum 2
| Number of Base Candles | Score |
|---|---:|
| 1–3 | 2 |
| 4–5 | 1 |
| More than 5 | 0 |

A zone is Core-qualified only when Freshness=3, Strength=2 and Time-at-Base=2, giving exactly 7/7. Optional points cannot compensate for a Core shortfall. Core 7/7 is a qualification gate, not an entry signal.

## Optional six points
V2 exposes the six optional components separately:
- MLTFA
- EMA20
- RSI
- Sector Support
- Origin
- Trend

Their score fields remain REVIEW_REQUIRED until each exact approved operational criterion is available in the Rule Book. V2 deliberately does not guess their pass/fail thresholds or report a fabricated Optional total.

## Risk Management / Position Sizing
- Default risk per trade: 1% of Trading Capital.
- Risk Budget = Trading Capital × Risk Percentage.
- Risk per Share = absolute(Entry Price − Stop Loss).
- Risk-based Quantity = floor(Risk Budget / Risk per Share).
- For DSE cash-equity sizing, V2 additionally caps quantity by affordable shares (floor(Trading Capital / Entry Price)).
- Brokerage, taxes, slippage, circuit/queue effects and tick-size rounding are excluded and clearly disclosed.
- A calculator is exposed in the Head-to-Head Lab.

## Execution inheritance
- Passing 7/7 alone is not an entry signal. A normal Traditional SMC setup must also occur.
- V2 sends the same OHLCV and common test settings through the same Traditional backtest execution function.
- Entry timing, stop calculation, target, structure-based exit, maximum holding period, fee treatment and trade management are inherited unchanged.
- The sole additional condition is a fresh Core 7/7 Demand zone overlapping the Traditional signal's Order Block at the signal candle.
- Custom trades, Win Rate, Average R, Profit Factor, Net Return and Drawdown are calculated from the resulting filtered trade series.
- The repository's existing Traditional execution implementation is a deterministic long-only proxy. Both engines therefore inherit that current scope; a short-side Supply execution model is not yet present in the baseline.

## Comparison integrity
- Both engines receive the same symbol, source rows, date window and shared pivot settings.
- Supabase remains primary; B2 is fallback only; sources are not merged.
- Invalid OHLCV is excluded from analysis without source mutation; no synthetic candles are generated.
- Historical snapshots can be truncated with `as_of_date`; future observations are excluded before detection and scoring.

## Validation gates
1. Run the Python unit tests and confirm the CI result.
2. Inspect the generated zone score fields against manually verified DSE chart examples.
3. Verify Gap proxy against Episode 18's final Gap Zone Start formula before treating it as fully approved.
4. Complete Optional 6 criteria separately; they are supplementary and do not block trade execution once Core 7/7 and Traditional setup conditions pass.
5. Run Streamlit and a real Supabase sample test before merging or deployment.

**No deployment or profitability claim is made by this experimental implementation. Backtest metrics are calculated from the inherited Traditional execution model with the additional Core 7/7 filter.**
