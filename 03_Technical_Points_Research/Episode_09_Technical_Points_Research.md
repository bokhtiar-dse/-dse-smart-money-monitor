# Episode 09 — Technical Points Research
## Trading Style: Entry Types, Zone Authenticity, Strength and Context

**Source:** `Hindi Trading Style _ How to Deal with Emotions _ Trading in the Zone _ Episode_9.docx`  
**Source length:** 62 pages  
**Research basis:** Complete Bangla translation (pages 1–62) cross-checked against the Hindi source where page boundaries and technical examples were available.  
**Status:** Research extraction only — not yet an approved engine rule or backtested DSE rule.

---

## 1. Purpose and scope

This document extracts technical concepts from Episode 9 that may be useful for the DSE Smart Money Monitor's Technical Points Engine and SMC analysis. It focuses on:

- Demand/Supply zone construction and entry execution.
- Entry Type 1, 2 and 3 concepts.
- Authentic versus non-authentic zones; tradability versus authenticity.
- Zone reaction, closing quality, freshness and strength.
- Market, sector and trend alignment.
- Multi-timeframe context and trading-style selection.
- Practical chart-reading and execution constraints.

Episode 9 is an instructional lecture, not a fully specified quantitative algorithm. Where exact thresholds, formulae or definitions are absent, this research records the concept without inventing a numeric rule.

## 2. Core distinction: Authenticity is not the same as tradability

A zone can be **non-authentic** because it was formed as a reaction to an earlier zone, rather than from independent buying/selling. However, the speaker does not say that every non-authentic zone must fail.

Key distinctions:

1. **Authenticity:** Does this zone represent an independent and credible origin of buying/selling, or was it created by the reaction of another zone?
2. **Tradability:** Does the zone currently show enough evidence—especially a good reaction/closing and supportive context—to justify considering a trade?
3. A non-authentic zone may still become tradable if its own reaction/closing is sufficiently good.
4. A zone can be non-authentic and still produce a price move; that outcome alone does not make its origin authentic.
5. A reaction-created zone should be checked against the earlier zone that may have caused the reaction.

### Research implication

The Engine should not collapse `Authenticity` and `Tradability` into one binary field. Store them separately, for example:

- `origin_authenticity = authentic | reaction_derived | uncertain`
- `tradability_assessment = strong | conditional | weak | not_assessed`

These are proposed data labels, not finalized production enums.

## 3. Zone-origin and authenticity analysis

### 3.1 Reaction-derived zone

A second Demand Zone may form because price reacts from a first Demand Zone. The first zone's pending buying orders may cause a candle to recover and become a base candle, creating the appearance of a new zone.

Research checks:
- Identify the earlier zone that price touched or reacted from.
- Check whether the newer base/zone was formed during that earlier zone's reaction.
- Check whether the earlier zone's wick or body was touched.
- Consider whether the newer base would likely have existed without the earlier zone's reaction.
- If the new zone is a consequence of the earlier zone's reaction, classify it as reaction-derived/non-authentic rather than independent.

### 3.2 Wick contact matters

The lecture explains that a reaction can be caused by pending orders in the wick, even if price did not reach the earlier zone's body. Therefore:
- Wick-to-wick versus body-to-wick marking changes the boundary, but does not automatically remove the causal relationship.
- A wick touch of the earlier zone can be relevant when judging whether the next zone is reaction-derived.
- Do not mark a newly formed zone authentic merely because the earlier zone's body was not touched.

### 3.3 Independent zone

A newer zone may be treated as independent/authentic when its formation is not caused by the reaction of an earlier zone and it represents a distinct buying/selling event. The lecture illustrates separate Rally–Base–Rally structures and emphasizes checking whether the zones actually relate to one another.

### 3.4 Separate zones versus linked zones

Do not automatically merge every nearby zone. Check:
- Whether the price action of one zone caused the other.
- Whether the earlier zone was touched (including wick contact).
- Whether the newer zone has its own independent leg-out and origin.
- Whether the zones are genuinely separate structures.

The lecture notes that zones can be separate even when they appear close together. Zone merging and intermediate entry placement are mentioned as a later topic (LOTL); this episode does not provide a complete merge algorithm.

## 4. Closing quality and reaction strength

A zone's response after price returns is important. The speaker contrasts:
- A zone that briefly holds price but then breaks.
- A zone with a convincing reaction/closing that shows price was held.
- A weak or unclear close that does not provide sufficient evidence.

A non-authentic zone with a good closing/reaction may be considered tradable, while a non-authentic zone with poor closing and weak follow-through should be treated cautiously.

**Important:** The lecture does not provide a complete mathematical definition of “good closing”, minimum candle body, close location value, or required number of candles. These must not be invented in the Engine.

Potential measurable research variables (to test, not yet approved):
- Candle close relative to proximal/distal boundaries.
- Close location within the candle range.
- Number and size of leg-out candles.
- Whether price holds beyond the zone or quickly returns/breaks it.
- Whether the reaction exceeds the prior reaction's relevant swing/pressure point.

## 5. Market, sector and trend alignment

The lecture repeatedly emphasizes three contextual dimensions:

1. **Market condition/view**
2. **Sector condition/view**
3. **Trend direction**

When market, sector and trend all support the trade direction, weaker or non-authentic zones may still work. When one or more are against the trade, the trader should demand stronger zone quality and stronger confirmation.

The speaker's practical hierarchy:
- Trend and sector are particularly important.
- Market and sector view should be considered alongside the zone.
- When conditions are adverse, seek the strongest available setup rather than forcing a normal-quality setup.
- A high zone score alone is not a substitute for context.

### Engine research direction

Record context as independent evidence rather than silently mixing it into the zone's own score:
- `market_alignment`
- `sector_alignment`
- `trend_alignment`
- `zone_strength`
- `origin_authenticity`
- `reaction_closing_quality`

A future decision layer may combine these fields, but weights and thresholds require DSE-specific validation.

## 6. Entry Types

The lecture describes three entry types. The first two are explained in detail; the third is referenced but is not fully specified in the extracted episode text.

### Entry Type 1 — Set and Forget

- Intended for a very strong/high-quality zone; the lecture uses an illustrative 7/7 level.
- Mark the zone boundaries in advance.
- Entry is placed around the proximal line (the lecture describes a small allowance above it).
- Stop Loss is placed beyond the distal line with some room.
- Once the level is marked, entry and stop are pre-planned.

The lecture's 7/7 example references a fresh zone, two leg-out candles and a limited base-candle count. Treat these as the speaker's example, not a universal formula unless corroborated by earlier course material and tested.

### Entry Type 2 — Wait for confirmation

Used when a zone is not considered strong enough for a direct set-and-forget entry (illustrative 6/7 or 5/7).

Sequence:
1. Price enters the zone.
2. The first candle must close inside the zone.
3. The next candle must open inside the same zone.
4. Entry is taken at the opening of that second candle.
5. If the second candle opens outside the zone, the setup is missed; do not force an entry.
6. Stop-loss placement remains based on the original zone's distal boundary.

Purpose:
- Allow time to see whether the zone can hold price.
- Avoid entering immediately when a weaker zone is first touched.
- Potentially reduce entry-to-stop distance because entry occurs deeper inside the zone.

Limitations:
- Entry may be missed if price reacts before the confirmation sequence.
- Gap up/down may cause the next candle to open outside the zone.
- Confirmation does not guarantee a successful trade.

### Entry Type 3

The episode references Entry Type 3 as another option for weaker zones, but does not provide enough complete, unambiguous procedural detail in this transcript to formalize it. Do not implement or infer Entry Type 3 from this episode alone. Retrieve the relevant earlier/later lesson or source material first.

## 7. Zone marking and boundary notes

- The lecture refers to the highest candle body and lowest wick when defining zone boundaries in its examples.
- Narrow levels may be marked wick-to-wick.
- Proximal and distal lines determine entry and stop reference points.
- The same Entry Type 2 logic is discussed across intraday, hourly, daily and weekly candles.
- Boundary conventions should remain consistent within a backtest; do not change body/wick rules retrospectively to make a setup appear valid.

The exact boundary method can depend on the previously taught zone type and the relevant Drop/Base/Rally structure. Episode 9 alone is not a complete zone-detection specification.

## 8. Trading-style and timeframe context

The lecture discusses:
- AIT / DIT as shorter-term styles.
- WIT / MIT as longer-horizon styles.
- Larger timeframe zones (e.g., 75/125-minute, weekly/monthly context) as potentially stronger than smaller 15-minute execution zones.
- Daily trend may provide additional support to WIT.
- Monthly location can support MIT, with daily execution and weekly trend context.
- The speaker recommends that beginners initially focus more on WIT and MIT, while observing AIT/DIT rather than rushing to trade them.

The episode also notes that a limited set of tracked stocks helps a trader learn each stock's behaviour. Tracking too many stocks may reduce familiarity and execution quality.

**Do not treat the lecture's specific timeframe preferences as universal market laws.** Validate on DSE instruments and actual available candle intervals.

## 9. Timeframe data and charting observations

The Q&A includes a platform-specific discussion:
- TradeTiger may show additional historical data through “Load Local Data” after sustained use.
- The speaker suggests 75- and 125-minute charts, while noting alternatives such as 60/120 minutes.
- A multi-chart layout can display Daily, Weekly and Monthly views together.
- Chart templates can be saved and reloaded.

These are platform/workflow notes, not technical signals. Platform availability and subscription features may change; verify current functionality separately before coding.

## 10. Candidate Technical Points Engine fields

| Field | Research purpose | Episode 9 evidence | Implementation status |
|---|---|---|---|
| Zone origin/authenticity | Independent vs reaction-derived origin | pp. 12–21 | Research candidate |
| Wick interaction | Detect prior-zone wick contact and causal reaction | pp. 15–17 | Research candidate |
| Closing/reaction quality | Assess whether price is held and reacts convincingly | pp. 14–21 | Research candidate |
| Entry confirmation type | Set-and-forget vs close/open confirmation | pp. 2–11 | Rule candidate; needs validation |
| Market alignment | Contextual market support | pp. 21–25, 26–35 | Research candidate |
| Sector alignment | Contextual sector support | pp. 21–25, 26–35 | Research candidate |
| Trend alignment | Higher timeframe directional support | pp. 21–35 | Research candidate |
| Timeframe confluence | Higher timeframe location plus execution timeframe | pp. 31–35 | Research candidate |
| Stock familiarity/behaviour | Track a manageable universe and learn instrument behaviour | pp. 30–32 | Workflow candidate |

### Existing project scoring constraint

The DSE Smart Money Monitor's agreed Technical Points maximum remains **13**:
- Strength 0–2
- Base Candle 0–2
- Freshness 0–3
- MLTFA 1
- EMA 20 1
- RSI 1
- Sector Support 1
- Origin 1
- Trend 1

This Episode 9 research does **not** change that maximum or silently add new points. Authenticity, reaction quality and Entry Type should initially be stored as separate research/decision attributes, then reviewed for overlap with the existing Origin, Strength, Freshness, MLTFA, Sector Support and Trend fields.

## 11. Risks, ambiguity and validation requirements

- The 7/7, 6/7 and 5/7 references are illustrative in this episode; exact scoring formula is not fully restated.
- Entry Type 3 is not sufficiently specified here.
- “Good closing” and “strong reaction” need objective definitions before automation.
- Authenticity is partly causal/contextual and may require historical zone-linking, not only candle shape.
- The episode uses Indian-market examples and platform references; do not assume their numerical behaviour transfers to DSE.
- DSE backtests must include spread, liquidity, price limits, gaps, trading halts, corporate actions and execution constraints.
- Avoid look-ahead bias: a zone's authenticity, reaction and confirmation must be computed only from data available at the time of the hypothetical trade.
- Keep speaker opinions, examples and performance claims attributed; they are not independently verified research results.

## 12. Recommended next research steps

1. Define a reproducible zone identity and parent/child reaction link.
2. Formalize Entry Type 1 and 2 using candle-close/open timestamps.
3. Retrieve the lesson that fully defines Entry Type 3.
4. Define objective closing/reaction-quality measures.
5. Build separate Market, Sector and Trend context labels.
6. Backtest across the project's approved 16-share DSE sample, with marginal/non-marginal groups kept distinct.
7. Compare results by timeframe and Entry Type.
8. Only after validation, propose changes to the existing Technical Points Engine or execution decision layer.

---

**Research conclusion:** Episode 9 contributes a useful conceptual layer—especially zone authenticity versus tradability, reaction-derived zones, confirmation-based entry, and market/sector/trend context. These concepts should enrich research and analysis, but should not be converted directly into production scoring thresholds without explicit definitions and DSE backtesting.
