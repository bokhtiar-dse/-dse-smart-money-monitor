# Episode 15 — Technical Points Research
## Revision Class | Trading in the Zone

**Source:** Hindi Revision Class | Trading in the Zone | Episode 15  
**Source length:** 56 pages  
**Research status:** Consolidated technical concepts extracted from the revision lecture. These are research notes, not production scoring rules unless separately validated and approved.

## 1. Purpose and scope

Episode 15 is a revision class that reconnects the course's chart-reading workflow: begin with higher-timeframe context, identify Demand and Supply structures, analyse trend and location, move through Intermediate Time Frame context, and select a lower-timeframe execution opportunity. It revisits zone construction, candle behaviour, freshness, strength, multiple-timeframe confluence, trend analysis, confirmation, Trade Score and Entry Types.

The episode uses several Indian-stock chart examples, including ASHOKLEY and Maruti, and speaker-selected price levels. These examples are educational illustrations, not DSE signals or independently verified performance evidence. OCR-unclear chart values have not been reconstructed.

## 2. Technical concepts and candidate features

### 2.1 Top-down chart context and location

- Begin with the broad chart rather than immediately interpreting a small candle or indicator.
- Inspect Yearly, Half-Yearly, Quarterly and Monthly structures where available; identify major historical highs/lows and the Demand/Supply areas from which price has moved.
- Establish where Current Market Price sits relative to the nearest meaningful Demand and Supply Zones.
- Understand whether price is approaching, inside, reacting to, or breaking a higher-timeframe zone.
- A lower-timeframe pattern should not be interpreted independently of the larger structure.
- The episode rejects treating a candle shape, consolidation, or EMA position alone as sufficient evidence of a breakout.

**Candidate data fields:** timeframe; zone type; zone origin; proximal/distal boundaries; first-touch date; number of prior tests; current-price distance; nearest opposing zone; zone overlap across timeframes.

### 2.2 Demand/Supply zone structure

The revision revisits the standard four leg/base patterns:

| Pattern | Sequence | General interpretation |
|---|---|---|
| DBR | Down → Base → Rally | Demand reversal |
| RBR | Rally → Base → Rally | Demand continuation |
| RBD | Rally → Base → Down | Supply reversal |
| DBD | Down → Base → Down | Supply continuation |

- Leg-in is the movement into the base; the Base is the pause/consolidation area; Leg-out is the departure from the base.
- Identify the origin of the impulse and the relationship between the base and the departure.
- Proximal and Distal boundaries define the zone used for chart marking and invalidation analysis.
- A zone's presence does not guarantee a reaction. Price may pass through it or fail to respect it.
- The lecture notes that some moves may not display a conventional visible Base Candle. This is an observation to investigate, not authority to remove the project's existing Base Candle criteria.
- Do not infer a valid zone from a single attractive candle without checking surrounding structure and timeframe.

**Candidate data fields:** pattern class; leg-in direction and magnitude; base candle count and range; leg-out direction, magnitude and displacement; zone height; proximal/distal prices; departure strength; gap/overlap; retest count.

### 2.3 Candle anatomy and buyer/seller behaviour

- Green and Red candles, bodies and wicks are reviewed as representations of price movement during a period.
- The lecture distinguishes strong/impulsive candles from smaller Base candles and discusses buyer/seller balance and imbalance.
- Candle appearance is contextual. A large candle or wick alone is not a complete trade signal.
- A candle's close relative to a zone boundary matters when determining whether a break has been confirmed.
- The speaker discusses pending orders and supply/demand as an explanatory model; this should be treated as a conceptual interpretation, not direct observation of actual order-book quantities.

**Candidate data fields:** body size; upper/lower wick ratio; candle range relative to ATR; close location within range; displacement from zone; volume context if reliable data exists.

### 2.4 Zone freshness, strength and testing

- Freshness is repeatedly considered when choosing between nearby zones.
- Previously tested zones may have less unfilled interest, but the lecture does not provide a universal numerical freshness-decay formula.
- Zone strength should be assessed from its structure and the move away from it, not solely from visual appeal.
- Multiple overlapping Demand Zones from Quarterly, Weekly and Daily charts may provide confluence, but overlapping zones should not be counted as independent evidence without a defined method.
- A stronger-looking zone still can fail; no zone should be treated as guaranteed support or resistance.

**Research candidates:** time since formation; number and depth of retests; departure displacement; base compactness; leg-in/leg-out ratio; higher-timeframe alignment; overlap count; reaction latency; failure rate.

### 2.5 Multiple Time Frame Analysis and curve position

- The lecture separates Location, Intermediate and Execution Time Frames.
- Location establishes the larger structural area; Intermediate analysis evaluates trend/context; Execution identifies the actionable zone and entry.
- Yearly/Half-Yearly/Quarterly/Monthly/Weekly/Daily and 125-minute examples are used in different combinations. Do not infer a universal mapping for every trade style from one illustration.
- Curve Analysis places price relative to the relevant range: Equilibrium, Low/High and Very Low/Very High areas.
- A Demand Zone near a lower part of the relevant curve may offer a more favourable location than buying near the upper end, but this is context—not a standalone entry rule.
- The same principle applies inversely when evaluating Supply.

**Candidate fields:** selected LTF/ITF/HTF mapping; price percentile within the active curve; distance to equilibrium; distance to range extremes; alignment/conflict between timeframes; zone overlap and nearest opposing zone.

### 2.6 Trend and Advanced Trend Analysis

- The episode revisits trend identification using structure and Demand/Supply zones, not only moving averages.
- SMA 50 is presented as a simple supplementary way to observe trend; it is not a replacement for structural analysis.
- Moving averages are lagging indicators. Golden/Death Crossovers and EMA 20 are discussed as additional context/confluence, not standalone entry signals.
- Advanced Trend Analysis considers the sequence and condition of Demand Zones. The speaker illustrates that a trend may be weakening or changing when successive Demand structures are broken.
- A possible two-zone break is a warning/confirmation hypothesis, not proof of a permanent bottom or a guaranteed reversal.
- Trend assessment belongs to the Intermediate Time Frame in the course's framework. Preserve existing project timeframe definitions.

**Candidate fields:** swing sequence (HH/HL/LH/LL); confirmed Demand/Supply breaks; close beyond zone boundary; number of distinct breaks; SMA 50 relationship; EMA 20 relationship; crossover state; trend state by timeframe; conflicting evidence.

### 2.7 Confirmation and structure breaks

- The revision repeatedly advises waiting for confirmation when a large correction or a deep decline makes a zone reaction uncertain.
- Confirmation may involve a relevant opposing zone break and candle close, followed by a new execution Demand/Supply structure.
- A wick beyond a zone is not automatically equivalent to a confirmed close.
- The episode's examples vary by context; do not convert one chart illustration into a universal one-break/two-break threshold.
- For software research, record the exact timeframe, zone boundary, candle close, sequence and subsequent execution structure.

### 2.8 Trade Score and Entry Types

- The lecture revisits Trade Score and multiple Entry Types. Score comparisons in the examples are lecture-specific illustrations and do not authorize a new software score.
- Strength, Base Candle and Freshness remain existing scored categories; multi-timeframe, EMA 20, RSI, Sector Support, Origin and Trend retain their existing approved weights.
- Confirmation Entry is a method of execution/validation, not an additional Technical Points category.
- A setup can be worth monitoring even when it does not qualify for the highest score. Do not alter weights to make an example pass.

## 3. Mapping to the approved DSE Smart Money Monitor Technical Points Engine

The project's approved maximum remains **13 points**. Episode 15 does not authorize any score change.

| Existing category | Approved weight | Episode 15 relevance |
|---|---:|---|
| Strength | 0–2 | Zone departure, candle displacement and confirmed structural evidence may inform the existing category under its approved definition. |
| Base Candle | 0–2 | Leg-in/Base/Leg-out, DBR/RBR/RBD/DBD and base quality are relevant; retain existing criteria. |
| Freshness | 0–3 | Zone testing and retests are discussed; preserve approved freshness rules and thresholds. |
| MLTFA | 1 | Location/Intermediate/Execution alignment and multi-timeframe confluence are central. |
| EMA 20 | 1 | EMA 20 is supplementary confluence only; never a standalone entry or automatic exit rule. |
| RSI | 1 | No new RSI calculation or threshold is established. |
| Sector Support | 1 | No new sector-scoring rule is established. |
| Origin | 1 | Zone origin and the source of the impulse move are discussed as structural context. |
| Trend | 1 | Structural Demand/Supply behaviour and Advanced Trend Analysis may inform the existing Trend point after validation. |
| **Maximum** | **13** | **Unchanged.** |

### Strict scoring boundaries

- Do not add a Confirmation Entry point.
- Do not add separate points for SMA 50, Golden/Death Crossover, EMA 20 beyond its existing one point, curve position, zone overlap, or successive zone breaks.
- Do not change Strength (0–2), Base Candle (0–2), or Freshness (0–3) weights.
- Do not award duplicate MLTFA points for multiple timeframes.
- Do not treat an unconfirmed wick as a confirmed structural break.
- Do not treat lecture Trade Scores as a new software formula.
- No Fundamental Analysis or Holdings/Watchlist module is introduced by this episode.

## 4. Candidate measurable features for future research

1. HTF zone identity, timeframe, origin, boundaries and freshness.
2. Leg-in, base and leg-out measurements for DBR/RBR/RBD/DBD classification.
3. Zone height, base compactness and departure displacement.
4. Number, depth and spacing of retests.
5. Price location on the active curve: Very Low, Low, Equilibrium, High, Very High.
6. Distance to nearest opposing zone and expected reward/risk.
7. Confirmed close beyond proximal/distal boundary, recorded separately from wick penetration.
8. Number of distinct confirmed structural breaks and time between them.
9. Alignment between Location, Intermediate and Execution timeframes.
10. Structural trend state (HH/HL/LH/LL) and Demand/Supply break history.
11. SMA 50 / EMA 20 / crossover states as separate supplementary features.
12. Candle body/wick proportions and volume context, where reliable data is available.
13. Entry type, confirmation timeframe, entry distance and invalidation level.
14. False-break rate, maximum adverse/favourable excursion, holding period and net expectancy.

## 5. Validation and implementation requirements

- Formalize zone detection, DBR/RBR/RBD/DBD classification, proximal/distal boundaries and invalidation before coding.
- Avoid look-ahead bias: a zone, trend change or break must only be recognized using information available at that time.
- Confirm breaks only after the relevant candle closes; keep wick penetration as a separate event.
- Define objective thresholds for base, leg-out strength, freshness, curve bands and trend changes before backtesting.
- Test each timeframe mapping separately; do not mix Monthly/Quarterly location trades with Daily/125-minute execution without explicit cohorts.
- Test overlapping zones with a documented merge/independence rule to avoid double counting.
- Test strong-trend, sideways, gap, illiquid, fast-fall and failed-zone conditions.
- Include transaction costs, realistic fills, slippage and suspension/price-limit conditions relevant to DSE.
- Evaluate across the project's selected 16 shares and marginal/non-marginal groups, across multiple market regimes.
- Compare outcomes with simple baselines and report sample size, win rate, expectancy, drawdown, false-break rate and out-of-sample performance.
- Keep lecture statements, research hypotheses, backtest results and production rules clearly separated.

## 6. What Episode 15 does not establish

- It does not provide a complete machine-readable algorithm for every zone, curve, trend or entry type.
- It does not establish universal numerical thresholds for freshness, strength, curve bands or trend reversal.
- It does not prove that EMA/SMA crossovers or one/two zone breaks guarantee a profitable trade.
- It does not justify using Confirmation Entry as an extra point.
- It does not authorize any change to the approved 13-point maximum or its weights.
- It does not make speaker-selected Indian-stock chart levels transferable to DSE shares.
- It does not establish guaranteed accuracy, returns or a risk-free trading method.

## 7. Research conclusion

Episode 15 is a consolidation source for the project's technical workflow: higher-timeframe context, Demand/Supply zone structure, curve location, Intermediate Time Frame trend, lower-timeframe execution, confirmation and disciplined score interpretation. Its most useful software contribution is a set of candidate features for structured multi-timeframe and zone-quality research. All candidates must be objectively defined and tested before production use. The Technical Points Engine remains **13 points**, unchanged.
