# Episode 12 — Technical Points Research
## Moving Average and their Correlation

**Source:** `Hindi Moving Average and their Correlation _ Trading in the Zone _ Episode_ 12.docx`  
**Source length:** 53 pages  
**Research basis:** Complete Bangla translation, pages 1–53, checked against the original Hindi DOCX page sequence and source timestamps.  
**Status:** Research extraction only. Candidate features require explicit definitions, DSE backtesting and approval before implementation.

## 1. Project boundary: do not alter the 13-point score

The agreed Technical Points score remains unchanged:

| Component | Current points |
|---|---:|
| Strength | 0–2 |
| Base Candle | 0–2 |
| Freshness | 0–3 |
| MLTFA | 1 |
| EMA 20 | 1 |
| RSI | 1 |
| Sector Support | 1 |
| Origin | 1 |
| Trend | 1 |
| **Maximum** | **13** |

Episode 12 discusses Golden/Death Crossover as an **optional extra Trade Score / confluence observation**. It does not authorize changing the 13-point maximum, deducting points when a crossover is absent, or adding an unapproved permanent score component. Keep any crossover observation outside the approved 13-point score until the user approves a design after DSE validation.

## 2. Moving Average concepts

### 2.1 Simple Moving Average (SMA)
- SMA is the arithmetic average of closing prices over the selected rolling period.
- SMA 50 uses the latest 50 candle closing prices; when a new candle is added, the oldest candle leaves the calculation window.
- SMA 1 follows one closing price; SMA 2 averages the latest two closes; a short-period average responds faster than a long-period average.
- A 50-period average is smoother and slower than a 2-, 5- or 10-period average.
- The average can rise while the current price falls, or fall while price rises, because the calculation depends on both the incoming close and the old close that rolls out.
- SMA is a lagging indicator; a large-period average may take time to turn after a sharp price reversal.
- Moving Averages must be calculated independently for each chart timeframe. A 50-period Daily MA and 50-period Weekly MA represent different candle windows and trend contexts.

### 2.2 Exponential Moving Average (EMA)
- EMA gives greater weight to more recent prices than SMA, so it generally reacts faster to recent price movement.
- EMA 50 tends to track price more closely than SMA 50.
- The lesson identifies EMA as more important for the speaker's method; the exact EMA calculation is software-managed and traders do not need to memorize its formula.
- EMA 20 and EMA 50 are displayed together for the crossover explanation.
- The episode previews EMA 20 as a major tool for the next lesson; this episode does not establish a complete standalone EMA 20 entry system.

### 2.3 Linear Weighted Moving Average (LWMA / WMA)
- LWMA/WMA is mentioned as another weighted average that can react faster than EMA.
- The speaker does not develop a full LWMA method in this episode.
- Do not add LWMA to the scoring engine or make it a required indicator based only on this brief mention.

## 3. Golden Crossover and Death Crossover

### 3.1 Definitions
- **Golden Crossover:** the lower-period Moving Average crosses the higher-period Moving Average upward. In the episode's EMA 20/EMA 50 example, EMA 20 crosses above EMA 50.
- **Death Crossover:** the lower-period Moving Average crosses the higher-period Moving Average downward. In the example, EMA 20 crosses below EMA 50.

### 3.2 Zone relationship
The crossover is relevant only when it is aligned with the corresponding Demand/Supply context:
- Golden Crossover should occur in or near a Demand Zone.
- Death Crossover should occur in or near a Supply Zone.
- Consider whether it is near the zone's Proximal/Distal boundaries and Entry/Base/Leg-in/Leg-out structure.
- A crossover far away from the relevant zone should not be treated as extra confirmation for that zone.
- The episode allows some practical tolerance around the Leg-in/Leg-out candles; it does not specify a numeric distance threshold.

### 3.3 Timeframe
- Check the crossover primarily on the **Execution Timeframe**.
- It may also be considered on the **Intermediate Timeframe (ITF)** if it is not present on the Execution Timeframe.
- It is not mandatory for Location, Intermediate and Execution timeframes all to show a crossover simultaneously.
- Store the exact timeframe and candle timestamp; do not mix signals from different timeframe calculations.

### 3.4 Market regime
- The speaker restricts the crossover concept to Trending Markets (Uptrend or Downtrend).
- It should not be used in Sideways/Range-bound conditions, where the averages may repeatedly cross and produce unstable signals.
- A formal DSE trend/range classifier must be defined and backtested separately; the episode does not provide a numeric regime threshold.

## 4. What the crossover is — and is not

**It may be researched as:**
- Optional additional confluence for an already-valid Demand/Supply setup.
- An explanatory context label alongside Location, Trend and Execution.
- A possible optional extra Trade Score observation, kept separate from the approved 13-point score until approved.

**It must not be treated as:**
- A standalone Buy signal at Golden Crossover.
- A standalone Sell signal at Death Crossover.
- A reason to search for crossovers first and invent a trade setup afterwards.
- A mandatory condition for taking an otherwise valid setup.
- An automatic exit, square-off or trailing rule.
- A reason to ignore a stronger opposing higher-timeframe zone or weak base setup.

The episode explicitly warns that a small price move can cause a Death Crossover and a subsequent candle can quickly cause a Golden Crossover. Such whipsaws can prompt repeated selling and buying at poor prices.

## 5. Candidate data fields for the DSE Smart Money Monitor

Keep these fields informational and independently auditable:

- Moving Average type: SMA / EMA / LWMA.
- Period and applied price (close, unless a future approved design specifies otherwise).
- Chart timeframe and candle timestamp.
- Current MA value and previous MA value.
- Current relationship: lower MA above / below higher MA.
- Crossover event: Golden / Death / none.
- Event timestamp and confirmation candle.
- Market regime: trending up / trending down / sideways / undetermined.
- Relevant Demand/Supply zone ID and timeframe.
- Distance to Proximal and Distal boundaries.
- Relation to Entry/Base/Leg-in/Leg-out.
- Whether crossover is on Execution or Intermediate Timeframe.
- Higher-timeframe conflict flag.
- Whether the crossover is being displayed as optional confluence only.

Avoid using a crossover that is not confirmed by completed candles unless a separately approved intrabar mode is clearly labelled as provisional.

## 6. Chart and alert observations

- The episode demonstrates marking and tracking multiple timeframe zones and setting a Price Alert with a message that records the setup rationale.
- Price alerts should identify the stock, relevant zone/setup and reason for monitoring; an alert is not an entry instruction.
- Rectangle/box display settings (Demand/Supply colours, border and opacity) are chart usability preferences, not technical signals.
- TradingView is preferred by the speaker because chart markings sync across devices; this is a platform-workflow observation, not evidence of superior signal accuracy.

## 7. DSE validation plan

1. Use the approved DSE test universe and preserve marginal/non-marginal classifications.
2. Calculate SMA/EMA from validated OHLCV data, separately for each timeframe and without look-ahead.
3. Confirm that each crossover is generated only after the relevant candle closes.
4. Compare valid Demand/Golden and Supply/Death combinations against otherwise similar setups without crossover.
5. Separate trending and sideways regimes using a predefined, tested classifier.
6. Compare Execution-Timeframe crossover with Intermediate-Timeframe-only crossover.
7. Test proximity to zone boundaries and Leg-in/Leg-out as separate features; do not invent thresholds from the lecture.
8. Measure sample size, win rate, expectancy, average R, drawdown, false crossover/whipsaw frequency, missed trades and incremental value beyond the existing setup.
9. Include brokerage, slippage, liquidity, gaps, price limits and realistic DSE execution assumptions.
10. Do not change the 13-point score or deploy automatic Buy/Sell/Exit behaviour without explicit approval and out-of-sample validation.

## 8. Conclusion

Episode 12's technical contribution is the explanation of rolling Moving Average behaviour, the faster response of EMA to recent prices, and the limited use of EMA 20/50 Golden/Death Crossovers as optional confluence near matching Demand/Supply zones in trending markets. The core Demand-Supply and top-down setup remains primary. Crossover is not a standalone trading system and does not change the approved 13-point Technical Points score.
