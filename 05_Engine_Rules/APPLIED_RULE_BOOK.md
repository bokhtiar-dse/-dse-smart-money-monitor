# DSE Smart Money Monitor — Applied Rule Book

**Document ID:** DSE-SMC-ARB-001  
**Version:** 2.6  
**Status:** ACTIVE REGISTER — one explicitly approved Freshness rule; remaining rules under discovery  
**Purpose:** এখানে কেবল ব্যবহারকারীর স্পষ্ট অনুমোদন পাওয়া এবং বর্তমানে কার্যকর নিয়ম রাখা হবে।

> **নতুন Rule Governance:** প্রতিটি Rule নিয়ে আলোচনা হবে একবারে একটি করে প্রশ্নের মাধ্যমে। প্রস্তাব, ব্যাখ্যা ও সম্ভাব্য প্রভাব দেখানোর পর ব্যবহারকারীর স্পষ্ট অনুমতি নিতে হবে। অনুমতি না পাওয়া পর্যন্ত কোনো Rule এখানে যোগ করা যাবে না। পুরোনো Applied Rule/Entry এই সংস্করণে বহাল নেই।

---

## 1. Rule Status ও ব্যবহারের নিয়ম

| Status | অর্থ |
|---|---|
| ACTIVE | ব্যবহারকারীর স্পষ্ট অনুমোদিত এবং বর্তমানে প্রযোজ্য |
| AMENDED | অনুমোদনের মাধ্যমে সংশোধিত |
| SUSPENDED | সাময়িকভাবে প্রয়োগ বন্ধ |
| RETIRED | অনুমোদনের মাধ্যমে প্রয়োগ থেকে অবসরপ্রাপ্ত |

- প্রতিটি Rule-এর unique Rule ID থাকবে।
- প্রতিটি Rule-এ exact wording, scope, rationale/source, impact, approval date এবং effective version থাকবে।
- Draft/Pending প্রস্তাব Applied Rule নয়।
- ব্যবহারকারীর স্পষ্ট অনুমতি ছাড়া কোনো Rule যোগ, পরিবর্তন বা ACTIVE করা যাবে না।
- Rule ID পুনরায় ব্যবহার করা যাবে না।


## 2. Temporary Working Notes — Pending Final Review (NOT ACTIVE)

> **উদ্দেশ্য:** Rule Discovery চলাকালে গুরুত্বপূর্ণ সিদ্ধান্ত/Guidance সংরক্ষণ করা, যাতে পরবর্তী আলোচনায় ভুলে না যাই। এই অংশের কোনো বিষয় এখনো Final/Active Engine Rule নয়। সবগুলো একসঙ্গে পুনরায় যাচাই করে ব্যবহারকারীর চূড়ান্ত অনুমোদন নিতে হবে। এই অংশকে Applied Rule Register-এর ACTIVE Rule হিসেবে গণ্য করা যাবে না।

### TN-001 — Technical Points: Core 7/7 + Optional 6

- প্রস্তাবিত কাঠামো: সর্বোচ্চ Technical Points = 13।
- Core Score = 7/7; Trade নেওয়ার বাধ্যতামূলক ন্যূনতম শর্ত হিসেবে ব্যবহারকারীর নির্দেশ।
- Optional Score = অতিরিক্ত সর্বোচ্চ 6 পয়েন্ট; Core 7/7 পূরণ হওয়ার পর অতিরিক্ত মান যাচাইয়ে যোগ হবে।
- Optional পয়েন্টগুলো নির্দিষ্ট Indicator/Technical Condition-এর সঙ্গে যুক্ত থাকবে (যেমন EMA 20, RSI, MLTFA, Sector Support, Origin, Trend ইত্যাদি); চূড়ান্ত তালিকা ও বণ্টন পরে যাচাই হবে।
- Technical Points-এর 13-point কাঠামো এবং Core 7-point Trade Score-এর সম্পর্ক/গণনা চূড়ান্তভাবে পুনরায় যাচাই করতে হবে।

### TN-002 — Core 7-point Score Components

Episode 8-এর Source Score Structure অনুযায়ী অস্থায়ী কাঠামো:
- Freshness: 0–3
- Strength: 0–2
- Time at Base: 0–2
- Total Core Score: 7

Time at Base অক্ষুণ্ণ থাকবে। Episode 8-এর মূল scoring thresholds-ও final review-তে পুনরায় মিলিয়ে নিতে হবে।

### TN-003 — Gap Theory within Core Strength

Episode 6-এর Gap Theory থেকে সংরক্ষিত Source Guidance:
- Significant Gap + Base Candle = Invisible Exciting Candle / Invisible Leg-out Candle হিসেবে বিবেচিত হতে পারে।
- Demand-এর ক্ষেত্রে Gap Up এবং Supply-এর ক্ষেত্রে বিপরীত Gap Down arrangement প্রযোজ্য।
- Gap-এর পরবর্তী price action, candle closing এবং movement যাচাই ছাড়া zone reliability নিশ্চিত ধরা যাবে না।
- Gap-এর পরে তৈরি Base Candle-কে Leg-out হিসেবে গণ্য করার বিষয়টি Core Strength (0–2)-এর scoring-এ প্রয়োগের প্রস্তাব; আলাদা Optional Point নয়।
- Episode 8-এর Strength Score-এর সঙ্গে Gap Theory কীভাবে নির্দিষ্টভাবে মিলবে, তা final review ও backtest-এ যাচাই করতে হবে।

**Temporary status:** DISCOVERY NOTE — NOT APPROVED AS ACTIVE RULE. No automatic trading/Engine enforcement until final review and explicit approval.

## 2.4 Discussion / Progress Update — Technical Points (NOT ACTIVE)

> এই অংশটি চলমান Rule Discovery আলোচনা ও অগ্রগতি ধরে রাখার জন্য। এটি কোনো Approved/Active Rule নয়। Rule চূড়ান্ত ও ব্যবহারকারীর স্পষ্ট অনুমোদন পেলে সংশ্লিষ্ট Discussion Note সরিয়ে/সংক্ষিপ্ত করে Final Rule রাখা হবে; সিদ্ধান্তের প্রয়োজনীয় ইতিহাস Change History-তে থাকবে।

### Current Roadmap — Technical Points Only

1. Core Score 7/7: Freshness (0–3), Strength (0–2), Time at Base (0–2)।
2. Strength-এর মধ্যে Gap Theory প্রয়োগ।
3. Core 7/7 বাধ্যতামূলক Trade Qualification Gate।
4. Optional 6 Points-এর নির্দিষ্ট Parameter ও Scoring নির্ধারণ।
5. Core ও Optional-এর Double Counting / Conflict যাচাই।
6. Tested Zone-এর Optional / Conditional Rules Source অনুযায়ী আলাদা রাখা।
7. DSE Data দিয়ে Backtesting ও Validation।
8. সব Rule-এর Final Approval নেওয়া।
9. এরপর Rule Book-এর Final Rule Register সম্পন্ন করা।

### Freshness Rule Decision — Demand Zone Completed Test

**Status:** PRIMARY RULE APPROVED BY USER — 2026-12-24.

**Approved Rule — FR-DZ-001: Demand Zone Completed Test Definition**

1. Demand Zone-এর First Leg-out-এর পর Price Proximal Line স্পর্শ করে Zone থেকে উপরে বের হলে সেটিকে একটি Completed Test হিসেবে গণ্য করতে হবে।
2. Price শুধু Zone-এর ভেতরে প্রবেশ করে অবস্থান করলে সেটিকে Completed Test গণ্য করা যাবে না।
3. Episode 3 ও Episode 4-এর Source Context অনুযায়ী Proximal Line হলো Freshness যাচাইয়ের Reference; First Leg-out-এর পরবর্তী Price Action পর্যবেক্ষণ করতে হবে।
4. Completed Test-এর পর একই Zone পুনরায় Trade করার অনুমতি এই Primary Rule দেয় না; Episode 3-এর one-time-use guidance আলাদা করে lifecycle/eligibility rule-এ যাচাই হবে।

**Source evidence reviewed:**
- Episode 3: `Hindi Demand & Supply in the Stock Market _ Demand & Supply Zone Marking _ Trading in the Zone _ Episode_3.docx`
  - 53:30–54:52: First Leg-out-এর পরে Price Proximal Line touch করে Demand Zone থেকে উপরে চলে গেলে zone Played Out / Tested; pending orders picked up।
  - 54:10–56:56 এবং 56:56–57:36: Zone-এর ভেতরে প্রবেশ করে অবস্থান করলে Tested নয়; touch-এর পর Zone থেকে বের হলে Tested।
  - 1:21:49–1:24:34: Supply Zone-এ বিপরীতমুখী logic; First Leg-out reference, পরবর্তী candle/Second Leg-out-এর touch-and-exit-ও Tested হতে পারে।
  - 1:42:10–1:42:51: First Leg-out-এর পর পরবর্তী Base বা Second Leg-out candle Proximal Line touch করে Price উপরে গেলে Demand Zone Tested।
  - 2:12:57–2:15:00: Pending orders অবশিষ্ট থাকলেও Tested Zone পুনরায় ব্যবহার না করার বক্তব্য; lightly-tested/pending-zone ভবিষ্যৎ বিবেচনার উল্লেখ, তবে বর্তমান নিয়মে তা বাদ রাখতে বলা হয়েছে।
- Episode 4: `Hindi Best way to mark Entry, Stoploss and Target _ Trading in the Zone _ Episode_ 4.docx`
  - 12:01–12:41; 18:16–18:57; 28:13–28:55: Proximal Line touch না হওয়া পর্যন্ত Fresh; touch-and-exit হলে Tested।
  - 2:00:30–2:03:13; 2:05:50–2:06:31: Zone-এ প্রবেশ বা Proximal Line touch করে Zone-এর ভেতরে থাকা মাত্র Tested নয়; Zone থেকে বের হওয়া গুরুত্বপূর্ণ।
  - 2:16:04–2:16:46: Entry/price movement-এর পর zone পুনরায় consider না করার এবং stop-loss hit হলে invalid হওয়ার প্রসঙ্গ।

### Optional / Conditional Research — Lightly Tested Pending Zone

**Status:** RECORDED FOR FUTURE REVIEW — NOT ACTIVE; NOT PART OF PRIMARY FRESHNESS RULE.

- Episode 3 (2:12:57–2:15:00) এ Instructor ভবিষ্যতে Lightly Tested / Pending Zone বিবেচনার সম্ভাবনার কথা উল্লেখ করেছেন, যদিও বর্তমান আলোচনায় সেটি ignore করতে বলেছেন।
- User নির্দেশ দিয়েছেন বিষয়টি Rule Discovery-তে বিবেচনার জন্য সংরক্ষণ করতে।
- “Lightly Tested” ও “Pending Zone”-এর নির্দিষ্ট operational definition, কতবার/কতটুকু touch হলে lightly tested হবে, কোন evidence-এ pending status বজায় থাকবে, এবং Trade Eligibility-তে এর প্রভাব এখনো নির্ধারিত নয়।
- তাই এটি Primary Freshness Score বা Core 7/7 Gate পরিবর্তন করবে না এবং কোনো Engine-এ প্রয়োগ হবে না।
- পরবর্তী সময়ে আলাদা source review, precise definition, scoring/eligibility impact, DSE backtesting এবং user's explicit approval প্রয়োজন।

### Research Update — Lightly Tested / Partially Tested Zone (NOT ACTIVE)

**Research status:** Multi-document source review completed for the available Trading in the Zone raw transcript set. This section records source teachings and unresolved interpretation only; it does not amend FR-DZ-001 or activate a Lightly Tested exception.

**Direct source findings:**

- **Episode 3 — 2:12:57–2:15:00:** Instructor says a Lightly Tested / Pending Zone might be considered in future, but explicitly says to ignore that possibility for the current method and identify only Fresh Zones. The same passage rejects reusing a Tested Zone merely because some Pending Orders may remain.
- **Episode 7 — 58:09–58:50:** A Location Timeframe zone may be considered even if slightly tested, with “up to 25% tested” mentioned. The Instructor contrasts this with the Execution Timeframe, where the best-quality zone is required and even a little testing is not acceptable.
- **Episode 7 — 1:10:37–1:12:01:** A zone that appears slightly tested because of how its proximal boundary is marked may still be acceptable as a Location zone; the Instructor reiterates the “up to 25%” allowance for Location, not Execution.
- **Episode 8 — 1:17:01–1:17:42:** In the example, the Location is treated as tested on a second use; approximately 25% Location testing may still be considered if the Execution setup is very powerful and has good closing. This is a conditional Location + strong Execution context, not a general permission to reuse every Tested Execution Zone.
- **Episode 5 — 19:23–20:47:** If a Wick-to-Wick zone was selected and an entry was taken and the zone played out, the instructor says to treat it as Tested and not automatically take the same zone again as Body-to-Wick. He acknowledges the Body-to-Wick version may still work in roughly 50–60% of cases, but says not to trade those possibilities as the default approach. Zone marking choice (Wick-to-Wick vs Body-to-Wick) therefore matters to the reuse question.
- **Episode 10 — 28:24–31:50:** After the stop-loss is hit and the relevant Pending Orders are exhausted, the instructor treats the remaining trade probability as roughly 50/50 and advises against staying in/recycling that trade instead of moving to a new setup.
- **Episode 11 — 1:45:26–1:46:07:** A Tested Demand Zone may still have some untested area / Pending Orders near the top, which can temporarily slow price or create consolidation; however, price may ultimately break through. Remaining orders do not by themselves prove the zone is safely reusable.
- **Episode 13 — 24:56–25:38:** The reaction depends on the relative strength of existing Pending Orders / new buyers versus opposing sellers; limited pending orders can be overwhelmed. This supports treating remaining orders as uncertain, not as a measurable Lightly Tested status.
- **Episode 16 — 1:32:45–1:33:26:** Even when a zone is generally Tested, a small amount of area near the Distal side may remain and briefly hold price. This is a residual-area observation, not a quantified rule for Lightly Tested.
- **Episode 19 — 1:45:45–1:47:09:** Repeated tests pick up Pending Orders and weaken Demand/Supply zones, opposite to conventional Support/Resistance assumptions. This supports the general depletion principle, not a specific 25% exception.
- **Episode 15 — 15:18–15:58:** Repeatedly Tested Supply Zones may eventually be breached when broader Demand is repeatedly respected; this is broader multi-zone context, not a Lightly Tested definition.

**Important distinction for future rule drafting:**
1. **Location Timeframe:** source-backed conditional allowance up to approximately 25% testing, subject to contextual review.
2. **Execution Timeframe:** source says the Execution Zone should be Fresh / not Tested and high quality; the Location allowance must not be copied to Execution automatically.
3. **Previously executed Wick-to-Wick zone:** do not automatically re-enter the same zone later as Body-to-Wick; Episode 5 warns against treating the remaining probability as a routine second chance.
4. **Residual Pending Orders / Distal-side untested area:** possible price reaction does not by itself establish a reusable Pending Zone.
5. **Episode 3 future Lightly Tested Pending Zone idea:** remains separate research, not a currently approved exception.

**Unresolved source-definition gaps (must not be guessed):**
- The transcript does not clearly define how to calculate the 25% (zone-height penetration from Proximal toward Distal, candle body vs wick, close vs intrabar touch, or another method).
- It does not provide a formal numeric definition of “slightly/lightly tested” beyond the approximate 25% Location example.
- It does not specify how much Pending Order must remain or how to measure remaining orders from OHLCV.
- It does not state that a lightly tested Execution Zone can be traded.
- It does not override Episode 8 Freshness scoring (Fresh 3 / Tested once 1.5 / Tested 2+ 0) or the user's mandatory Core 7/7 gate.

**Current handling:** Research only — NOT ACTIVE. Keep FR-DZ-001 unchanged. Any Location-Timeframe exception, 25% measurement method, or Pending-Zone reuse policy requires a separate proposed rule and explicit user approval, plus DSE OHLCV validation.

### Optional Rule Proposal Register — Source-Mapped Research (NOT ACTIVE)

**Documentation authorization:** User approved option A on 2026-12-24 to record the following 12 episode-derived items as Research Proposals.

**Governance status:** All entries below are RESEARCH_ONLY / CONDITIONAL. This approval authorizes documentation for later review and backtesting only. It does not approve any proposal as an operational rule, does not activate any exception, and does not amend FR-DZ-001, Freshness scoring, the Core 7/7 gate, or Trade Eligibility. All items require separate source verification where noted, DSE backtesting, and explicit rule-by-rule approval before activation.

| Proposal ID | Episode / Timestamp | Research proposal / source teaching to investigate | Current boundary |
|---|---|---|---|
| OR-DZ-001 | Episode 3 — 2:12:57–2:15:00 | Future possibility of considering a Lightly Tested / Pending Zone. | Instructor says ignore this possibility for the current method; definition absent. Research only. |
| OR-DZ-002 | Episode 7 — 58:09–58:50 | A Location Timeframe Zone may be considered when tested up to approximately 25%. | Measurement method is undefined; no general reuse permission. |
| OR-DZ-003 | Episode 8 — 1:17:01–1:17:42 | A Location Zone tested approximately 25% may be considered in a conditional example when the Execution setup is very strong and has good closing. | Context-specific Location + Execution example; not a blanket exception. |
| OR-DZ-004 | Episode 7 — 58:09–58:50 | Execution Timeframe Zone should be Fresh / not tested and of high quality. | Keep distinct from the Location-Timeframe allowance; operational definition to validate. |
| OR-DZ-005 | Episode 8 — 1:17:01–1:17:42 | Execution setup should be strong and fresh when relying on a partially tested Location Zone. | “Strong” and “fresh” criteria need separate approved definitions; no score changes authorized. |
| OR-DZ-006 | Episode 5 — 19:23–20:47 | A Wick-to-Wick Zone already played out should not automatically be reused as a Body-to-Wick entry. | Zone-marking/re-entry research; no automatic conversion or second entry. |
| OR-DZ-007 | Episode 11 — 1:45:26–1:46:07 | Some Pending Orders may remain near the distal-side portion of a Tested Demand Zone and cause temporary reaction/consolidation. | Residual orders do not establish that the zone is Fresh or reusable. |
| OR-DZ-008 | Episode 13 — 24:56–25:38 | Remaining Pending Orders / new buyers may be overwhelmed by opposing selling pressure. | Pending-order balance is uncertain; no OHLCV measurement rule established. |
| OR-DZ-009 | Episode 16 — 1:32:45–1:33:26 | A small residual area near the Distal side of a Tested Zone may temporarily hold price. | Temporary pause does not restore whole-zone Freshness. |
| OR-DZ-010 | Episode 15 — 15:18–15:58 | Repeatedly Tested Supply may eventually break under pressure from stronger / repeatedly respected Demand. | Broader multi-zone context; not a Lightly Tested definition. |
| OR-DZ-011 | Episode 19 — 1:45:45–1:47:09 | Repeated tests consume Pending Orders and weaken Demand/Supply Zones. | General depletion principle; does not define a numeric test threshold. |
| OR-DZ-012 | Episode 10 — 28:24–31:50 | Stop-loss hit / Pending Orders exhaustion may reduce the remaining trade probability; avoid recycling the same failed trade. | **SOURCE RECHECK REQUIRED** before relying on this timestamp or converting it into a rule. |

**Research controls and unresolved questions**
1. “25% tested” has no confirmed measurement formula in the reviewed transcript: zone-height penetration, wick/body, close/intrabar touch, and measurement origin remain unresolved.
2. The Location-Timeframe allowance must not be transferred to Execution-Timeframe Zones without separate evidence and approval.
3. Remaining Pending Orders / residual distal area cannot be inferred reliably from price reaction alone; a measurable DSE data method has not been established.
4. Episode 8 Freshness scoring (Fresh = 3, Tested once = 1.5, Tested 2+ = 0) and the mandatory Core 7/7 gate remain unchanged. A Tested Once score of 1.5 does not qualify a setup through the Core gate.
5. Each proposal must be reviewed individually; approval to document this register is not approval to activate any proposal.

**Current handling:** Keep all OR-DZ-001–OR-DZ-012 inactive and outside the Approved/Active Rule Register. Use them only as source-mapped research questions for later review and DSE backtesting.

### Primary Rule Draft — Fresh Demand Zone Entry (PENDING USER APPROVAL; NOT ACTIVE)

**Draft ID:** DRAFT-FR-DZ-002  
**Status:** Discussion draft only. Not approved and not part of the Active Rule Register.

**Proposed wording for review**
1. A Demand Zone may be considered for a Fresh-Zone entry only if its First Leg-out has been identified.
2. Before a proposed entry, no Completed Test as defined by FR-DZ-001 may have occurred after that First Leg-out.
3. Price returning into the Demand Zone, or remaining inside it after entry, does not by itself constitute a Completed Test.
4. If price touches the Proximal Line and subsequently exits the Demand Zone upward, that event is a Completed Test under FR-DZ-001.
5. Whether a zone becomes permanently ineligible for another entry after a Completed Test, and how stop-loss invalidation affects eligibility, remain separate lifecycle decisions and are not settled by this draft.

**Source basis:** Episode 3 — 53:30–56:56, 1:42:10–1:42:51; Episode 4 — 2:00:30–2:06:31.  
**Impact if later approved:** Defines Fresh Demand Zone entry eligibility; must be reconciled with Episode 8 scoring and Core 7/7 before any Engine implementation.  
**Approval required:** Explicit user approval of the exact wording and boundaries above.

### Remaining Freshness Work

- Episode 8-এর Tested Once = 1.5 এবং Tested 2+ = 0 scoring-এর সঙ্গে Approved Completed Test definition reconcile করতে হবে।
- Episode 3/4-এর fresh-zone-only / one-time-use guidance এবং Core 7/7 mandatory gate-এর সামঞ্জস্য পর্যালোচনা করতে হবে।
- Supply Zone-এর বিপরীতমুখী Completed Test rule আলাদা করে প্রস্তাব ও অনুমোদন নিতে হবে; Demand approval স্বয়ংক্রিয়ভাবে Supply approval নয়।


### Base Candle Definition — Discovery Status Register (DRAFT / NOT APPROVED)

**Discovery scope:** Technical Points — Base Candle Definition only.  
**Current phase:** Discussion and source validation. No Base Candle criterion below is an Approved/Active Rule. This register is a progress record, not an Engine instruction.

| ID | বিষয় / সম্ভাব্য Criteria | বর্তমান অবস্থা | পরবর্তী যাচাই / মন্তব্য |
|---|---|---|---|
| BC-01 | Base একটি Candle হতে পারে। | USER PREFERENCE — KEEP; NOT APPROVED | Source examples-এর সঙ্গে মিলিয়ে দেখা হবে। |
| BC-02 | Base একাধিক Candle-এর Group হতে পারে। | USER PREFERENCE — KEEP; NOT APPROVED | Source examples-এর সঙ্গে মিলিয়ে দেখা হবে। |
| BC-03 | একাধিক Base Candle থাকলে পুরো Group একসঙ্গে বিবেচনা করতে হবে। | USER PREFERENCE — KEEP; NOT APPROVED | Group boundary ও membership criteria নির্ধারণ বাকি। |
| BC-04 | Base Candle-এর Colour নির্ধারক নয়। | USER CLARIFICATION; DRAFT | Candle colour-কে Base শনাক্তকরণের বাধ্যতামূলক শর্ত করা হবে না—চূড়ান্ত Rule Approval বাকি। |
| BC-05 | Base Candle-এর Body তার Wick-এর তুলনায় ছোট হবে। | USER-PROPOSED CRITERION; SOURCE VERIFICATION PENDING | Body ও Wick কোন মাপে তুলনা হবে তা নির্ধারণ বাকি। |
| BC-06 | Base Candle-এর Wick তুলনামূলক বড় হবে। | USER PREFERENCE — KEEP; SOURCE VERIFICATION PENDING | “বড়” বলতে কোন reference/threshold বোঝাবে তা নির্ধারণ বাকি। |
| BC-07 | Base Candle-এর High-Low Range নির্দিষ্ট সীমার মধ্যে থাকবে। | USER PREFERENCE — KEEP; THRESHOLD PENDING | Absolute range, percentage, ATR বা অন্য মাপকাঠি—কোনোটিই অনুমোদিত নয়। |
| BC-08 | Small Body ও Large Wick একসঙ্গে যাচাই করতে হবে। | USER PREFERENCE — KEEP; DRAFT | BC-05/06-এর সঙ্গে যৌথ শর্ত ও পরিমাপ যাচাই বাকি। |
| BC-09 | পাশাপাশি থাকা Base Candle-গুলোর আকারের সম্পর্ক। | CLARIFICATION PENDING | User Option D নির্বাচন করেছেন; নির্দিষ্ট ব্যাখ্যা এখনো পাওয়া যায়নি। অনুমান করা যাবে না। |
| BC-10 | Base Candle-এর বৈশিষ্ট্য Exciting Candle-এর বৈশিষ্ট্য থেকে আলাদা করে যাচাই করতে হবে। | USER-PROPOSED; DRAFT | Exciting Candle Definition সম্পন্ন হলে পাশাপাশি তুলনা ও conflict check হবে। |
| BC-11 | Base-এর আগে একটি অথবা একাধিক Leg-in থাকতে পারে। | USER CLARIFICATION; DRAFT | Source context ও zone grouping-এর সঙ্গে যাচাই বাকি। |
| BC-12 | সাধারণ Zone Formation-এ Leg-in + Base + Leg-out থাকে। | SOURCE-VERIFIED TEACHING; USER APPROVAL PENDING | Episode 3, 15:54–16:34; Episode 5, 25:12–25:53। |
| BC-13 | Base দৃশ্যমান না হলে Lower Timeframe-এ Base খুঁজতে হবে। | SOURCE-VERIFIED TEACHING; USER APPROVAL PENDING | Episode 3 ও Episode 5; special case হিসেবে যাচাই হবে। |
| BC-14 | Lower Timeframe-এও Base না পেলে Episode 5-এর বিকল্প Zone Marking বিবেচনা করা যায়। | SOURCE-VERIFIED CONDITIONAL TEACHING; USER APPROVAL PENDING | এটি Base Candle সংজ্ঞা নয়; Demand Zone-এ Leg-in/Leg-out-এর মাঝের area দিয়ে বিকল্প marking। Episode 5, 25:12–30:06। |
| BC-15 | Gap-এর পরে Base তৈরি হলে Gap-কে Invisible Leg-out / Exciting Candle হিসেবে পড়া যেতে পারে। | SOURCE-VERIFIED CONDITIONAL TEACHING; USER APPROVAL PENDING | Episode 6, 26:07–26:47; exact gap/close conditions ও প্রয়োগ যাচাই বাকি। |
| BC-16 | Body-to-Wick Zone Marking যাচাই করতে হবে। | USER REQUEST — VERIFY | Marking definition ও source example যাচাই বাকি। |
| BC-17 | Wick-to-Wick Zone Marking যাচাই করতে হবে। | USER REQUEST — VERIFY | Marking definition ও source example যাচাই বাকি। |
| BC-18 | একাধিক Base Candle হলে highest Body ও lowest Wick দিয়ে boundary নির্ধারণের Source Rule যাচাই করতে হবে। | SOURCE EVIDENCE IDENTIFIED; USER APPROVAL PENDING | Episode 3, 45:55–50:02; এটি boundary rule, Base identification criterion নয়। |
| BC-19 | Base identification criteria এবং Zone Boundary marking আলাদা করে নথিভুক্ত করতে হবে। | DRAFT INTERPRETATION | সংজ্ঞা ও marking এক নিয়মে মিশে না যায়—পরবর্তী consistency review। |

#### Source findings and boundaries

- **Episode 3, 4:29–12:00:** Base-কে Buyer/Seller struggle বা pause-এর context-এ ব্যাখ্যা করা হয়েছে; candle colour একা Base নির্ধারণ করে না। User standalone Price-Action criteria A1–A3 ও A5–A8 প্রত্যাখ্যান করেছেন; সেগুলো Base criteria হিসেবে ব্যবহার করা হবে না।
- **Episode 3, 15:54–16:34:** সাধারণ Zone-এর Leg-in, Base ও Leg-out structure।
- **Episode 3, 45:55–50:02:** একাধিক Base Candle থাকলে group-এর highest Body ও lowest Wick দিয়ে proximal/distal boundary নির্ধারণের teaching।
- **Episode 5, 25:12–30:06:** Base অনুপস্থিত হলে lower timeframe-এ Base খোঁজা; same-timeframe alternative marking; নির্ভুল Entry Point-এর জন্য lower timeframe-এ Base শনাক্ত করার কথা। কোনো নির্দিষ্ট missing candle-কে Base ঘোষণা করা হয়নি।
- **Episode 6, 26:07–26:47:** Significant Gap-এর পরে Base হলে Gap-কে invisible Leg-out/Exciting Candle হিসেবে ব্যাখ্যার conditional teaching; আরও closing/colour conditions পরে ব্যাখ্যা করার কথা বলা হয়েছে।

#### Measurement gaps — do not invent

Small Body, Large Wick, Body-to-Wick ratio, High-Low range threshold, adjacent Base Candle size tolerance, overlap requirement, and maximum Base Candle count are not yet established as quantified source rules. No percentage, ratio, ATR multiplier, range cap, or candle-count limit may be inserted without source evidence and user review.

#### Current decision boundary

- BC-01–BC-19 are discovery records only; none is Approved or Active.
- “Keep” means retain for drafting/review, not final approval.
- Source-verified teaching is not automatically an Engine rule.
- BC-09 remains blocked until the user explains Option D.
- Exciting Candle definition and Base-vs-Exciting comparison remain pending.
- Fresh Demand Zone Entry draft DRAFT-FR-DZ-002 remains paused until Base Candle and Exciting Candle definition work is complete.
- No application code or Engine implementation is authorized.


### Exciting Candle Definition — EC-06 Progress Update (DISCUSSION / NOT APPROVED)

**User selection received:** 2026-12-24  
**Selected criteria:** A and C  
**Comment:** No comment.

- **EC-06-A — Explosive Leg-out:** The more Explosive the Leg-out, the stronger/better the Zone may be considered.
- **EC-06-C — Meaningful Price Expansion:** The Leg-out must create meaningful Price Expansion beyond the Base.
- **Status:** USER-SELECTED DISCUSSION CRITERIA — NOT A FINAL RULE; NOT APPROVED; NOT ACTIVE.
- **Source basis reviewed:** Episode 3, 19:27–20:09 (more explosive Leg-out indicates a better Zone); Episode 3, 2:08:06 onward (a small Leg-out may still be exciting but can produce a Poor Zone); Episode 6, 50:42–51:22 (mere recovery from a gap is not necessarily a meaningful rally; expansion beyond Base matters).
- **Source limitation:** No exact percentage, ATR, ratio, or formula for measuring Leg-out Strength was identified. Do not invent a numeric formula.
- **Interpretation boundary:** EC-06-A concerns relative Zone quality/strength; EC-06-C concerns whether meaningful expansion beyond Base occurred. They are distinct concepts and need precise operational wording before final proposal.
- **Not selected:** Option B (Leg-out should be larger than Leg-in) and Option D (small Leg-out may qualify as Exciting but Zone may be Poor) were not selected as EC-06 criteria. Their disposition is recorded separately in the Rejected Rule Book as DEFERRED / NOT SELECTED, not as proof that the source teaching itself is false.
- **Next action:** Clarify the operational meaning and observable evidence for “more Explosive” and “meaningful Price Expansion”; then prepare a complete Proposed Rule and request explicit Final Approval.


### EC-06-A — Additional Source Review Instruction (DISCUSSION / RESEARCH IN PROGRESS)

**User selection:** Option B — search further Episodes and Source Documents for additional explanation or measurable criteria for “Explosive” Leg-out.  
**User comment:** No comment.  
**Status:** RESEARCH REQUEST — NOT A RULE; NOT APPROVED; NOT ACTIVE.

**Additional source findings identified during this review:**
- **Episode 3 — 45:13–45:55:** Instructor says, in a technical sense, Leg-out should be greater than Leg-in; the transcript does not define the comparison metric.
- **Episode 3 — 58:21–59:02:** Green Exciting Candle identification considers the Opening Price location in relation to the reference level; the instructor says a gap case will be handled separately. This is a candle-identification detail, not a Leg-out Strength formula.
- **Episode 3 — 2:08:06 onward:** A small Leg-out may technically complete a zone but can leave it Poor because it has not achieved a substantial upward move.
- **Episode 6 — 25:41–26:47:** Significant Gap + Base Candle can be interpreted as an invisible Leg-out / Exciting Candle in a conditional structure; the instructor explicitly says further closing/colour details will be explained later.
- **Episode 6 — 50:42–51:22:** Merely recovering from a gap down is not necessarily a meaningful rally if price does not rise above the Base; meaningful expansion is important.

**Research boundary:** These findings do not establish an objective numeric threshold for “Explosive”. Do not infer a percentage, ATR multiple, range ratio, volume threshold, or Leg-out/Leg-in formula without explicit source evidence. Continue reviewing available raw Episodes and preserve Source Teaching separately from interpretation.

**Next action:** Complete the broader source review; report any additional direct teachings, contradictions, examples, and unresolved measurement gaps before asking the user to define or approve a Proposed Rule.


### EC-06 — Expanded Source Review: Explosive / Multiple Leg-out Strength (DISCUSSION / RESEARCH ONLY)

**Research update date:** 2026-12-24  
**Status:** Source findings and user-selected discussion criteria only — NOT APPROVED; NOT ACTIVE.

**User-selected EC-06 discussion criteria retained:**
- **EC-06-A — Explosive Strength:** The more Explosive the Leg-out, the stronger/better the Zone may be considered.
- **EC-06-B — Meaningful Price Expansion:** Leg-out must create meaningful Price Expansion beyond the Base.
- **New user-raised research point:** Consecutive multiple Explosive Candles may indicate a stronger/better Zone. This is recorded as a RESEARCH PROPOSAL only; the user has not yet approved its operational definition, scoring impact, or whether it is distinct from Multiple Leg-out.

**Additional direct Source Teaching located in the available raw transcript set:**
- **Episode 5 — 10:59–12:21:** Instructor explains that a Zone's strength is influenced by Explosive Leg-out and the maximum number of Leg-out candles. Where the Base Candle count is higher, Explosive and Multiple Leg-out may balance the structure. The instructor emphasizes that there must be a good movement/imbalance within the Leg-out, showing a meaningful move from the origin.
- **Episode 8 — 14:58–15:42 and 17:47–18:29:** Explicit Strength scoring: two Exciting Leg-out Candles = 2 points; one Exciting Candle with a Gap = 2 points; one Exciting Candle without a Gap = 1 point. Three or four Exciting Candles still receive a maximum Strength score of 2. This is Source Teaching and must be reconciled with the project's Core Score before implementation; it is not independently approved as a new rule here.
- **Episode 9 — 1:06:52–1:07:32:** Even two apparently very Explosive Leg-out candles may have little/no total achievement in price movement. Candle appearance/count alone is therefore insufficient; total Price Achievement matters.
- **Episode 12 — 28:08–28:48:** An example contrasts a setup with only one remaining Exciting Candle against a hypothetical stronger sequence where that candle is very Explosive and another Explosive Candle follows. This is contextual qualitative comparison, not a standalone numeric formula.
- **Episode 12 — 1:33:06–1:33:46:** Consecutive Green Exciting Candles over multiple days are discussed in the context of continued price advance and possible formation of a new higher-timeframe location/trend. This is not stated as a direct Leg-out Strength score.
- **Episode 15 — 58:13–59:35:** Exciting Candle is defined by Body >50% of total High-Low Range. A visibly large difference between Opening and Closing prices, with a large-looking candle, may be described as Explosive. No additional numeric Explosive threshold is provided.
- **Episode 16 — 2:44:59–2:45:42:** A good Demand Zone is described in terms of Multiple Leg-out and Strong Leg-out, with a substantial Rally; a corresponding meaningful correction/pullback is discussed in the broader context. This supports the qualitative importance of Multiple Strong Leg-out and overall price movement.
- **Episode 4 — previously reviewed example:** A candle may meet the Exciting body-ratio definition but fail to produce meaningful movement beyond the Base; this can leave the Zone poor.
- **Episode 6 — 50:42–51:22:** Merely recovering from a gap down is not necessarily a meaningful Rally if price does not rise above the Base; meaningful expansion matters.
- **Episode 3 — 19:27–20:09 and 2:08:06 onward:** More Explosive Leg-out is associated with a better Zone, while a small Leg-out may technically complete a Zone but leave it Poor due to insufficient achievement.

**Source-supported concepts to keep distinct:**
1. **Exciting Candle identification:** Body >50% of Total High-Low Range (Episode 15); this is separate from the qualitative description of Explosive.
2. **Explosive appearance:** large Opening-to-Closing difference / visibly large candle (Episode 15); no numeric threshold beyond the Exciting definition was found.
3. **Multiple Leg-out:** several Leg-out candles may improve Zone strength, especially when Explosive and when the Base structure is larger (Episode 5 and Episode 16).
4. **Strength scoring:** Episode 8 caps Strength at 2 even when there are three or four Exciting Candles; gap conditions also affect the example scoring.
5. **Price Achievement:** total movement beyond Base is important; multiple visually Explosive candles can still have little total achievement (Episode 9).
6. **Consecutive Exciting Candles:** Episode 12 provides a consecutive-candle price-advance example, but does not establish a direct rule that consecutive Explosive candles automatically increase Leg-out Strength.

**Measurement gaps / controls:**
- No confirmed numeric formula for Explosive beyond the >50% Body rule for Exciting Candle and the qualitative Opening–Closing / visual-size description.
- No ATR multiplier, volume threshold, range ratio, minimum absolute movement, or consecutive-candle count threshold has been found.
- “Multiple Leg-out” and “Consecutive Explosive Candles” must not be assumed synonymous until the source structure is clarified.
- Episode 8's Strength score must be treated as source teaching for review; do not silently merge it with EC-06 or change the project's score architecture.
- Do not add a Leg-out > Leg-in criterion; the user explicitly instructed that this wording be removed from the EC-06 criteria list. Any source mention of that comparison is excluded from the user's selected criteria.
- No formula or Engine behavior may be invented. DSE OHLCV measurability and backtesting remain required.

**Next action:** Continue source cross-check for remaining relevant transcript sections and locate missing Episode 2 / Episode 17 transcripts if available. Then prepare one consolidated EC-06 Proposed Rule, separating Explosive definition, Multiple Leg-out, Consecutive Explosive Candles, Price Achievement, and Episode 8 scoring. Seek explicit user approval before marking any of them Approved or Active.


## 2. Applied Rule Register

### FR-DZ-001 — Demand Zone Completed Test Definition

| Field | Details |
|---|---|
| Rule ID | FR-DZ-001 |
| Rule Title | Demand Zone Completed Test Definition |
| Exact Rule | Demand Zone-এর First Leg-out-এর পর Price Proximal Line স্পর্শ করে Zone থেকে উপরে বের হলে সেটিকে একটি Completed Test হিসেবে গণ্য করতে হবে। শুধু Zone-এর ভেতরে প্রবেশ করে অবস্থান করলে Tested গণ্য করা যাবে না। |
| Scope | Demand Zone Freshness / Completed Test identification |
| Rationale / Source | Episode 3 ও Episode 4 Raw Transcript; timestamps documented above |
| Impact | Freshness test-event identification; score thresholds and trade eligibility remain subject to separate approved rules |
| Validation | DSE OHLCV backtesting and edge-case validation required before engine implementation |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-24 |
| Effective Version | 2.1 |
| Status | ACTIVE — approved rule; implementation pending overall rulebook completion |


## 3. নতুন Rule Entry Template

| Field | Required information |
|---|---|
| Rule ID | Unique ID |
| Rule Title | সংক্ষিপ্ত নাম |
| Exact Rule | অনুমোদিত সুনির্দিষ্ট wording |
| Scope | কোথায়/কখন প্রযোজ্য |
| Rationale / Source | কারণ ও উৎস |
| Impact | Engine, score, risk, data ও UI-তে প্রভাব |
| Validation | প্রয়োজনীয় test/backtest |
| Approval | ব্যবহারকারীর স্পষ্ট অনুমতি |
| Approval Date | অনুমোদনের তারিখ |
| Effective Version | কার্যকর version |
| Status | ACTIVE / AMENDED / SUSPENDED / RETIRED |

## 4. Change Request Template

| Field | Required information |
|---|---|
| Request ID | Unique ID |
| Related Rule ID | সংশ্লিষ্ট Rule, থাকলে |
| Change Type | ADD / AMEND / SUSPEND / RETIRE |
| Current Wording | বর্তমান wording |
| Proposed Wording | প্রস্তাবিত wording |
| Reason & Evidence | কারণ, source ও evidence |
| Impact / Risk | সম্ভাব্য প্রভাব |
| Decision | APPROVED / REJECTED / NEEDS_REVISION / DEFERRED |
| User Approval & Date | স্পষ্ট অনুমতি ও তারিখ |

## 5. Change History

| Version | Change |
|---|---|
| 2.0 | আগের সব Applied Rule/Entry সরিয়ে register নতুন করে শুরু করা হয়েছে। |
| 2.1 | FR-DZ-001 Demand Zone Completed Test Definition ব্যবহারকারীর স্পষ্ট অনুমোদনে ACTIVE Register-এ যোগ; Lightly Tested Pending Zone আলাদা NOT ACTIVE Conditional Research হিসেবে সংরক্ষণ। |
| 2.2 | User-approved documentation authorization অনুযায়ী OR-DZ-001–OR-DZ-012 source-mapped Research Proposal হিসেবে যুক্ত; Fresh Demand Zone Entry-এর DRAFT-FR-DZ-002 খসড়া আলাদা করে নথিভুক্ত। কোনো নতুন Active Rule অনুমোদিত/সক্রিয় হয়নি। |
| 2.3 | Base Candle Definition-এর BC-01–BC-19 Discovery Status Register Discussion / Progress Update-এ যোগ; সবগুলো DRAFT / NOT APPROVED, BC-09 clarification pending। |
| 2.4 | EC-06-এর user selection A ও C Discussion / Progress Update-এ নথিভুক্ত; B ও D নির্বাচিত হয়নি—Rejected Rule Book-এ DEFERRED / NOT SELECTED হিসেবে cross-reference। কোনো Exciting Candle Rule Approved বা Active হয়নি। |
| 2.5 | EC-06-A-তে user Option B নির্বাচন করেছেন: আরও Episode/Source Document যাচাই করতে হবে। অতিরিক্ত source findings ও research boundaries Discussion / Progress Update-এ নথিভুক্ত; কোনো নতুন Rule Approved/Active হয়নি। |
| 2.6 | EC-06-এর expanded transcript review, Episode 5/8/9/12/15/16 findings, Episode 8 Strength scoring, Price Achievement distinction, এবং consecutive Explosive Candle research proposal Discussion / Progress Update-এ যোগ; সবই NOT APPROVED / NOT ACTIVE। |

## 6. Related Documents

- [Rejected Rule Book](REJECTED_RULE_BOOK.md)
- [Master Rulebook](DSE_SMART_MONEY_MONITOR_RULEBOOK.md)
- [Engine Rules & Bypass Policy](ENGINE_RULES_AND_BYPASS_POLICY.md)

**End of Applied Rule Book — Version 2.6**
