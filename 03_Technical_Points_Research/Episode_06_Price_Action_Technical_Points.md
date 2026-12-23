# Episode 6 — Price Action Behind the Candles
## Technical Points Research

**Source:** Hindi Price Action Behind the Candles — Trading in the Zone, Episode 6  
**Source length:** 59 pages  
**Primary source record:** ChatGPT Library raw Hindi DOCX  
**Derived from:** `02_Bangla_Translations/Episode_06_Bangla_Translation.md`  
**Status:** Research extraction; not yet converted into executable/automated rules.

---

## 1. Purpose and scope

This document extracts the technical concepts taught in Episode 6. It focuses on how to read the logic inside candles and how to assess the quality, origin and context of Demand/Supply structures.

The episode is primarily a qualitative Price Action lesson. It does **not** provide a fully quantified indicator, universal threshold, guaranteed entry signal, or statistically validated win rate. Any future engine implementation must define measurable conditions separately and backtest them before production use.

## 2. Closing Concept

### 2.1 Demand-side closing
- In a Demand structure, inspect whether the bullish Leg-out candle closes above the relevant Leg-in candle range/upper boundary.
- A wick that trades above the reference level but closes back below it does not demonstrate that buyers held that higher price.
- A close above the relevant range is evidence of stronger buyer control and the ability to sustain price above the prior selling area.
- A marginal close or a close above only one selected candle is not enough if the relevant structure includes multiple Base/Leg-in candles. Evaluate the complete meaningful range.

### 2.2 Supply-side closing
- Apply the reverse logic to Supply: inspect whether the bearish Leg-out candle closes below the relevant bullish Leg-in range/lower boundary.
- A downside wick without a close below the relevant range is weaker evidence than a sustained close below it.

### 2.3 Interpretation limits
- Strong closing improves confidence; it does not guarantee that a zone will work.
- A zone can still react without an ideal close, but reaction alone does not establish high quality.
- Closing must be interpreted with displacement, imbalance, origin, nearby opposing zones and higher-timeframe context.

## 3. Pending orders and opposing zones

- Prior candle extremes and the Origin area may contain pending buy/sell interest.
- A Supply area that has already caused a meaningful decline has demonstrated selling response; an opposing Demand area that merely rallied into that Supply has not necessarily proved it can overcome those sellers.
- If Demand drives price through the relevant Supply range and closes above it, this is stronger evidence that buyers absorbed/overcame the pending selling pressure.
- The mirror logic applies when Supply overcomes a prior Demand area.
- Distinguish a zone that has demonstrated a reaction from one whose strength is still unproven.

## 4. Significant Gap + Base Candle

- A significant Gap followed by a Base Candle can represent an “invisible” or embedded exciting/impulsive move within the Base structure.
- Gap-up opening can indicate buying pressure before regular trading; Gap-down can indicate selling pressure.
- If price gaps and then remains around the same area during the session, the Base may represent an ongoing buyer-seller contest rather than clean directional displacement.
- Do not classify every gap-plus-base formation as a strong zone automatically. Confirm actual movement, closing, displacement and the presence of opposing supply/demand.

## 5. Origin of Buying and Selling

- Identify the actual price area from which meaningful imbalance/displacement originated.
- The whole Base cluster may contain a buyer-seller battle, while the actual Origin of the move may be narrower or located at a different candle within that cluster.
- Multiple Base Candles do not mean every candle should be marked as an independent valid zone.
- Consider where price actually turned/left the area and where the relevant pending orders may be concentrated.
- The same Origin logic applies to Demand and Supply.

### 5.1 Marking alternatives
- A broad zone can include the whole meaningful Base structure.
- A narrower Origin-based zone can provide a tighter entry and potentially smaller stop distance, but may be missed.
- Wick-to-Wick marking may be considered where the structure and movement support it; it is not a universal instruction to mark every multi-candle base this way.
- Compare the resulting stop distance and reward opportunity rather than selecting a marking style by habit.

## 6. Distribution of Buying and Selling

- Repeated Gap-up opens and Base Candles, where price repeatedly attempts to rise but closes/holds around a similar area, can represent distributed buying and ongoing seller challenge.
- Buyers may be spread across several price levels rather than concentrated at one clear Origin.
- When pending buyers are distributed, they may lack the unity of a single concentrated demand area.
- Whether price eventually rises or falls depends on the relative strength and persistence of buying and selling pressure.
- The Supply-side equivalent is Distribution of Selling.
- A clean entry and stop may not be available on the current timeframe; inspect a smaller or larger timeframe rather than forcing a level.

## 7. Garbage Area and invalid/weak structures

- A cluster of Base Candles without meaningful displacement/imbalance should not automatically be labelled DBR, DBD, RBR or RBD.
- If the supposed Leg-out cannot escape the relevant Base range, the pattern may have achieved nothing and should not be treated as a proper zone merely because its candle sequence resembles a textbook pattern.
- When the whole cluster is a Garbage Area, treat the full cluster as such rather than cherry-picking one candle to manufacture a zone.
- Multiple Base Candles can weaken a zone. Stronger/more explosive Leg-out displacement or multiple meaningful Leg-out candles may improve the structure, but must be judged from the actual chart.
- A new zone should meaningfully escape the old Garbage/Consolidation range; otherwise it may still be part of the same congested structure.
- If a chart is ambiguous, inspect another timeframe or leave the area unmarked.

## 8. Pattern labels versus actual Price Action

- DBR/ RBR / DBD / RBD labels are secondary to what price actually achieved.
- Candle colour or unusual candle ordering alone does not decide validity.
- If the underlying OHLC movement is unchanged, a different opening/visual appearance may not alter the actual move being analysed.
- Do not force a named pattern where the movement lacks meaningful displacement or a clear Origin.
- Practical interpretation of chart structure is allowed, but later systematic trading/risk rules should not be casually altered.

## 9. Multi-timeframe context

- A Monthly or Weekly Demand/Supply zone can explain price behaviour visible on the Daily chart.
- A large timeframe zone may contain a long consolidation or buyer-seller battle; it does not imply an immediate breakout.
- Inspect lower timeframes to understand the price action that occurred inside a monthly candle/zone.
- When the Daily chart has no clean Origin or entry, inspect Weekly/Monthly or a smaller execution timeframe.
- Higher-timeframe support/resistance is context, not an automatic entry trigger.

## 10. Zone quality and uncertainty

Evaluate a candidate zone using a combination of:
1. Closing relative to the full relevant Leg-in/Base range.
2. Strength and explosiveness of the Leg-out.
3. Presence and clarity of imbalance/displacement.
4. Clarity of the true Origin.
5. Number and arrangement of Base Candles.
6. Whether the structure escapes prior congestion/Garbage Area.
7. Nearby opposing zones and pending orders.
8. Higher-timeframe context.
9. Whether price has already reacted to or consumed the zone.

No single factor guarantees success. Even a good-looking zone can fail because larger participants' order flow can overwhelm it.

## 11. Technical review checklist

Before treating a structure as a candidate Demand/Supply zone, ask:

- [ ] Is there meaningful displacement away from the area?
- [ ] Did the Leg-out close beyond the complete relevant Leg-in/Base range?
- [ ] Is the move more than a wick excursion?
- [ ] Is the actual Origin identifiable?
- [ ] Are multiple Base Candles part of one congested/Garbage Area?
- [ ] Did price genuinely escape that area?
- [ ] Is there a nearby opposing zone or pending order area?
- [ ] Does a higher timeframe change the interpretation?
- [ ] Is the proposed marking broad or Origin-based, and why?
- [ ] Is the chart too unclear to mark reliably?

## 12. Engine-development notes

These are qualitative concepts, not ready-to-code thresholds. Before using them in a Technical Points Engine:
- Define exact swing/leg/base detection rules independently.
- Specify which candle/range is the “relevant” Leg-in range when there are multiple candles.
- Quantify significant gap, displacement, imbalance and explosive Leg-out using DSE OHLCV data.
- Define objective tests for Garbage Area and Distribution rather than relying on visual judgement alone.
- Keep a confidence/quality score separate from a binary “valid/invalid” label.
- Backtest across multiple DSE shares and timeframes, including failed zones and ambiguous examples.
- Avoid look-ahead bias when identifying fresh zones and subsequent reactions.

---

**Research status:** Episode 6 technical concepts extracted. Requires operational definitions and empirical validation before engine integration.
