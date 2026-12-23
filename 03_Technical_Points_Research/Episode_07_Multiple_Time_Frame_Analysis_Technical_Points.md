# Episode 07 — Multiple Time Frame Analysis
## Technical Points Research

**Source:** Episode 7 Hindi raw transcript (52 pages)  
**Derived from:** `02_Bangla_Translations/Episode_07_Bangla_Translation.md`  
**Purpose:** Extract technical concepts and candidate rules for later validation in the DSE Smart Money Monitor. This is a research note, not yet a validated automated rulebook.

---

## 1. Core multi-timeframe framework

The analysis separates three roles:

1. **Higher Timeframe (HTF) — Location / Curve:** establishes the broad buyer-versus-seller context and the market's position within the relevant curve.
2. **Intermediate Timeframe — Trend:** checks whether the prevailing trend supports the intended trade direction.
3. **Lower Timeframe (LTF) — Execution:** refines the area and identifies a practical entry, stop-loss and target.

The selected HTF is determined by the trading purpose. The timeframes should descend in order from location to trend to execution.

## 2. Location marking

- Start from the current market price.
- Mark the nearest fresh Demand Zone and nearest fresh Supply Zone around current price, where such zones actually exist.
- Do not invent a Supply Zone when price is at an all-time high and no valid supply is visible. Likewise, do not fabricate a Demand Zone.
- Location marking is intended to establish broad directional context, not to finalize an entry.
- Normal Demand/Supply zones can be considered for location. At this stage, the speaker does not require especially strong closing, a particular number of base candles, or an exceptionally strong/multiple-leg-out candle.
- Exceptional marking criteria remain applicable to both location and curve marking.

## 3. Curve construction and five sections

Connect the Demand Proximal Line and Supply Proximal Line with a retracement tool, then divide the range into three equal parts. The middle is Equilibrium. The complete five-part classification is:

- Very High on the Curve (VHOC): uppermost supply-side section.
- High on the Curve (HOC): above Equilibrium.
- Equilibrium (EQ): middle section.
- Low on the Curve (LOC): below Equilibrium.
- Very Low on the Curve (VLOC): lowest demand-side section.

General directional context described by the speaker:
- HOC/VHOC: focus mainly on selling opportunities.
- LOC/VLOC: focus mainly on buying opportunities.
- At Equilibrium, trend becomes particularly important.

The transcript also emphasizes considering trend even when price is in a curve section that appears directionally favourable.

## 4. Trend timeframe

- For a Weekly Income Trade example, Daily is used as the intermediate/trending timeframe.
- Weekly trend is considered more stable than Daily trend, while Monthly confirmation may arrive too late for some opportunities.
- The speaker's framework therefore uses an intermediate timeframe between location and execution to balance stability and responsiveness.
- Trend support and HTF location support together improve the quality of a setup.
- For a short trade, a Downtrend is preferred; for a long trade, an Uptrend is preferred.

## 5. Execution refinement and timeframe selection

- Move to a lower timeframe only after understanding HTF location and intermediate trend.
- Example: a 125-minute chart is used to inspect execution after Weekly location and Daily trend.
- Several possible execution zones may be marked; compare them rather than automatically taking the first.
- A Drop-Base-Rally example is identified as a possible demand-side execution.
- Execution analysis is stricter than location analysis: closing quality, base structure, leg-out strength, origin and other quality factors matter when deciding whether a zone is tradable.
- A weak or poor-quality zone may be excluded even if price has reacted to it.
- The transcript mentions 60-, 75-, 125- and 240-minute execution choices in examples; it does not establish a universal best timeframe for every DSE share.

## 6. Higher-timeframe invalidation boundary

A critical boundary rule is stated:

- Lower-timeframe execution must remain within the valid boundary of the HTF location zone.
- For a demand-side HTF location, do not rely on an LTF execution that lies below the HTF Demand Distal Line.
- If price breaches the HTF location's distal boundary, the HTF zone has been breached; the speaker says not to take the lower-timeframe trade on the basis of that invalidated location.

This should be represented as a hard context/invalidation check in future rule design, subject to precise zone-boundary definitions and backtesting.

## 7. Location is not execution

A location zone does not guarantee that an executable setup will appear. The purpose of LTF analysis is to refine the larger HTF area into a smaller pending-order/origin area, potentially reducing entry-to-stop distance and improving the planned risk-reward.

The transcript explicitly leaves the question “Does every location produce execution?” for the next lesson. Therefore, the answer must remain **not guaranteed**.

## 8. Additional concepts and cautions

- A Lower Timeframe Demand Zone breaking a Higher Timeframe Supply Zone is said by the speaker to make that LTF demand more powerful than the broken HTF supply. The transcript defers the detailed rule; treat this as an unvalidated concept.
- Very Low on the Curve is described as a potentially powerful buying area. The speaker nevertheless discusses additional support and trend context; do not interpret VLOC as an unconditional buy signal.
- In a Downtrend, the speaker advises avoiding ordinary LOC setups and focusing more selectively on a good VLOC setup. This is a teaching guideline requiring testing, not an absolute market law.
- Higher-timeframe permanent markings, including retracement levels, remain visible when switching to lower timeframes.
- A stock universe should be limited to a manageable watch universe chosen by the user (examples given: 10–20 stocks, Nifty 50 or a selected list). The rationale is to improve familiarity with price action, not to prove that fewer stocks always outperform.
- The speaker says 125 minutes is a preferred execution timeframe in the example, but the exact rationale is deferred. Do not hard-code it as the only valid DSE execution timeframe.
- Current episode mentions a 2:1 initial risk-reward assumption; detailed target rules are deferred.
- The episode's Q&A says the same broad framework can be applied to indices and other asset classes. For this project, any DSE-specific adaptation must be independently validated.

## 9. Candidate technical data fields for the DSE engine

Potential fields to store for each candidate setup:

| Field | Meaning |
|---|---|
| trading_purpose | Intended holding/trading horizon |
| location_timeframe | HTF used for location |
| trend_timeframe | Intermediate timeframe used for trend |
| execution_timeframe | LTF used for entry refinement |
| current_price | Price used for nearest-zone selection |
| nearest_fresh_demand | Identified demand zone, if present |
| nearest_fresh_supply | Identified supply zone, if present |
| curve_section | VHOC / HOC / EQ / LOC / VLOC |
| trend_direction | Up / Down / Sideways / Unknown |
| location_support | Whether HTF context supports direction |
| trend_support | Whether intermediate trend supports direction |
| execution_zone_id | Selected LTF zone |
| execution_quality | Quality assessment of closing/base/leg-out/origin |
| htf_distal_breached | Whether HTF invalidation boundary was breached |
| planned_entry | Proposed entry |
| planned_stop | Proposed stop-loss |
| planned_target | Proposed target |
| planned_rr | Planned risk-reward ratio |
| setup_status | Candidate / Rejected / Waiting / Invalidated |

## 10. Items requiring validation before automation

1. Exact definition and detection of fresh Demand/Supply.
2. Exact method for choosing nearest zones when multiple zones overlap or are equidistant.
3. Exact calculation of the five curve sections and treatment when one side's zone does not exist.
4. Exact trend definition and timeframe mapping for each trading purpose.
5. Exact quality thresholds for execution zones, including closing, base candles, leg-out and origin.
6. Whether 125 minutes is useful for DSE data and how non-standard intervals should be constructed.
7. Exact invalidation logic around HTF distal-line breach, including candle-close versus intrabar breach.
8. Whether VLOC countertrend trades should require additional market/sector confirmation.
9. The deferred rule for LTF demand breaking HTF supply.
10. The 2:1 initial risk-reward assumption and actual target selection rules.

**Research status:** Extracted from Episode 7; not yet validated by DSE backtesting. Do not treat candidate concepts as live trading signals.
