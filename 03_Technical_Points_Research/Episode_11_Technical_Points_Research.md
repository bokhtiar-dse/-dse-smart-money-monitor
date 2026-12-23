# Episode 11 — Technical Points Research
## When to be Aggressive and When to be Conservative

**Source:** `Hindi When to be Aggressive and When to be Conservative _ Trading in the Zone _ Episode_ 11.docx`  
**Source length:** 61 pages  
**Research basis:** Episode 11 Bangla translation, pages 1–61; page-heading sequence checked against the original DOCX.  
**Status:** Research extraction only. These concepts are candidates for implementation and testing; they are not automatically approved production rules.

## 1. Purpose and project boundary

This episode explains how higher-timeframe Location and Supply/Demand context should constrain lower-timeframe Execution. It is especially relevant to setup qualification, multi-timeframe context, confirmation strength, and the choice between an aggressive or conservative entry.

**Do not change the agreed 13-point Technical Points score because of this episode.** The current score remains:

- Strength: 0–2
- Base Candle: 0–2
- Freshness: 0–3
- MLTFA: 1
- EMA 20: 1
- RSI: 1
- Sector Support: 1
- Origin: 1
- Trend: 1

Episode 11 may provide supporting context fields, warning flags, and research candidates. It does not authorize extra score points or new thresholds without separate approval and DSE backtesting.

## 2. Technical concepts extracted

### 2.1 Higher-timeframe Supply/Demand takes precedence over attractive lower-timeframe Execution

A Daily or intraday Demand setup may look technically attractive while price is approaching or trading inside Monthly, Quarterly, or another higher-timeframe Supply Zone. The speaker repeatedly warns that lower-timeframe Demand may fail when stronger higher-timeframe Supply is active.

**Candidate data fields**
- Nearest active higher-timeframe Supply Zone and its timeframe.
- Distance from current price to the zone's Proximal and Distal Lines.
- Whether price has entered, tested, rejected, or closed beyond the zone.
- Nearest higher-timeframe Demand Zone for short-trade context.

**Engine implication:** A lower-timeframe Long setup should carry a higher-timeframe Supply warning when the target path is obstructed or the entry is directly below an unbroken Supply Zone. The inverse applies to Shorts near higher-timeframe Demand. This should initially be displayed as context/risk metadata, not an automatic rejection rule.

### 2.2 Closing confirmation is stronger than an intrabar penetration

A temporary move through Supply, a wick, or a weak/uncertain candle is not equivalent to a meaningful close beyond the zone. The episode distinguishes a Weekly Closing above Quarterly Supply from a temporary move that later falls back.

**Candidate confirmation states**
1. Approached / not tested.
2. Entered the zone.
3. Tested and rejected.
4. Intrabar penetration without confirmed close.
5. Daily close beyond the zone.
6. Weekly close beyond the zone.
7. Retest after the close, with reaction data.

The timeframe of the close must be stored explicitly. A Daily close must not be mislabeled as a Weekly or Monthly confirmation.

### 2.3 Location, Trend and Execution must be evaluated separately

The episode repeatedly uses the MIT framework:
- Monthly Location.
- Weekly Trend.
- Daily Execution.

It also discusses situations where Intermediate Time Frame execution and Execution Time Frame Demand coincide. This can add confluence, but it does not cancel a higher-timeframe Supply Zone that remains active.

**Candidate fields**
- Location timeframe and zone type.
- Trend timeframe and directional state.
- Execution timeframe, zone, candle/closing quality and trigger.
- Intermediate-timeframe confluence flag.
- Conflicting higher-timeframe zone flag.

Keep these as separate facts so the system can explain why a setup is or is not aligned.

### 2.4 Zone Achievement and Origin context

A zone's value is not determined only by its visual pattern. The episode asks what a Demand or Supply Zone has actually achieved—for example, whether a move from Demand has broken a prior Supply Zone. The origin of a move and the structure that follows are relevant to judging the zone's significance.

**Candidate research attributes**
- Zone origin and parent/child relationship.
- Number and quality of Leg-out candles.
- Whether the zone has broken a prior opposing zone.
- Whether the move produced a meaningful structural achievement.
- Whether the zone remains fresh, has been tested, or has been consumed.

Do not invent a numerical “achievement score” from this lecture. Define and test any measurable rule separately.

### 2.5 Repeated Supply testing and weakening

The speaker discusses how a Supply Zone may react on repeated tests and may eventually be broken. Test count alone is not proof that the next test will break the zone. A strong rejection, higher-timeframe context and closing behaviour still matter.

**Candidate fields:** test count, reaction depth, rejection close, time between tests, and whether the zone was partially or fully penetrated. Backtest each feature independently.

### 2.6 Demand support and higher-timeframe trend sequence

A sequence of Monthly Demand Zones supporting price while successive Supply Zones are eventually broken may indicate sustained upward pressure. The episode presents this as a chart-reading observation, not a guaranteed forecast.

**Candidate fields:** sequence of higher-timeframe Demand supports, successive opposing Supply breaks, and whether the market is making sustained higher-timeframe progress.

### 2.7 Sector and index support as confluence

The Federal Bank / Bank of Baroda example considers the stock's own Demand Zone together with Bank Nifty and Nifty Financial Services / Nifty Demand support. The speaker treats this as additional confidence, not a guarantee that Quarterly Supply will break.

**Candidate fields**
- Stock sector / index mapping.
- Active sector/index Demand or Supply zone.
- Whether stock and sector/index zones are directionally aligned.
- Timestamp and timeframe of the sector/index confirmation.

The mapping must use verified DSE sector constituents and index relationships; do not assume an Indian example's membership or index behaviour applies directly to DSE.

### 2.8 Execution Area quality and closing strength

The episode emphasizes the quality of the Execution Area and its Closing, especially for aggressive setups. A 125-minute or other Intermediate Execution may be considered only when the zone and closing are sufficiently clear; a timeframe label alone does not make a setup valid.

**Candidate observations:** base quality, Leg-out quality, closing position, candle direction, zone size, and alignment with higher timeframe. Avoid adding fixed cutoffs until tested.

### 2.9 Sideways / consolidation context

The Q&A describes mixed Red and Green candles without clear directional progress as a simple visual indication of a Sideways or Range-bound condition. The speaker also notes that proper Trend Analysis requires more than this simplified description.

**Research implication:** Use a formal trend/range classifier only after defining measurable criteria and validating them on DSE data. Mixed candle colours alone should not become a production signal.

### 2.10 EMA 20 and other indicators

EMA 20 appears in the broader discussion as a possible support/resistance and profit-management reference, but Episode 11's central logic is Location, Supply/Demand, Trend, Closing and Execution. No new EMA threshold is specified.

**Project boundary:** Retain EMA 20 only as the already-agreed 1-point Technical Points component. Do not create an additional indicator point from this episode.

## 3. Candidate warning flags (not yet production rules)

- Long setup directly below unbroken Monthly / Quarterly Supply.
- Short setup directly above unbroken Monthly / Quarterly Demand.
- Attractive lower-timeframe Execution conflicting with higher-timeframe Location.
- Intrabar break without close confirmation.
- Weak Execution Area or poor closing.
- New higher-timeframe Supply reached after a lower-timeframe entry signal.
- Sector/index support absent or opposed.
- Price in unclear Sideways / Consolidation context.
- Target path obstructed by a nearby opposing zone.

These flags should explain risk to the user. Their effect on scoring or trade eligibility requires explicit design approval and backtesting.

## 4. DSE Smart Money Monitor implementation research

1. Store zones independently by timeframe; do not collapse Monthly, Weekly and Daily into a single zone record.
2. Track zone lifecycle: fresh, tested, penetrated, closed beyond, retested, invalidated/consumed.
3. Store the exact candle timeframe and close timestamp for every confirmation.
4. Separate Location, Trend, Execution and Sector/Index confluence in the analysis output.
5. Show the nearest opposing higher-timeframe zone and distance to it beside each candidate setup.
6. Explain conflicts in plain language, e.g. “Daily Demand is present, but price remains below unbroken Monthly Supply.”
7. Keep candidate flags separate from the 13-point score until validated.

## 5. Validation requirements

- Test on the approved DSE share universe, with marginal/non-marginal classification preserved.
- Use only data available at the historical decision time; avoid look-ahead from future candle closes.
- Compare Daily-only execution with MIT-style Monthly Location / Weekly Trend / Daily Execution.
- Compare entries before and after higher-timeframe close confirmation.
- Measure outcome by setup type, market regime, sector support and zone lifecycle.
- Include brokerage, slippage, liquidity, price limits and practical DSE execution constraints.
- Report sample size, win rate, expectancy, drawdown, missed trades and false confirmations.
- Do not infer universal thresholds from the speaker's Indian stock examples.

## 6. Conclusion

Episode 11's principal technical contribution is a structured hierarchy: higher-timeframe Location and opposing zones constrain lower-timeframe Execution; closing confirmation matters; sector/index support may add confluence; and a zone's origin, achievement and test history provide context. These are valuable research inputs, but no new score points or fixed thresholds are approved by this document.
