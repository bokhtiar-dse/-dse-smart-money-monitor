# DSE Smart Money Monitor — Project Continuity Ledger

**Document ID:** DSE-SMC-PCL-001  
**Purpose:** Preserve the exact active task, stopping point, pending decision, and next action across ChatGPT conversations.  
**Project phase:** Primary Rule Discovery & Approval — no application coding authorized.

## 1. Mandatory Continuity Protocol

At the start of every new or resumed conversation, consult this ledger and the latest relevant Rule Book progress notes before asking the user to restate context.

1. Resume the Active Task below first. Do not jump to another Rule Group merely because it is also pending.
2. Process the user's latest answer against the active task before asking anything new.
3. Ask one question at a time. Use multi-select checkboxes where options are appropriate and provide a separate comment field.
4. Distinguish Source Teaching, Source-based Interpretation, Draft/Proposal, Approved Rule, and Rejected/Deferred Rule.
5. A selection or “keep” is not final approval. Present a complete Proposed Rule and obtain explicit approval before marking it Approved.
6. Do not silently discard unselected proposals; record rejected/deferred items with reason and status.
7. If a genuine dependency requires changing task, explain the dependency and ask the user before switching.
8. When the active task changes or a decision is received, update this ledger and the relevant Rule Book progress section. For GitHub edits, fetch the latest file and SHA first; after writing, fetch again to verify.
9. Never begin, modify, or write application code until all Rule Books are complete and reviewed, all required rules are explicitly approved, the consistency audit and Engine Blueprint are reviewed/approved, and the user explicitly authorizes Coding Phase.

## 2. Active Task — Exciting Candle Definition

**Status:** IN PROGRESS — source review / criteria clarification.  
**Current subtask:** EC-06 — Leg-out Strength.  
**Do not switch to Freshness or another Rule Group until the Exciting Candle Definition task is completed or the user explicitly redirects.

### 2.1 Completed user inputs (not final rule approvals)

| Criterion | User's selection / instruction | Status |
|---|---|---|
| EC-01 Body Ratio | Selected A: Body must be greater than 50% of total High-Low Range to qualify as an Exciting Candle. If not, it is not Exciting Candle. Exception/comment: if a nearby candle's total High-Low range is equal or approximately equal to adjacent Base Candle(s), classify it as Base Candle. | Discussion; not approved |
| EC-02 Wick | Selected A: no separate specific wick-size limit. | Discussion; not approved |
| EC-03 Leg-in / Leg-out | Selected A: both Leg-in and Leg-out must be Exciting Candles. Entry is based on Leg-out; defer Entry treatment to Entry Type Rule. | Discussion; not approved |
| EC-04 Demand Leg-out colour | Selected A: Green mandatory. | Discussion; not approved |
| EC-05 Supply Leg-out colour | Selected A: Red mandatory. | Discussion; not approved |
| EC-06 Leg-out Strength | User instructed: derive criteria, measurement and formula from source documents. The user's earlier “B” was a comment/instruction, not selection of option B. User explicitly corrected this misunderstanding. | Source research completed; user decision pending |

### 2.2 EC-06 source findings already reviewed

Primary transcript evidence:
- Episode 3, 19:27–20:09: more explosive Leg-out is associated with a better/stronger zone; an example uses Body >50% of candle range for an Exciting Candle.
- Episode 3, 45:13–45:55: teaching/example says Leg-out should be greater than Leg-in, but no measurement formula is specified.
- Episode 3, 2:08:06–2:08:43: a small-looking Leg-out may technically be exciting yet produce a poor zone / fail to achieve a meaningful large move.
- Episode 3, 1:54:27–1:55:07: Body >50% is not a blind universal classification test; context may still make a candle a Base Candle.
- Episode 6, 50:42–51:22: Leg-out should expand beyond the Base to create a meaningful rally; merely recovering a gap without meaningful expansion is insufficient.
- Episode 6, 26:07–26:47: significant Gap + Base may be interpreted as an invisible Leg-out / Exciting Candle in a conditional setup; detailed closing/colour conditions were deferred by the instructor.

Source-derived conclusions:
1. More explosive Leg-out = potentially better/stronger Zone.
2. Leg-out greater than Leg-in is mentioned in an example/teaching, but the comparison metric is undefined.
3. A small Leg-out may be an Exciting Candle yet the resulting Zone may be Poor.
4. Meaningful expansion beyond Base matters; mere gap recovery is not necessarily meaningful.
5. No exact Leg-out Strength percentage, ratio, ATR formula, or numerical threshold has been verified in the primary transcripts. Do not invent one.

Source citations / retrieval references from the current research session: Episode 3 refs turn5file1, turn5file7, turn3file0, turn2file9; Episode 6 refs turn2file5, turn2file0. If references are unavailable in a future session, re-open the Library transcripts rather than assuming unseen text.

### 2.3 Exact next action

Continue EC-06. Present the source teaching separately from interpretation, then ask the user one multi-select question about how to operationalize Leg-out Strength without inventing a metric. Possible concepts to clarify include:
- whether “more explosive = stronger Zone” is a qualitative strength assessment;
- whether “Leg-out greater than Leg-in” should be retained as a separate comparative condition despite the missing measurement method;
- whether meaningful expansion beyond Base should be considered;
- whether numerical measurement should be deferred until a verifiable source formula is found.

Do not treat any of these as selected until the user submits a response. Do not move to EC-07 until EC-06 is resolved sufficiently for a complete proposed rule or the user explicitly defers it.

## 3. Parked Tasks — Do Not Interrupt Active Task

### 3.1 FR-DZ-002 — Fresh Demand Zone Entry

**Status:** PARKED — user responded, but the answer has not yet been fully processed into a final proposal.  
**User's latest selection:** A, C, D.  
**Comment:** No comment.

The options previously shown were:
- A: Fresh Zone mandatory; Tested Zone never qualifies for Trade Qualification; separate Tested rule only for research.
- C: separate Entry Rules for Fresh and Tested Zones.
- D: separate conditions for Location Timeframe and Execution Timeframe.

These selections contain a possible scope tension: A says Tested Zones never qualify, while C asks for separate Fresh and Tested Entry Rules. This ambiguity must be resolved after Exciting Candle work is complete, not by interrupting the active task. Do not assume that C overrides A or vice versa.

### 3.2 Base Candle Definition

**Status:** Discovery notes recorded in Applied Rule Book Version 2.3; no Base Candle criteria are finally approved.

User's recorded positions:
- Keep single-candle Base and multiple-candle Base group possibilities.
- Multiple Base Candles should be treated as a group.
- Candle colour does not matter for Base Candle.
- Keep small Body, comparatively large Wick, High-Low Range limit, and joint small-Body/large-Wick review as draft criteria; source verification and thresholds remain unresolved.
- Body-to-Wick and Wick-to-Wick zone marking both need source verification.
- Keep the gap + Base special case for review.
- One or multiple Leg-ins may be present.
- If Base is not visible, review lower timeframe and Episode 5's alternative zone-marking method; do not invent a missing Base Candle.
- Adjacent candle size clarification: compare Total Candle Range (High-Low) with the Base Candle group; if equal/approximately equal, user proposes classifying it as Base. This remains a draft criterion.
- Compare Base Candle characteristics against Exciting Candle after the latter's definition is completed.

### 3.3 Other parked work
- Freshness / Demand Zone Lifecycle / Supply Zone reverse rule and all OR-DZ research proposals remain in their documented states.
- No change to FR-DZ-001 without explicit user approval.
- No Fundamental Analysis, Holdings, Portfolio, or Watchlist modules unless user changes scope.

## 4. Approved Rule Reminder

- FR-DZ-001 — Demand Zone Completed Test Definition is approved (2026-12-24): after the First Leg-out, if price touches the Proximal Line and exits the Demand Zone upward, count one Completed Test; entry into and remaining inside the Zone alone is not a Completed Test.
- This approval is specifically for Demand Zone; it does not automatically approve the reverse Supply rule.

## 5. Update Log

| Date | Update |
|---|---|
| 2026-12-24 | Initial continuity ledger created after user identified repeated loss of task continuity between chats. Active task set to Exciting Candle Definition / EC-06. FR-DZ-002 selections A, C, D recorded as parked. |
