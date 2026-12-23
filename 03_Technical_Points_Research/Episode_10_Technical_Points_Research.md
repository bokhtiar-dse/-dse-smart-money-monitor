# Episode 10 — Technical Points Research
## Risk Management, Position Sizing and Multi-Timeframe Demand/Supply Context

**Source:** `Hindi Risk Management in Stock Market _ Trading in the Zone _ Episode_ 10.docx`  
**Source length:** 59 pages  
**Research basis:** Complete Bangla translation (pages 1–59), checked against the Hindi source pages.  
**Status:** Research extraction only. The ideas below are not automatically approved production rules.

## 1. Purpose and boundary

This document extracts technical concepts that may affect chart interpretation, setup qualification, entry/exit geometry and technical data requirements. The episode is primarily about Risk Management, not a new indicator or a replacement scoring model.

**Important project boundary:** Do not change the agreed 13-point Technical Points score on the basis of this episode. The existing score remains:
- Strength: 0–2
- Base Candle: 0–2
- Freshness: 0–3
- MLTFA: 1
- EMA 20: 1
- RSI: 1
- Sector Support: 1
- Origin: 1
- Trend: 1

The concepts below are research candidates or supporting metadata, not additional points.

## 2. Technical concepts extracted

### 2.1 Entry-to-Stop distance is essential to position sizing
The speaker rejects arbitrary fixed quantities (for example, choosing 100/200/300 shares without reference to the stop). The monetary risk depends on both quantity and the Entry–Stop distance.

Formula presented:
`Quantity = Risk per Trade ÷ (Entry Price − Stop Loss Price)`

For a short position, the distance must be calculated in the correct direction (Stop Loss Price − Entry Price). The transcript's numerical examples illustrate that a wider stop distance results in a smaller quantity for the same risk budget.

**Engine implication:** Entry, stop and quantity should be stored as separate values. Position sizing must be calculated after the technical setup determines the invalidation/stop level; quantity must not determine or distort the technical stop.

### 2.2 Stop Loss must be technically defined before entry
The speaker repeatedly warns against:
- Moving the Stop Loss farther away after entry.
- Holding after Stop Loss is hit in the hope that price returns.
- Averaging/increasing quantity after entry.
- Chasing price after the planned entry is missed.

**Engine implication:** Save the original planned stop and actual stop event. Any post-entry stop modification should be logged as a rule deviation, not silently rewritten as the original plan.

### 2.3 Zone quality depends on context, not only a line or candle
The episode revisits Demand/Supply structures and emphasizes:
- Higher Time Frame Demand can support price while lower timeframe Supply zones are tested.
- A lower timeframe Demand zone that breaks and closes above a higher timeframe Supply zone may demonstrate strength.
- Conversely, a lower timeframe Supply zone that breaks and closes below a higher timeframe Demand zone may demonstrate Supply strength.
- The principle is not restricted to Daily/Weekly; examples include 125-minute versus Daily and Monthly versus Quarterly.
- Repeatedly tested Supply may weaken, but the speaker distinguishes Demand–Supply reasoning from conventional Support–Resistance reasoning.

**Research caution:** These are hypotheses from the speaker's framework. They must be objectively defined and tested; repeated testing does not always guarantee a breakout.

### 2.4 Higher Time Frame location and lower timeframe execution
The episode illustrates a top-down process:
- MIT: mark the broader Monthly location.
- WIT: check Weekly trend/context.
- DIT: define the Daily execution.
- At the actual arrival/entry time, re-check Weekly trend; do not rely only on an old trend reading.

**Engine implication:** Store timestamped timeframe snapshots. The trend state used for a trade must be the state available at the actual entry time, avoiding look-ahead bias.

### 2.5 Consolidation and breakout context
A strong Higher Time Frame Demand zone may be followed by consolidation beneath repeatedly tested Supply. The speaker suggests the probability of a breakout may increase when price is supported by the higher timeframe Demand, even if a lower timeframe close has not yet cleared every tested Supply level.

**Research implication:** Keep two distinct setup classes:
1. Confirmed breakout: candle close above the relevant Supply boundary.
2. Anticipatory/context-supported setup: higher timeframe Demand reaction plus consolidation beneath tested Supply, without confirmed breakout.

Do not merge these classes or present the anticipatory case as a confirmed breakout.

### 2.6 Zone Origin, Base Candle and boundaries
The speaker refers to:
- Base Candle formation after buying pressure appears in a candle wick.
- Proximal and Distal boundaries when several Base Candles form the zone.
- The true Origin of the zone, which may not be identical to the nearest visible Base Candle.
- The possibility that a price reaction from a zone may be temporary if the actual Origin was missed or the zone is approached under strong selling pressure.

**Research implication:** Preserve separate fields for zone boundaries, constituent Base Candles, Origin candidate, approach direction and reaction outcome. Exact Origin selection criteria require cross-episode definition and backtesting.

### 2.7 Closing quality versus contextual evidence
The speaker describes two ways to read price:
- Use closing confirmation beyond a zone boundary.
- In some cases, consider higher timeframe support, the reaction from that support, consolidation and repeated Supply tests even before a decisive close.

**Implementation caution:** Closing confirmation and context-based anticipation must remain separately labelled. A model must not infer a confirmed breakout from contextual support alone.

### 2.8 Range-bound markets and unreliable Support–Resistance levels
The episode shows a range-bound example in which price repeatedly crosses previous highs and lows. This can make a clean Entry and Stop Loss difficult to define using simple Support–Resistance alone.

**Engine implication:** A setup with no defensible invalidation level should be marked “No valid risk geometry / No Trade” rather than manufacturing an entry and stop.

### 2.9 Candle/Price Action and Option time decay
The speaker notes that a price may bounce from Demand and then consolidate, while Option Premium may erode with time. He warns against buying Options merely because price has reached a Demand/Supply area.

**Project implication:** The core share-monitoring engine should not treat a Demand/Supply touch as an Option-buy signal. Option Greeks, implied volatility, expiry and time decay are not sufficiently developed in this episode for automation.

## 3. Candidate technical metadata (not score additions)

| Candidate field | Purpose | Current status |
|---|---|---|
| HTF zone type and timeframe | Monthly/Quarterly/Yearly context | Research candidate |
| LTF execution timeframe | Identify actual trigger chart | Research candidate |
| Zone boundary / Origin | Distinguish proximal, distal and origin | Needs formal definition |
| Zone test count | Track repeated Supply/Demand tests | Backtest required |
| HTF reaction context | Identify support-driven reaction | Backtest required |
| Consolidation-under-Supply flag | Separate anticipatory setup | Backtest required |
| Confirmed break/close flag | Record actual boundary close | Candidate event field |
| Trend snapshot at entry | Prevent stale trend context | Strong data requirement |
| Entry–Stop distance | Position sizing input | Required calculation input |
| Stop modification / post-entry averaging | Execution deviation tracking | Journal/audit field |
| Valid risk geometry | Reject setups without meaningful stop | Candidate validation gate |

## 4. Suggested research tests

1. Compare confirmed close-through-Supply setups with anticipatory higher-timeframe-support setups.
2. Measure outcomes by zone timeframe (Daily, Weekly, Monthly, Quarterly).
3. Compare first test versus repeated tests of Supply/Demand zones.
4. Test whether higher timeframe support changes breakout outcomes during consolidation.
5. Compare zone Origin and nearest Base Candle as separate candidate boundaries.
6. Test range-bound regimes separately from directional regimes.
7. Evaluate the MIT Location → WIT Trend → DIT Execution workflow with trend rechecked at entry.
8. Measure Entry–Stop distance, realized slippage and risk in R-multiples.
9. Exclude or separately classify trades with no objective stop/invalidation level.
10. Test on the project's approved 16-share DSE sample, keeping marginal and non-marginal groups separate.

## 5. DSE-specific safeguards

- Include liquidity, spread, gaps, price limits, circuit restrictions, trading halts and corporate-action adjustments.
- Use only information available at the timestamp of the simulated trade.
- Do not use future candles to label a zone as strong, fresh or confirmed.
- Account for adjusted historical prices and bonus/split events.
- Keep Indian-market examples and instructor observations separate from DSE-validated evidence.
- No numeric threshold should be promoted without sample-size, regime and out-of-sample checks.

## 6. Explicit exclusions / non-conclusions

- No new points are added to the 13-point Technical Points score.
- No Fundamental Analysis fields are introduced.
- No Holdings or Watchlist Management feature is proposed.
- No Option-buying rule is approved.
- Speaker-stated accuracy, return and success expectations are not verified results.
- OCR-unclear numeric examples and unclear terminology (including “GTF”) are not reconstructed.

## 7. Conclusion

Episode 10 contributes technical context around cross-timeframe Demand/Supply strength, consolidation, zone Origin, price closing, trend revalidation and the need for a valid Entry–Stop structure. Its most directly automatable contribution is the separation of technical setup geometry from position sizing and the timestamped top-down workflow. All new concepts remain research candidates pending formal definitions and DSE backtesting.
