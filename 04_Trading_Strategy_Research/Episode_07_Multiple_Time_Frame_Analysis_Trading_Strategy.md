# Episode 07 — Multiple Time Frame Analysis
## Trading Strategy Research

**Source:** Episode 7 Hindi raw transcript (52 pages)  
**Derived from:** `02_Bangla_Translations/Episode_07_Bangla_Translation.md`  
**Purpose:** Convert the lesson into a repeatable research workflow. This is a candidate strategy framework, not a validated or investment recommendation.

---

## 1. Strategy objective

Use a top-down process so that:
- Higher Timeframe establishes where price is located and the broad buyer/seller context.
- Intermediate Timeframe checks whether trend supports the intended direction.
- Lower Timeframe refines the execution area and allows entry, stop and target planning.

The framework aims to avoid taking a trade solely because price has reached a large higher-timeframe zone.

## 2. Step-by-step workflow

### Step 1 — Define the trading purpose
Choose the intended trading horizon first. The selected trading purpose determines the Higher Timeframe. Do not change the trading purpose merely to force an entry on a smaller chart.

### Step 2 — Establish HTF location
1. Observe current market price.
2. Mark the nearest valid fresh Demand Zone and nearest valid fresh Supply Zone, if present.
3. Do not create a supply zone simply because price looks expensive or is at an all-time high.
4. Do not force a trade if the relevant zone is absent.
5. Record the HTF zone boundaries, including the distal line.

### Step 3 — Classify the curve
Where both relevant proximal lines are available, use the retracement tool to divide the range into five sections:
- VHOC and HOC: selling-side context.
- EQ: neutral; trend support matters.
- LOC and VLOC: buying-side context.

Do not interpret curve position in isolation. It is a location filter, not an entry trigger.

### Step 4 — Check intermediate trend
Use the designated Trending Timeframe between HTF location and LTF execution.

- Long candidates: prefer Uptrend.
- Short candidates: prefer Downtrend.
- If trend and location disagree, avoid forcing a trade; wait for a better-aligned setup or record it separately for research.
- The lesson's Weekly-location/Daily-trend example illustrates this hierarchy. The mapping should be adapted to the selected trading purpose.

### Step 5 — Refine execution on lower timeframe
1. Inspect the lower timeframe only within the valid HTF location boundary.
2. Identify possible Demand/Supply execution zones.
3. Compare multiple candidate zones.
4. Prefer better-quality execution areas based on the project's validated criteria for closing, base, leg-out, origin and freshness.
5. Do not assume that every HTF location will produce a valid LTF execution.

### Step 6 — Check HTF invalidation
Reject the setup if price has breached the relevant HTF distal boundary and the proposed LTF setup depends on that invalidated location.

### Step 7 — Plan trade parameters
Record entry, stop-loss and target before considering the setup complete. The lesson mentions an initial 2:1 risk-reward assumption, but says detailed target rules will follow. Therefore, use 2:1 only as a provisional backtest parameter, not as a fully established rule.

### Step 8 — Score and compare candidate setups
The speaker says candidate zones will be numbered and rated in the next lesson. Until that scoring method is available and validated, keep a transparent comparison record and do not invent a lesson-specific score.

## 3. Directional decision matrix

| HTF curve context | Intermediate trend | Candidate interpretation |
|---|---|---|
| VHOC / HOC | Downtrend | More aligned short-side context; wait for valid supply execution |
| VHOC / HOC | Uptrend | Conflicting context; do not force a short |
| LOC / VLOC | Uptrend | More aligned long-side context; wait for valid demand execution |
| LOC / VLOC | Downtrend | Conflicting context; VLOC may be researched selectively, but requires stronger evidence |
| EQ | Uptrend | Long candidates may be considered if execution confirms |
| EQ | Downtrend | Short candidates may be considered if execution confirms |
| Any section | Sideways / unclear | Wait or classify as no-trade until a clear setup exists |

This matrix expresses the lesson's general bias only. It does not replace zone-quality, invalidation, execution or risk checks.

## 4. No-trade / rejection conditions

Reject or defer a candidate when:
- No valid relevant Demand/Supply zone exists.
- A trader is trying to short an all-time-high stock only because the price appears high, without a valid supply zone.
- HTF location has been breached beyond its distal boundary.
- LTF execution lies outside the valid HTF location boundary.
- Trend strongly conflicts with the intended direction and no separately validated exception applies.
- Multiple candidate zones exist but the selected one has inadequate execution quality.
- Entry-to-stop distance or planned risk-reward is unsuitable.
- The setup exists only by changing the trading purpose or timeframe after the fact.

## 5. Special cases from the lesson

### All-time-high stocks
If no valid supply zone exists, do not invent one and do not short merely because price has risen substantially. Wait for an identifiable setup.

### Very Low on the Curve during a downtrend
The speaker treats VLOC as a potentially powerful demand-side area but cautions that additional support may matter. Research such trades separately and require explicit evidence; do not make VLOC an unconditional buy rule.

### Lower-timeframe demand breaks higher-timeframe supply
The speaker states that the lower-timeframe demand may become more powerful than the broken higher-timeframe supply, but defers the detailed rule. Keep this as a separate research hypothesis until the subsequent lesson clarifies it and DSE backtesting supports it.

### Multiple execution timeframes
The lesson compares 60, 75, 125 and 240-minute charts and uses 125 minutes in an example. Test which intervals are practical and robust for DSE trading sessions and available historical data. Do not assume the example timeframe is universally optimal.

### Multiple trading purposes
The broad framework is described as applicable to different trading horizons, including intraday, daily, weekly, half-yearly and yearly income trades. Keep each horizon's timeframe mapping explicit. The same stock can produce different setups for different trading purposes; do not mix them in one backtest.

## 6. Suggested backtest record

For every candidate trade, store:

| Category | Record |
|---|---|
| Identity | Share symbol, date, trading purpose |
| Timeframes | HTF, trend timeframe, execution timeframe |
| Location | Demand/Supply zone IDs, freshness, proximal/distal prices |
| Curve | VHOC / HOC / EQ / LOC / VLOC |
| Trend | Direction and trend evidence |
| Alignment | HTF-location and trend alignment |
| Execution | Zone type, base, leg-out, closing, origin, freshness |
| Invalidation | HTF distal breach: Yes/No |
| Trade plan | Entry, stop, target, planned R:R |
| Outcome | Whether triggered, maximum favourable/adverse excursion, exit result |
| Review | Valid setup / rejected / no execution / invalidated; reason |

## 7. Proposed testing sequence

1. Select a limited, predefined DSE stock universe to avoid changing the sample opportunistically.
2. Define each trading purpose and its HTF/intermediate/LTF mapping before testing.
3. Mark historical HTF zones without looking ahead.
4. Classify curve section and trend using information available at that historical date.
5. Search for LTF execution only inside the valid HTF boundary.
6. Record every qualifying and rejected setup, including no-execution cases.
7. Test the provisional 2:1 risk-reward assumption separately from alternative target rules.
8. Compare results by trading purpose, curve section, trend alignment, execution timeframe and zone quality.
9. Include transaction costs, slippage, DSE trading-session constraints and survivorship/look-ahead bias controls.
10. Only promote a rule into the software after out-of-sample validation.

## 8. Strategy principles to preserve

- Do not force a trade or a direction.
- Location is context, not an automatic entry.
- Trend support improves alignment.
- Execution must be refined and must remain within the HTF location boundary.
- Never invent a missing zone.
- A high-looking price is not, by itself, a reason to short.
- Keep the stock universe and trading purpose controlled and explicit.
- Treat deferred concepts and provisional parameters as hypotheses until tested.

**Research status:** Strategy workflow extracted from Episode 7. Detailed scoring, target rules and several advanced exceptions are deferred in the source lesson. This document is not a validated trading system and should not generate automatic orders.
