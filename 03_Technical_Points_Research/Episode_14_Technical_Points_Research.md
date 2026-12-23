# Episode 14 — Technical Points Research
## Trading Against the Trend with the Help of Confirmation Entry

**Source:** Hindi Trading against the Trend | Trading in the Zone | Episode 14  
**Source length:** 51 pages  
**Research status:** Candidate concepts only; not yet validated for production use.

## 1. Research objective

This document extracts technical concepts from Episode 14 that may be relevant to the DSE Smart Money Monitor's technical analysis and Technical Points Engine. The episode focuses on a confirmation-based method for considering a trade against the prevailing trend, particularly when price reaches a higher-timeframe Demand Zone.

The speaker's accuracy and performance statements are lecture claims, not independently verified results. They must not be treated as evidence of a guaranteed win rate.

## 2. Core technical framework taught in the episode

### 2.1 Higher-timeframe location first

- Identify a meaningful Higher Timeframe Demand Zone (for example, Monthly or Quarterly) where a counter-trend reversal may become possible.
- Do not assume that first contact with the zone confirms a reversal.
- Assess the zone's quality, origin, surrounding structure, selling pressure and available room to the next relevant Supply Zone.
- A wide higher-timeframe range may create a large stop distance, distant target and long holding period. The speaker therefore prefers a more precise execution structure rather than automatically trading the entire range.
- Higher-timeframe location is context, not an entry signal by itself.

### 2.2 Confirmation Entry sequence

The principal sequence described is:

1. Price reaches or enters the selected Higher Timeframe Demand Zone.
2. Switch to the Daily chart and identify the nearest relevant Daily Supply Zone above price.
3. Wait for price to break that Supply Zone and **close beyond its Distal boundary**. A wick through the zone without the required close is not sufficient confirmation in the method described.
4. After confirmation, identify the newly formed Daily Demand Zone associated with the move.
5. Consider execution from that Demand Zone, with the protective Stop Loss below the relevant Demand structure, according to the setup's actual boundaries.
6. Select a target using the next meaningful higher-timeframe Supply Zone or other pre-identified opposing structure; do not automatically exit at every minor Daily Supply Zone.

This is a research representation of the lecture method, not an automatic buy signal. The exact zone-construction algorithm, candle rules and execution tolerances must be specified before coding.

### 2.3 One break versus two-break confirmation

The episode distinguishes the confirmation burden according to higher-timeframe support:

- Where a strong Monthly/Quarterly Demand Zone provides meaningful support, the speaker discusses a single relevant Supply Zone break and close as possible confirmation.
- Where such higher-timeframe support is absent or weak, the speaker discusses waiting for two consecutive relevant Supply Zone breaks and closes before treating the reversal as sufficiently confirmed.
- These are conditional lecture rules, not universal market laws. The project must define what qualifies as a strong higher-timeframe zone and a consecutive structural break before testing.

### 2.4 All-Time Low and bottom confirmation

In the Q&A, the speaker explains that a stock at an All-Time Low may have no established Demand Zone below current price. In that case, he describes remaining cautious and watching for successive Demand Zone breaks as a possible WIT readiness / bottoming confirmation process.

This explanation is specific to the lecture's zone framework. It must not be generalized into a claim that two breaks prove a permanent bottom. A structural transition can fail, and any implementation must preserve invalidation and risk controls.

### 2.5 Zone quality, origin and execution precision

- Prefer a meaningful, well-formed Demand structure rather than choosing a zone solely because it is closest to price.
- The episode discusses the origin of the move, Base formation, correction structures and the possibility that price can depart a Demand area without a conventional Base Candle.
- The absence of a visible Base Candle is a contextual observation from the speaker, not permission to waive the project's existing Base Candle scoring criteria.
- Distinguish a higher-timeframe location zone from a lower-timeframe execution zone.
- A Daily confirmation is the main practical example. Weekly confirmation may provide stronger context when a nearby Weekly Supply Zone is relevant.
- The episode also discusses 125-minute confirmation in a separate WIT/MIT execution context. Do not merge that example with the higher-timeframe Demand reversal sequence unless separately defined and tested.

### 2.6 Trend state and intermediate timeframe

The episode reiterates that trend analysis should be conducted on the Intermediate Time Frame under the course's framework. The technique for reading trend may vary, but the underlying principles remain consistent.

For the software, trend-state determination must remain separate from the higher-timeframe location and lower-timeframe execution modules. The episode does not provide a complete machine-readable definition of every MIT/WIT/QIT timeframe mapping; retain the project's existing timeframe definitions.

## 3. Mapping to the approved DSE Smart Money Monitor Technical Points Engine

The approved maximum remains **13 points**. Episode 14 does not authorize a change.

| Existing category | Approved weight | Episode 14 research relevance |
|---|---:|---|
| Strength | 0–2 | Confirmed break quality and close beyond Distal may be measured as evidence; do not redefine the existing category without approval. |
| Base Candle | 0–2 | Demand/Supply origin and base structure are relevant context; retain existing Base Candle criteria. |
| Freshness | 0–3 | Zone retests, age and repeated interaction may be relevant; preserve approved freshness rules. |
| MLTFA | 1 | Higher-timeframe Demand support and lower-timeframe confirmation may inform the existing multi-timeframe point. |
| EMA 20 | 1 | No new EMA rule or additional EMA point is established by this episode. |
| RSI | 1 | No new RSI rule is established. |
| Sector Support | 1 | No sector scoring rule is developed in this episode. |
| Origin | 1 | Origin Demand/Supply and the source of the impulse move are discussed as contextual factors. |
| Trend | 1 | Counter-trend context and structural confirmation may inform the existing Trend category only after validation. |
| **Maximum** | **13** | **Unchanged.** |

### Scoring boundaries

- Do not add a separate Confirmation Entry point.
- Do not add another Demand/Supply break point or a second MLTFA point.
- Do not award additional points merely because a stock touches a Monthly/Quarterly Demand Zone.
- Do not change the approved Strength, Base Candle or Freshness weights based on lecture examples.
- EMA 20 remains the existing one-point category; Episode 14 does not justify changing it.
- A setup can be technically interesting while still failing one or more existing scoring criteria. Research labels must not silently alter the score.

## 4. Candidate measurable features for future testing

These are research candidates, not production rules:

1. Higher-timeframe zone identity, timeframe, proximal/distal boundaries, origin and freshness.
2. Price's distance from the higher-timeframe Demand Zone at first contact.
3. Nearest opposing Supply Zone distance and zone quality.
4. Whether a candle body closes beyond the Supply Zone Distal boundary.
5. Number of consecutive confirmed Supply breaks before the new Demand execution structure.
6. New Demand Zone boundaries, formation time and originating impulse.
7. Entry distance from the execution zone and Stop Loss distance below its invalidation boundary.
8. Reward-to-risk to the next relevant higher-timeframe Supply Zone.
9. Whether the setup had strong Monthly/Quarterly Demand support at the time of confirmation.
10. Whether the setup occurred at/near an All-Time Low and whether successive structural breaks occurred.
11. Confirmation timeframe (Daily, Weekly or other explicitly defined timeframe).
12. False-break rate, time from first touch to confirmation, maximum adverse excursion and maximum favourable excursion.

## 5. Validation and implementation requirements

- Define Demand/Supply zone construction, proximal/distal boundaries and zone invalidation consistently.
- Use only information available at the relevant historical time; do not use future candles to construct a zone or confirm a break.
- Confirmation must be evaluated after the candle closes. Intrabar wicks must not be treated as a confirmed close.
- Define the exact relationship between a break, the newly formed Demand Zone and the eligible entry candle.
- Define objective criteria for strong versus weak higher-timeframe Demand support.
- Test one-break and two-break conditions as separate cohorts rather than blending them.
- Include sideways, gap, low-liquidity, overlapping-zone, fast reversal and failed-break cases.
- Measure stop distance, target distance, reward/risk, holding time, false confirmation and slippage.
- Test Daily and Weekly confirmation separately; do not pool different execution timeframes without controls.
- Evaluate across the project's selected DSE shares, marginal/non-marginal groups and multiple market regimes.
- Keep lecture statements, hypotheses, backtest observations and production rules clearly separated.

## 6. What Episode 14 does not establish

- It does not provide a complete automatic zone-detection or zone-merging algorithm.
- It does not provide universal numeric thresholds for zone strength, freshness or confirmation distance.
- It does not prove that one or two structural breaks guarantee a bottom or trend reversal.
- It does not establish a verified 90%+ success rate.
- It does not define a new Technical Points score or authorize a change to the approved 13-point maximum.
- It does not fully specify every MIT/WIT/QIT timeframe mapping or a universal 125-minute confirmation rule.
- It does not justify treating every newly formed Demand Zone as a valid entry without checking context, invalidation and risk.

## 7. Research conclusion

Episode 14 provides a structured counter-trend research hypothesis: begin with a meaningful higher-timeframe Demand location, wait for the relevant opposing Supply Zone to be broken and closed beyond its Distal boundary, then evaluate the newly formed lower-timeframe Demand Zone for execution. The lecture varies the confirmation burden according to the strength of higher-timeframe support and stresses narrow, planned execution rather than trading an unnecessarily wide range.

This method should remain a research candidate until its zones, confirmation sequence, invalidation, targets and timeframe rules are precisely defined and backtested on DSE data. The production Technical Points Engine remains at **13 points**, unchanged.
