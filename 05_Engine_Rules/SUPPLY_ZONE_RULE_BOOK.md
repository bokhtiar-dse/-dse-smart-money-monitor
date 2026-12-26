# DSE Smart Money Monitor — Supply Zone Rule Book

**Document ID:** DSE-SMC-SZRB-001  
**Version:** 1.0  
**Status:** EXPERIMENTAL MIRROR RULE SET — approved for engine testing by user instruction on 2026-12-26; not yet promoted to the permanent Applied Rule Book.  
**Purpose:** Define Supply Zone rules by mirroring the user's established Demand Zone rules, cross-checking them against the project's SMC source research, and explicitly isolating unresolved details. This document is intended to let the experimental validation engine test both sides without silently inventing rules.

## 1. Governance and application

1. Demand rules are the primary source for mirrored Supply rules wherever the relationship is genuinely symmetrical.
2. The project source research is used to verify Supply-specific details, especially normal/exceptional marking and Entry/Stop-loss orientation.
3. A direct mirror is tagged **MIRRORED — EXPERIMENTAL**. It may be evaluated by the research engine, but it is not automatically a permanent ACTIVE rule in `APPLIED_RULE_BOOK.md`.
4. A rule that is not a true mirror, lacks a precise operational definition, or conflicts with source material is tagged **REVIEW_REQUIRED** and must not be guessed by the engine.
5. Experimental results must report the rule ID, evidence candles, event/confirmation time, data-quality state, and rule-set version.
6. The engine must not describe a Supply Zone as a Trade Qualified setup unless all applicable qualification rules, including Core 7/7, are fully computable and satisfied.

## 2. Supply Zone formation and identification

### SZ-C01 — Supply Formation Pattern

**Status:** MIRRORED — EXPERIMENTAL  
**Rule:** Recognize the two standard Supply structures:
- **RBD (Rally–Base–Drop):** reversal Supply structure.
- **DBD (Drop–Base–Drop):** continuation Supply structure.

**Demand mirror:** DBR and RBR respectively.  
**Source cross-check:** Episode 4 source inventory E4-SR-22 and E4-SR-23 explicitly identifies RBD as Supply reversal and DBD as Supply continuation.  
**Boundary:** Pattern recognition alone does not confirm zone quality, freshness, or trade eligibility.

### SZ-C02 — Minimum Supply Structure

**Status:** MIRRORED — EXPERIMENTAL  
**Rule:** A candidate Supply Zone must contain at least one Leg-in, one Base, and one Leg-out component. A structure missing any of these components is not confirmed as a standard Supply Zone under this rule.  
**Demand mirror:** DZ-C02.  
**Boundary:** A single or multiple Base Candles may form the Base; candle count alone does not create a numeric quality threshold.

### SZ-C03 — Supply Discovery Direction

**Status:** MIRRORED — EXPERIMENTAL  
**Rule:** From Current Market Price (CMP), search left and upward to locate the potential Supply origin and inspect the relevant bearish Exciting/Explosive movement and its Base structure. This is a discovery workflow only, not independent zone confirmation.  
**Demand mirror:** DZ-C03 searches left and downward for Demand.  
**Source cross-check:** Episode 4 source inventory E4-SR-01 states the Supply discovery direction is left and up.

### SZ-C04 — Standard Supply Zone Boundaries

**Status:** MIRRORED + SOURCE-CHECKED — EXPERIMENTAL  
**Rule:** For a standard Supply Zone formed by one or more Base Candles:
- **Proximal Line (PL):** the lowest relevant Base Candle Body boundary.
- **Distal Line (DL):** the highest relevant Base Candle Wick extreme.

If no visible wick exists at the relevant extreme, use the corresponding Open as the candle's extreme, consistent with the source explanation.

**Demand mirror:** Demand PL is the highest Base Candle Body boundary; Demand DL is the lowest Base Candle Wick/Low.  
**Source cross-check:** Episode 4 source inventory E4-SR-05 explicitly describes Supply PL as the lowest Base body and DL as the highest Base wick.  
**Boundary:** The relevant Base Candle group must first be identified. Do not use the highest Base body for Supply PL or the lowest Base wick for Supply DL.

### SZ-C05 — Exceptional Supply Marking

**Status:** PARTLY MIRRORED — EXPERIMENTAL / PARTLY REVIEW_REQUIRED  
**Rule A — Reversal RBD:** Keep PL unchanged. For exceptional marking, inspect Leg-in, Base, and Leg-out and use the highest relevant Wick among those components as the exceptional DL.  
**Demand mirror:** In DBR, inspect Leg-in/Base/Leg-out and use the lowest relevant Wick for exceptional DL.  
**Source cross-check:** Episode 4 source inventory E4-SR-24 and E4-SR-26 confirms PL remains unchanged and Supply RBD exceptional DL uses the highest relevant wick among Leg-in, Base, and Leg-out.

**Rule B — Continuation DBD:** Exceptional review is restricted to the Leg-out side; the earlier Leg-in move must not automatically be included in the current zone's exceptional boundary.  
**Status of exact candle-selection formula:** REVIEW_REQUIRED. The source inventory supports the Leg-out-side restriction (E4-SR-25), but the exact algorithmic wick selection must be verified against the source examples before it is coded as a deterministic rule.

**Boundary:** Exceptional marking does not automatically mean a stronger zone and must not award a strength bonus solely because the zone is exceptionally marked.

### SZ-C06 — Lower-Timeframe Base Search

**Status:** MIRRORED — EXPERIMENTAL; search depth REVIEW_REQUIRED  
**Rule:** If no Base Candle is identified on the current timeframe, search a lower timeframe for the Base Candle structure.  
**Demand mirror:** DZ-C06.  
**Boundary:** The lowest timeframe and maximum search depth are not defined. If the available genuine timeframe data cannot support the search, return REVIEW_REQUIRED / INSUFFICIENT_DATA. Do not manufacture lower-timeframe candles from Daily data.

### SZ-C07 — Leg-out Price Achievement

**Status:** MIRRORED — EXPERIMENTAL; numeric quality threshold deferred  
**Rule:** Measure Supply Leg-out Price Achievement separately from Exciting/Explosive Candle anatomy:
- Measurement starts after the first bearish Leg-out.
- Measure the maximum downward wick excursion from the Supply Proximal Line before the first Retest.
- Formula: **Supply Price Achievement = Supply PL − lowest Wick Low in the initial departure window**.
- The first Retest ends the initial Price Achievement measurement window.

**Demand mirror:** Demand Price Achievement = highest Wick High after first Leg-out and before first Retest − Demand PL.  
**Boundary:** No fixed percentage, minimum distance, ATR multiple, or Strong/Explosive threshold is set here. The engine must store the raw measured value and may test alternative normalization methods as research outputs, but must not silently select a pass/fail threshold.

### SZ-C08 — Nested and Overlapping Supply Zones

**Status:** MIRRORED — EXPERIMENTAL  
**Rule:** Evaluate nested or overlapping Supply Zones independently. A candle may be the Leg-in of one structure and the Leg-out of another. Do not automatically merge or discard zones solely because they overlap.  
**Demand mirror:** DZ-C08.

### SZ-C09 — Number and Quality of Leg-outs

**Status:** MIRRORED — EXPERIMENTAL  
**Rule:** Record the number and quality of bearish Leg-out candles for each Supply candidate. More than one Leg-out may be relevant to comparative quality, but no new minimum count or numeric threshold is created by this rule.  
**Demand mirror:** DZ-C09.  
**Boundary:** Preserve the existing Strength-score cap and avoid double-counting Gap and Exciting Candle evidence.

### SZ-C10 — Supply Test History

**Status:** MIRRORED — EXPERIMENTAL  
**Rule:** Track Supply test history as Fresh / First Tested / Repeatedly Tested. Mere entry into or presence inside the Supply Zone is not by itself a Completed Test. Apply SZ-FR-001 for the completed-test event.  
**Demand mirror:** DZ-C10.  
**Boundary:** This rule does not define permanent invalidation or complete zone lifecycle.

### SZ-C11 — Supply Authenticity Context

**Status:** MIRRORED — EXPERIMENTAL  
**Rule:** Record the relevant Higher-Timeframe context, Supply origin, reaction source zone/structure, and measured Price Achievement as separate authenticity/context fields.  
**Demand mirror:** DZ-C11.  
**Boundary:** No formula, weighting, or pass/fail threshold is created. These fields must not be double-counted as extra Technical Points.

## 3. Supply Freshness

### SZ-FR-001 — Supply Zone Completed Test Definition

**Status:** MIRRORED — EXPERIMENTAL  
**Rule:** After the first bearish Leg-out, when price touches the Supply Proximal Line and subsequently exits downward from the zone, count one Completed Test. Merely entering or remaining inside the Supply Zone is not a Completed Test.

**Demand source rule:** FR-DZ-001 — after first bullish Leg-out, price touches Demand PL and exits upward.  
**Boundary:** This is the Supply-side mirror for test-event identification. It does not independently define invalidation, permanent reuse eligibility, or any new Freshness score. Existing Freshness scoring architecture remains unchanged and must be validated for Supply before production use.

## 4. Shared candle and strength rules

The following existing rules are shared across Demand and Supply; do not create duplicate Supply-only scoring rules:
- Base Candle anatomy and classification rules BC-C01, BC-C05, BC-C08–BC-C17, subject to their existing measurement limitations.
- Exciting Candle classification EC-C01: absolute Open–Close body greater than 50% of total High–Low range; Supply Leg-out direction must be bearish.
- Candle Close confirmation: an unfinished candle cannot be treated as finally confirmed.
- Strength architecture and cap: apply the existing approved EC-C12 / Core-score framework without double-counting the same Gap and candle evidence.
- Core qualification: TQ-CORE-001 remains exactly 7/7 (Freshness 3/3, Strength 2/2, Time at Base 2/2); optional points cannot compensate for a Core shortfall.

**Important:** Any Supply-specific gap eligibility, exact Strength calculation, or Time-at-Base operational threshold that is not computable from the current approved rules must return REVIEW_REQUIRED.

## 5. Entry and Stop-loss mirror for experimental testing

### SZ-ENT-001 — Supply Set & Forget Entry / Stop-loss

**Status:** MIRRORED — EXPERIMENTAL; tick-size implementation requires validation  
**Rule:** Apply the existing Entry Type 1 Set & Forget method in the Supply direction:
- Supply Entry is below the Supply Proximal/base boundary.
- Supply Stop-loss is above the Supply Distal/base extreme.
- Under the user's selected one-tick buffer interpretation, the candidate formula is: Entry = lowest relevant Base Candle Low − 1 DSE Tick; Stop-loss = highest relevant Base Candle Wick High + 1 DSE Tick.

**Demand mirror:** Demand Entry = highest relevant Base Candle High + 1 DSE Tick; Stop-loss = lowest relevant Base Candle Wick Low − 1 DSE Tick.  
**Boundary:** Verify the exact DSE tick-size table by price band before calculating the buffer. If the applicable tick size cannot be established, return REVIEW_REQUIRED. Do not substitute a guessed fixed paisa amount. Do not treat an experimental entry/SL calculation as a live order instruction.

## 6. Explicit unresolved items

The engine must not silently resolve these items:
1. DBD exceptional-marking exact wick-selection formula — REVIEW_REQUIRED.
2. Lowest timeframe / maximum lower-timeframe Base search depth — REVIEW_REQUIRED.
3. Numeric Price Achievement threshold for Strong/Explosive Supply — deliberately deferred to DSE experiments.
4. Supply Freshness scoring edge cases and its interaction with the existing Core 7/7 gate — validation required; no score change is authorized here.
5. Supply invalidation / lifecycle / permanent zone-ending rule — REVIEW_REQUIRED.
6. Time-at-Base 2/2 operational definition — unresolved for both Demand and Supply.
7. Gap + Base / invisible Leg-out Supply eligibility and no-double-counting conditions — REVIEW_REQUIRED where not deterministically established.
8. DSE tick-size table and effective-date handling for the one-tick Entry/SL buffer — verify before use.
9. Any timeframe-specific Supply quality threshold — REVIEW_REQUIRED unless explicitly specified in an approved rule.

## 7. Engine implementation contract

For each Supply candidate, record at minimum:
- Symbol, timeframe, rule-set version, zone ID.
- Formation type (RBD / DBD).
- Leg-in, Base, and Leg-out candle indices and timestamps.
- Base Candle group and normal PL/DL.
- Exceptional-marking candidate and whether its formula is confirmed.
- Leg-out candle anatomy and close-confirmation state.
- Raw Price Achievement value and measurement window.
- First Retest timestamp and Completed Test event, if any.
- Freshness evidence and score computability.
- Data-quality warnings and missing-candle audit state.
- Per-rule status: PASS / FAIL / REVIEW_REQUIRED / INSUFFICIENT_DATA.
- Entry/SL calculation only when tick size and all required boundaries are verified.

No look-ahead: record the actual confirmation timestamp for any event that requires later candles. Do not backdate a confirmed signal to the originating candle. Do not synthesize missing candles, silently repair invalid OHLCV, or infer resting institutional orders from OHLCV alone.

## 8. Source and consistency references

- Existing Applied Rule Book v5.3: Demand Zone rules DZ-C01–DZ-C11, FR-DZ-001, shared Base Candle, Exciting Candle, Strength, Core score, MTA, and Entry rules.
- Episode 4 source inventory in `RESEARCH_QUESTIONS_AND_FINDINGS.md`:
  - E4-SR-01: Demand/Supply discovery direction.
  - E4-SR-05: explicit standard Supply PL/DL marking.
  - E4-SR-22 and E4-SR-23: RBD / DBD classification.
  - E4-SR-24: PL unchanged under exceptional marking.
  - E4-SR-25: continuation exceptional review limited to Leg-out side.
  - E4-SR-26: reversal Supply exceptional DL uses highest relevant Wick across Leg-in/Base/Leg-out.
  - E4-SR-14 and E4-SR-15: Supply Entry below PL and Stop-loss above DL with room.
- Standard SMC concepts are contextual cross-checks, not a licence to invent thresholds or override the project's explicit Supply marking source. An opposite-coloured candle alone is not automatically an Order Block or Supply Zone.

## 9. Change history

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-26 | Created an experimental Supply mirror rule set from the user's Demand rules and existing SMC source research, with unresolved items explicitly gated. |
