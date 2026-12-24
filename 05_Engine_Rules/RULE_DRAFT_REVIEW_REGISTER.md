# DSE Smart Money Monitor — Rule Draft & Review Register

**Document ID:** DSE-SMC-RDR-001  
**Version:** 1.5  
**Status:** ACTIVE DISCOVERY REGISTER — pending items only; approved decisions are cross-referenced to Applied Rule Book  
**Purpose:** Applied Rule Book থেকে Pending, Draft, Discussion ও User Review Status-এ থাকা বিষয়গুলো আলাদা করে সংরক্ষণ। এই নথি কোনো Rule-কে অনুমোদন বা Engine-এ প্রয়োগের অনুমতি দেয় না।

## 1. Governance

1. এই Register-এর কোনো বিষয় Applied/Active Rule নয়।
2. “Keep” মানে drafting/review-এর জন্য রাখা; Final Approval নয়।
3. Source Teaching, user preference, proposal এবং approved Rule আলাদা করে চিহ্নিত করতে হবে।
4. প্রতিটি Rule নিয়ে আলোচনা → detailed proposal → impact/risk → explicit user approval ক্রম অনুসরণ করতে হবে।
5. Research question ও source findings-এর পূর্ণ বিবরণ `RESEARCH_QUESTIONS_AND_FINDINGS.md`-এ থাকবে।
6. স্পষ্টভাবে Rejected / Deferred / Not Selected সিদ্ধান্ত `REJECTED_RULE_BOOK.md`-এ থাকবে।
7. Coding নিষিদ্ধ থাকবে যতক্ষণ Rule Books complete/reviewed, approval ও consistency audit complete, Engine Blueprint অনুমোদিত এবং user স্পষ্টভাবে Coding Phase অনুমোদন না দেন।

## 2. Temporary Working Notes — Pending Final Review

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



## 3. Technical Points Roadmap — NOT ACTIVE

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



## 4. Fresh Demand Zone Entry Draft — NOT APPROVED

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



## 5. Base Candle Definition — Discovery Status Register

### Base Candle Definition — Discovery Status Register (DRAFT / NOT APPROVED)

**Discovery scope:** Technical Points — Base Candle Definition only.  
**Current phase:** Discussion and source validation. No Base Candle criterion below is an Approved/Active Rule. This register is a progress record, not an Engine instruction.

| ID | বিষয় / সম্ভাব্য Criteria | বর্তমান অবস্থা | পরবর্তী যাচাই / মন্তব্য |
|---|---|---|---|
| BC-01 | Base একটি Candle হতে পারে। | APPROVED VIA BC-ZS-001 | একটি Zone-এ একটি Base Candle গ্রহণযোগ্য। Applied Rule Book দেখুন। |
| BC-02 | Base একাধিক Candle-এর Group হতে পারে। | APPROVED VIA BC-ZS-001 | একাধিক Base Candle-ও গ্রহণযোগ্য; কম Base Candle-কে comparative strength factor হিসেবে বিবেচনা করা হবে। Applied Rule Book দেখুন। |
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

- BC-01 ও BC-02-এর single/multiple Base acceptance BC-ZS-001-এর মাধ্যমে অনুমোদিত; BC-03–BC-19-এর অন্যান্য বিষয় discovery/review status-এ থাকবে।
- “Keep” means retain for drafting/review, not final approval.
- Source-verified teaching is not automatically an Engine rule.
- BC-09-এর adjacent Base Candle size relationship এখনো আলাদা clarification/research item; BC-Q01-এর single-vs-multiple decision দিয়ে এটি নিষ্পত্তি হয়নি।
- Exciting Candle definition and Base-vs-Exciting comparison remain pending.
- Fresh Demand Zone Entry draft DRAFT-FR-DZ-002 remains paused until Base Candle and Exciting Candle definition work is complete.
- No application code or Engine implementation is authorized.




## 6. Exciting Candle Definition — EC-06 Status

### Exciting Candle Definition — EC-06 Status (DISCUSSION / NOT APPROVED)

- User-selected discussion criteria: **A — more Explosive Leg-out may indicate a stronger/better Zone; C — Leg-out must create meaningful Price Expansion beyond Base.**
- User also raised consecutive Explosive Candles as a research idea; this is not approved as a Rule.
- Additional source findings, research questions, measurement gaps, and next actions are maintained separately in [RESEARCH_QUESTIONS_AND_FINDINGS.md](RESEARCH_QUESTIONS_AND_FINDINGS.md).
- **No EC-06 Rule or scoring change is Approved or Active.** When the research is sufficiently answered, present the evidence to the user and ask whether to add any finding as a Rule / Proposal. Do not add it automatically.
- No coding or Engine implementation is authorized.




## 7. Current Status Summary

- Approved / Active Rules: FR-DZ-001, BC-C01, BC-C05, BC-C08 and BC-ZS-001; see Applied Rule Book. BC-C04 was retired at the user's instruction.
- Core 7/7, Optional 6, Core components, Gap Theory scoring and Technical Points 13-point relationship remain subject to review; no new Active Rule is created here.
- DRAFT-FR-DZ-002, BC-03–BC-19 (except any separately approved item cross-referenced above), and EC-06 are not approved.
- Episode-specific source research and unresolved questions remain in Research Questions & Findings.
- OR-DZ-001–OR-DZ-012 are research proposals, not operational Rules; see Research Document.
- Rejected / not selected items remain in Rejected Rule Book.

## 8. Base Candle Character — User Decision Record (2026-12-24)

**Scope:** Individual Base Candle Character only. Zone Identification, number of Base Candles, Zone Strength and Zone Boundary criteria are outside this review.

| ID | Rule / Proposal | User Decision | Current Status |
|---|---|---|---|
| BC-C01 | Base Candle-এর Body তুলনামূলক ছোট হবে। | Approve | APPROVED — recorded in Applied Rule Book |
| BC-C02 | Revised: Base Candle-এর Wick Part-এর মোট Range (Upper Wick + Lower Wick), Body-এর তুলনায় বড় হবে। | EXCLUDED — user confirmed duplicate on 2026-12-24 | Duplicate of approved BC-C05; see BC-CHAR-EX-003 in Rejected Rule Book |
| BC-C03 | Wick-এর মোট দৈর্ঘ্য Body-এর দৈর্ঘ্যের চেয়ে বেশি হবে। | EXCLUDED — user instructed removal | Duplicate of approved BC-C05; see BC-CHAR-EX-001 in Rejected Rule Book |
| BC-C04 | Wick-এর দৈর্ঘ্য Body-এর তুলনায় বেশি হবে। | Delete | RETIRED — user instructed removal from Applied Rule Book; audit record in Rejected Rule Book |
| BC-C05 | Upper Wick ও Lower Wick-এর সম্মিলিত দৈর্ঘ্য Body-এর দৈর্ঘ্যের চেয়ে বেশি হবে। | Approve | APPROVED — recorded in Applied Rule Book |
| BC-C06 | Body ছোট হবে এবং দুই Wick-এর সম্মিলিত দৈর্ঘ্য Body-এর চেয়ে বেশি হবে। | EXCLUDED — user instructed removal | Combined restatement of approved BC-C01 and BC-C05; see BC-CHAR-EX-002 in Rejected Rule Book |
| BC-C07 | Base Candle-এর Total High-Low Range নির্দিষ্ট সীমার মধ্যে থাকবে। | REJECTED — user explicitly rejected | Not an approved criterion; retain rejection record/status |
| BC-C08 | Base Candle Green অথবা Red—যেকোনো Colour-এর হতে পারবে। | Approve | APPROVED — recorded in Applied Rule Book |

**Important overlap notes**
- BC-C03 ও BC-C06 active review list থেকে বাদ দেওয়া হয়েছে; কারণ ও disposition Rejected Rule Book-এ সংরক্ষিত।
- BC-C04 was retired at the user's instruction on 2026-12-24; see BC-CHAR-RET-001 in Rejected Rule Book.
- BC-C02 was excluded on 2026-12-24 after the user confirmed that its revised Wick Part condition duplicates BC-C05; see BC-CHAR-EX-003 in Rejected Rule Book.
- BC-C07 was explicitly REJECTED by the user; it is not an Approved or pending criterion.

## 9. Base Candle Count & Zone Strength — BC-Q01 Decision (2026-12-24)

**Question:** একটি Zone তৈরি হওয়ার সময় Base কি একটি Candle হতে পারে, নাকি একাধিক পাশাপাশি Candle মিলেও একটি Base তৈরি হতে পারে?

**User decision:** Option 4 — Modify / own explanation. The user stated that a Zone may contain one or multiple Base Candles, but fewer Base Candles make the Zone stronger.

**Exact wording approved by user:**

> একটি Zone তৈরি হওয়ার সময় একটি Base Candle থাকতে পারে, একাধিক Base Candle-ও থাকতে পারে। অন্যান্য বিষয় সমান থাকলে, Base Candle-এর সংখ্যা যত কম হবে, Zone তত বেশি শক্তিশালী হিসেবে বিবেচিত হবে।

**Rule ID:** BC-ZS-001  
**Status:** APPROVED / ACTIVE — recorded in Applied Rule Book Version 3.1.  
**Boundary:** Comparative strength factor only when other relevant conditions are equal; no numeric score or override of Leg-out quality is implied. Source consistency review and DSE validation remain pending.


**End of Rule Draft & Review Register — Version 1.5**
