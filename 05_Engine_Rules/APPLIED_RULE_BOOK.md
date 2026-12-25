# DSE Smart Money Monitor — Applied Rule Book

**Document ID:** DSE-SMC-ARB-001  
**Version:** 3.3  
**Status:** ACTIVE REGISTER — five explicitly approved Rules  
**Purpose:** এখানে কেবল ব্যবহারকারীর স্পষ্ট অনুমোদন পাওয়া এবং বর্তমানে কার্যকর Rule রাখা হবে।

## 1. Rule Governance

| Status | অর্থ |
|---|---|
| ACTIVE | ব্যবহারকারীর স্পষ্ট অনুমোদিত এবং বর্তমানে প্রযোজ্য |
| AMENDED | অনুমোদনের মাধ্যমে সংশোধিত |
| SUSPENDED | সাময়িকভাবে প্রয়োগ বন্ধ |
| RETIRED | অনুমোদনের মাধ্যমে প্রয়োগ থেকে অবসরপ্রাপ্ত |

- Draft, Proposal, Research Finding, Pending Review বা User Preference এই নথিতে Rule হিসেবে রাখা যাবে না।
- কোনো Rule যোগ, পরিবর্তন, স্থগিত বা অবসরপ্রাপ্ত করতে ব্যবহারকারীর স্পষ্ট সিদ্ধান্ত প্রয়োজন।
- প্রতিটি Rule-এর unique Rule ID, exact wording, scope, rationale/source, impact, validation, approval date এবং effective version থাকতে হবে।
- Research findings ও unresolved questions `RESEARCH_QUESTIONS_AND_FINDINGS.md`-এ থাকবে।
- Pending Rule Draft ও Review Status `RULE_DRAFT_REVIEW_REGISTER.md`-এ থাকবে।
- স্পষ্টভাবে Rejected / Excluded / Deferred / Not Selected সিদ্ধান্ত `REJECTED_RULE_BOOK.md`-এ থাকবে।
- কোনো Draft বা Research Proposal স্বয়ংক্রিয়ভাবে Active হবে না।

## 2. Applied Rule Register

### FR-DZ-001 — Demand Zone Completed Test Definition

| Field | Details |
|---|---|
| Rule ID | FR-DZ-001 |
| Rule Title | Demand Zone Completed Test Definition |
| Exact Rule | Demand Zone-এর First Leg-out-এর পর Price Proximal Line স্পর্শ করে Zone থেকে উপরে বের হলে সেটিকে একটি Completed Test হিসেবে গণ্য করতে হবে। শুধু Zone-এর ভেতরে প্রবেশ করে অবস্থান করলে Tested গণ্য করা যাবে না। |
| Scope | Demand Zone Freshness / Completed Test identification |
| Rationale / Source | Episode 3 ও Episode 4 Raw Transcript; source timestamps ও evidence পূর্ববর্তী Rule Review-তে নথিভুক্ত |
| Impact | Freshness test-event identification; score thresholds and trade eligibility remain subject to separate approved rules |
| Validation | DSE OHLCV backtesting and edge-case validation required before engine implementation |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-24 |
| Effective Version | 2.1 |
| Status | ACTIVE — approved rule; implementation pending overall rulebook completion |

**Scope boundaries**
1. এই Rule Demand Zone-এর জন্য অনুমোদিত; Supply Zone-এর বিপরীত নিয়ম এতে অনুমোদিত হয়নি।
2. এটি একাই সম্পূর্ণ Zone lifecycle, permanent reuse eligibility, stop-loss invalidation বা Entry method নির্ধারণ করে না।
3. Freshness scoring thresholds এবং Core 7/7 Trade Qualification Gate-এ এই Rule নিজে কোনো পরিবর্তন আনে না।
4. Engine implementation-এর আগে DSE OHLCV backtesting ও edge-case validation প্রয়োজন।

### Base Candle Character Properties — Approved Serial Order

নিচের তিনটি Property ব্যবহারকারীর স্পষ্ট অনুমোদনে Serial No. 1–3 হিসেবে সাজানো হয়েছে। বাদ দেওয়া/Excluded Property-গুলো এই তালিকায় রাখা হয়নি। বিদ্যমান Rule ID অপরিবর্তিত রাখা হয়েছে।

#### Serial No. 1 — BC-C01: Small Body Character

| Field | Details |
|---|---|
| Serial No. | 1 |
| Rule ID | BC-C01 |
| Exact Rule | Base Candle-এর Body তুলনামূলক ছোট হবে। |
| Scope | Base Candle Character |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-24 |
| Status | ACTIVE — validation and measurement definition pending |


#### Serial No. 2 — BC-C05: Combined Upper and Lower Wick Character

| Field | Details |
|---|---|
| Serial No. | 2 |
| Rule ID | BC-C05 |
| Exact Rule | Upper Wick ও Lower Wick-এর সম্মিলিত দৈর্ঘ্য Body-এর দৈর্ঘ্যের চেয়ে বেশি হবে। |
| Scope | Base Candle Character |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-24 |
| Status | ACTIVE — validation and overlap review pending |



### Approved Base Candle — International Single-Candle Reference Types

**Status:** APPROVED REFERENCE CLASSIFICATION — included for Base Candle analysis; these labels are not independent mandatory qualification criteria and do not create additional Technical Points.

| Ref ID | Single-Candle Type | General visual characteristics | Interpretation boundary |
|---|---|---|---|
| BC-REF-01 | Doji | Open and Close are equal or very close, creating an extremely small or near-zero real body; upper/lower shadows may vary. | Indicates indecision; shape alone does not establish a Base or reversal. |
| BC-REF-02 | Spinning Top | Small real body, generally positioned near the middle of the candle range, with upper and lower shadows. | A small-body / two-sided-wick reference shape; no numeric ratio is adopted. |
| BC-REF-03 | Hammer | Small body near the upper part of the candle range, long lower shadow, and small or absent upper shadow. | Conventional reversal interpretation depends on preceding downtrend and context; not automatically a qualifying Base Candle. |
| BC-REF-04 | Inverted Hammer | Small body near the lower part of the candle range, long upper shadow, and small or absent lower shadow. | Conventional interpretation depends on preceding downtrend and context; not automatically a qualifying Base Candle. |
| BC-REF-05 | Shooting Star | Small body near the lower part of the candle range, long upper shadow, and small or absent lower shadow. | Same broad geometry as an Inverted Hammer; conventional name/interpretation depends on preceding uptrend and context. |
| BC-REF-06 | Marubozu | Long real body with little or no upper/lower shadow. | Directional momentum reference; its large body generally contrasts with BC-C01 Small Body, so it is not automatically a qualifying Base Candle. |

**Application boundaries**
1. These six types are approved as a reference classification for analysing single-candle anatomy under Base Candle research.
2. Existing approved Base Candle Character Rules BC-C01, BC-C05 and BC-C08 remain unchanged and take precedence as the currently approved properties.
3. A reference-type label alone does not qualify a candle as a Base Candle, create a Zone, or generate an entry/trade signal.
4. No numeric body, wick, range, or ratio thresholds are introduced by this catalogue.
5. Pattern interpretation that depends on prior trend (e.g. Hammer vs. Shooting Star context) must not be mistaken for a standalone candle-shape property.
6. Engulfing Pattern is deliberately excluded from this Applied reference list because it is a two-candle formation, whereas this catalogue is limited to single-candle types.


### BC-ZS-001 — Base Candle Count and Zone Strength

| Field | Details |
|---|---|
| Rule ID | BC-ZS-001 |
| Exact Rule | একটি Zone তৈরি হওয়ার সময় একটি Base Candle থাকতে পারে, একাধিক Base Candle-ও থাকতে পারে। অন্যান্য বিষয় সমান থাকলে, Base Candle-এর সংখ্যা যত কম হবে, Zone তত বেশি শক্তিশালী হিসেবে বিবেচিত হবে। |
| Scope | Zone Formation / comparative Zone Strength |
| Rationale / Source | Explicit user-defined rule; source consistency review and DSE validation remain pending |
| Impact | Fewer Base Candles are a comparative strength factor only when other relevant conditions are equal; this rule does not define a numeric Strength score or override Leg-out quality. |
| Validation | Source-example review and DSE OHLCV backtesting required before Engine implementation |
| Approval | Exact wording explicitly approved by user after BC-Q01 review |
| Approval Date | 2026-12-24 |
| Effective Version | 3.1 |
| Status | ACTIVE — approved rule; implementation pending overall rulebook completion |


#### Serial No. 3 — BC-C08: Candle Colour Independence

| Field | Details |
|---|---|
| Serial No. | 3 |
| Rule ID | BC-C08 |
| Exact Rule | Base Candle Green অথবা Red—যেকোনো Colour-এর হতে পারবে। |
| Scope | Base Candle Character |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-24 |
| Status | ACTIVE |


## 3. Change History

| Version | Change |
|---|---|
| 2.0 | আগের Applied Rule/Entry সরিয়ে register নতুন করে শুরু করা হয়েছে। |
| 2.1 | FR-DZ-001 Demand Zone Completed Test Definition ব্যবহারকারীর স্পষ্ট অনুমোদনে ACTIVE Register-এ যোগ করা হয়েছে। |
| 2.2 | OR-DZ-001–OR-DZ-012 source-mapped Research Proposal হিসেবে নথিভুক্ত; Fresh Demand Zone Entry-এর DRAFT-FR-DZ-002 আলাদা করে নথিভুক্ত। কোনো নতুন Active Rule অনুমোদিত/সক্রিয় হয়নি। |
| 2.3 | Base Candle Definition-এর BC-01–BC-19 Discovery Status Register Discussion / Progress Update-এ যোগ; সবগুলো DRAFT / NOT APPROVED। |
| 2.4 | EC-06-এর user selection A ও C Discussion / Progress Update-এ নথিভুক্ত; কোনো Exciting Candle Rule Approved বা Active হয়নি। |
| 2.5 | EC-06-A-তে user Option B নির্বাচন করেছেন: আরও Episode/Source Document যাচাই করতে হবে। অতিরিক্ত source findings ও research boundaries নথিভুক্ত; কোনো নতুন Rule Approved/Active হয়নি। |
| 2.6 | EC-06-এর expanded transcript review, source findings, Price Achievement distinction এবং consecutive Explosive Candle research proposal নথিভুক্ত; সবই NOT APPROVED / NOT ACTIVE। |
| 2.7 | EC-06-এর বিস্তারিত source research, open questions ও measurement gaps আলাদা Research Document-এ স্থানান্তর; Applied Rule Book-এ সংক্ষিপ্ত status রাখা হয়েছিল। |
| 2.8 | Applied Rule Book পরিষ্কার করা হয়েছে: শুধু Approved/Active FR-DZ-001 রাখা হয়েছে। Pending Draft ও Review Notes নতুন Rule Draft & Review Register-এ এবং OR-DZ-001–OR-DZ-012 Research Document-এ স্থানান্তর করা হয়েছে। কোনো Rule-এর approval status পরিবর্তন করা হয়নি। |
| 2.9 | ব্যবহারকারীর স্পষ্ট অনুমোদনে BC-C01, BC-C04, BC-C05 ও BC-C08 Base Candle Character Rule হিসেবে যোগ করা হয়েছে। BC-C04/BC-C05-এর সম্ভাব্য overlap consistency review-এর জন্য চিহ্নিত। |
| 3.0 | ব্যবহারকারীর নির্দেশে পূর্বে Approved BC-C04 Applied Rule Book থেকে RETIRED করা হয়েছে; সিদ্ধান্তের audit record Rejected Rule Book-এ রাখা হয়েছে। |
| 3.1 | BC-Q01-এর স্পষ্ট অনুমোদনে BC-ZS-001 — Base Candle Count and Zone Strength যোগ করা হয়েছে; এটি comparative strength guidance, numeric score নয়। |
| 3.2 | ব্যবহারকারীর পুনর্নিশ্চিত অনুমোদনে Base Candle Character-এর BC-C01, BC-C05 ও BC-C08-কে Serial No. 1–3 হিসেবে সাজানো হয়েছে; বাদ দেওয়া Property-গুলো তালিকায় রাখা হয়নি; existing Rule ID অপরিবর্তিত। |
| 3.3 | ব্যবহারকারীর স্পষ্ট নির্দেশে Doji, Spinning Top, Hammer, Inverted Hammer, Shooting Star ও Marubozu-কে Base Candle-এর Approved International Single-Candle Reference Types হিসেবে যোগ করা হয়েছে। Engulfing বাদ, কারণ এটি two-candle pattern। Reference type কোনো স্বতন্ত্র mandatory qualification বা Technical Point নয়। |

## 4. Related Documents

- [Rule Draft & Review Register](RULE_DRAFT_REVIEW_REGISTER.md)
- [Research Questions & Findings](RESEARCH_QUESTIONS_AND_FINDINGS.md)
- [Rejected Rule Book](REJECTED_RULE_BOOK.md)
- [Master Rulebook](DSE_SMART_MONEY_MONITOR_RULEBOOK.md)
- [Engine Rules & Bypass Policy](ENGINE_RULES_AND_BYPASS_POLICY.md)

**End of Applied Rule Book — Version 3.2**
