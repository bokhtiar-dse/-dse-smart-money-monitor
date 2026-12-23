# Episode 13 — Technical Points Research
## Advanced Trend Analysis and EMA 20

**Source:** Hindi Advanced Trend Analysis | Trading in the Zone | Episode 13  
**Source length:** 64 pages  
**Translation:** `02_Bangla_Translations/Episode_13_Bangla_Translation.md`  
**Status:** Research extraction; not an approved change to the production scoring engine.

---

## 1. Executive summary

Episode 13 covers two connected topics:

1. **EMA 20 as a supplementary price-context tool:** EMA 20 may behave as dynamic support or resistance and can add confluence near a previously identified Demand/Supply zone. It is not a standalone entry, exit, or trend signal.
2. **Advanced Trend Analysis based on Demand/Supply structure:** trend state is assessed by observing successive breaks of relevant Supply or Demand zones, with a close beyond the zone's distal boundary required for a valid break.

The lecture repeatedly prioritizes multi-timeframe Demand/Supply context and price action over moving-average signals. EMA 20 should be reviewed only after the higher-timeframe and execution-area analysis.

## 2. Technical concepts extracted

### 2.1 EMA 20 context

- EMA 20 may act as dynamic Resistance when price is below it and dynamic Support when price is above it.
- A price approach to EMA 20 near a pre-marked Demand/Supply zone can provide additional confluence; it does not guarantee a bounce or rejection.
- EMA 20 may be relevant even when a conventional Demand/Supply zone is not visually obvious, but the lecture does not establish a dependable standalone rule for such cases.
- Repeated tests may weaken the usefulness of the EMA level. Its slope and relationship with price change over time.
- EMA 20 is less useful in sideways conditions; the lecture advises focusing on trending timeframes.
- The speaker distinguishes EMA 20 from EMA 50: EMA 20 is the primary line in this discussion; EMA 50 is retained in the chart context and may be used for conventional trend checking when the advanced method is initially confusing.
- EMA 200 is mentioned but not developed as a rule in this episode.
- A narrowing price-to-EMA gap or a sequence of narrow candles may be worth observing, but is not a confirmed breakout signal by itself.
- EMA interaction must be assessed alongside buyer/seller pressure and the quality of the higher-timeframe zone.

### 2.2 Advanced Trend Analysis — structural state transitions

The lecture describes a price-action framework using successive Demand/Supply zone breaks:

| Current state | First confirmed break | Second confirmed break |
|---|---|---|
| Downtrend | Supply Zone break → Sideways | Further Supply Zone break → Uptrend |
| Uptrend | Demand Zone break → Sideways | Further Demand Zone break → Downtrend |
| Sideways | Supply Zone break → Uptrend | Demand Zone break → Downtrend |

**Break confirmation:** a wick crossing a zone is not enough. The lecture requires a candle close beyond the relevant Distal boundary for the break to count.

This is a lecture-derived framework and must be implemented only after its zone-selection, swing/sequence, and edge-case definitions are specified and backtested.

### 2.3 Correction zones and zone relevance

- A correction area can form a new relevant Supply or Demand area, even where a textbook Base Candle is not obvious.
- A newer correction zone may become more relevant than an older, distant zone.
- Closely spaced zones may need to be assessed together, but the lecture does not provide a complete algorithm for merging zones.
- The origin of a move and the location of the zone in the higher-timeframe structure remain important.
- The method should not mechanically treat every small correction as a valid zone; objective zone-quality criteria are still required.

### 2.4 Multi-timeframe context

- The lecture uses Yearly, Half-Yearly, Quarterly, Monthly, Weekly and Daily views for context, with trending timeframes receiving attention.
- Sideways timeframes are excluded from the EMA-trend alignment check described in the lecture.
- The speaker explicitly reiterates that the project's existing Intermediate Timeframe trend check remains unchanged. Advanced Trend Analysis is an alternative way to assess trend, not a change to the required timeframe.
- Daily candles may help infer Weekly or Monthly structure, but the higher-timeframe chart should be checked directly where available.

## 3. Mapping to the approved DSE Smart Money Monitor Technical Points Engine

The approved maximum remains **13 points**:

| Existing category | Approved weight | Episode 13 relevance |
|---|---:|---|
| Strength | 0–2 | Structural break strength and close quality may be studied as evidence; do not redefine this category without approval. |
| Base Candle | 0–2 | Correction-zone discussion may inform research, but does not replace the existing Base Candle criteria. |
| Freshness | 0–3 | Repeated tests and zone freshness are relevant context; retain the approved freshness rules. |
| MLTFA | 1 | Multi-timeframe Demand/Supply and trend alignment may support the existing point. |
| EMA 20 | 1 | EMA 20 is already an approved one-point category. Use only as supplementary confluence, not as a new point. |
| RSI | 1 | No new RSI rule is established in this episode. |
| Sector Support | 1 | Sector Analysis is previewed, not developed into a scoring rule here. |
| Origin | 1 | The origin of a move and newer correction zones are discussed as contextual factors. |
| Trend | 1 | Advanced Trend Analysis may inform the existing Trend category after validation. |
| **Maximum** | **13** | **Unchanged.** |

### Important scoring boundary

The speaker discusses possible extra EMA-related scoring in the lecture. This is source material only. The project's approved engine already includes **EMA 20 = 1 point**. Do not add another EMA point, increase the maximum, or double-count EMA alignment. Any change requires explicit user approval and DSE-specific backtesting.

## 4. Candidate measurable features for future testing

These are research candidates, not production rules:

1. Close beyond Distal boundary: record direction, candle close, zone ID and timeframe.
2. Break sequence count: distinguish first and second confirmed Supply/Demand breaks.
3. Trend-state transition: store prior state, triggering zone, break timestamp and new state.
4. EMA 20 distance: percentage distance between close and EMA 20 at the execution zone.
5. EMA 20 slope: quantify slope over a fixed, tested lookback rather than relying on visual judgement.
6. EMA interaction count: number of prior meaningful tests of the same EMA region.
7. Multi-timeframe alignment: compare EMA/price position only on timeframes classified as trending.
8. Zone recency: compare newer correction zones with older zones using explicit age and structure criteria.
9. Higher-timeframe confluence: record whether the execution zone overlaps or is supported by a higher-timeframe Demand/Supply area.

## 5. Validation requirements and cautions

- Define zone construction and Distal boundary consistently before coding.
- Avoid look-ahead bias: a zone or trend-state change must not be available to the algorithm before its confirmation candle closes.
- Test sideways, gap, low-liquidity, overlapping-zone and rapid-reversal cases.
- Separate first-break transition from second-break confirmation; do not collapse both into a single binary trend signal.
- Measure false-break frequency and time-to-confirmation.
- Compare EMA 20 confluence against the same setup without EMA confluence to establish whether it adds measurable value.
- Test repeated EMA touches and slope changes instead of assuming each interaction is equivalent.
- Evaluate across the project's selected DSE shares, marginal/non-marginal groups and multiple market regimes.
- Keep lecture claims, hypotheses and verified backtest results clearly separated.

## 6. Items not established by Episode 13

- No complete algorithm for automatic zone detection or zone merging.
- No precise numeric threshold for EMA 20 distance, slope, or number of tests.
- No standalone EMA 20 entry/exit rule.
- No confirmed new score weight beyond the approved 13-point engine.
- No fully specified rule for trading against the trend after the first structural break; the topic is only previewed.
- No evidence in this episode that the speaker's performance claims are independently verified.

## 7. Research conclusion

Episode 13 supports researching a price-action trend-state engine based on confirmed successive Supply/Demand breaks, and treating EMA 20 as a supplementary confluence feature. The production Technical Points Engine remains at 13 points, with EMA 20 worth one point only. All candidate features require precise definitions, leakage-safe implementation and DSE backtesting before adoption.
