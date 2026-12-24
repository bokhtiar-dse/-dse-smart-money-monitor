# DSE Smart Money Monitor — Rejected Rule Book

**Document ID:** DSE-SMC-RRB-001  
**Version:** 1.0  
**Status:** ACTIVE REGISTER — decisions to exclude/defer are recorded here  
**Prepared:** 2026-12-24  
**Purpose:** যেসব module, rule, feature বা proposal বাদ দেওয়া হয়েছে, প্রত্যাখ্যাত হয়েছে, স্থগিত রাখা হয়েছে, অথবা বর্তমানে প্রয়োগ করা হচ্ছে না—সেগুলো কারণ, সিদ্ধান্ত, পুনর্বিবেচনার শর্ত ও history-সহ এখানে রাখা হবে। ভবিষ্যতে প্রয়োজন হলে এখান থেকেই পুনরায় প্রস্তাব করা যাবে।

> **গুরুত্বপূর্ণ:** Rejected Rule Book কোনো “চিরতরে নিষিদ্ধ” তালিকা নয়। এখানে প্রতিটি entry-র সঠিক disposition থাকবে। REJECTED, DEFERRED, EXCLUDED এবং RETIRED এক অর্থে ব্যবহার করা যাবে না। কোনো entry পুনরায় চালু করতে হলে explicit user approval এবং Applied Rule Book update করতে হবে।

---

## 1. Disposition / Status Definitions

| Status | অর্থ | ভবিষ্যৎ পদক্ষেপ |
|---|---|---|
| REJECTED | প্রস্তাবটি বিবেচনা করে গ্রহণ করা হয়নি | নতুন evidence ও নতুন approval ছাড়া ব্যবহার নয় |
| EXCLUDED | বর্তমান project scope থেকে বাদ | Scope change approval পেলে পুনর্বিবেচনা |
| DEFERRED | এখন নয়; ভবিষ্যতের জন্য স্থগিত | নির্ধারিত dependency/সময়/প্রয়োজন পূরণ হলে review |
| RETIRED | আগে Applied ছিল, পরে বন্ধ করা হয়েছে | প্রয়োজন হলে নতুন change request |
| UNDER_REVIEW | পুনর্বিবেচনা চলছে; এখনো active নয় | সিদ্ধান্ত না হওয়া পর্যন্ত production-এ নয় |

## 2. Current Excluded / Deferred Register

### RR-001 — Fundamental Analysis module
**Status:** EXCLUDED  
**Decision:** Fundamental Analysis module বর্তমান DSE Smart Money Monitor scope থেকে বাদ।  
**Reason:** ব্যবহারকারীর স্পষ্ট project scope decision।  
**Current handling:** Engine-এ Fundamental Analysis score, valuation, financial ratio বা fundamental recommendation module তৈরি করা হবে না।  
**Reactivation conditions:** ব্যবহারকারী scope change চাইবেন; নতুন requirements, data sources, validation এবং Applied Rule Book update অনুমোদিত হবে।  
**Cross-reference:** Applied Rule AR-009.

### RR-002 — Holdings / Portfolio / Watchlist Management
**Status:** EXCLUDED  
**Decision:** Holdings, Portfolio এবং Watchlist Management module বর্তমান scope থেকে বাদ।  
**Reason:** ব্যবহারকারীর স্পষ্ট project scope decision।  
**Current handling:** User holdings, portfolio tracking, position management বা watchlist management feature যোগ করা হবে না।  
**Reactivation conditions:** ব্যবহারকারী scope change চাইবেন; feature boundary, data/privacy requirements ও implementation plan অনুমোদন করবেন।  
**Cross-reference:** Applied Rule AR-010.

### RR-003 — Automatic live order placement / auto-trading
**Status:** DEFERRED / NOT AUTHORIZED  
**Decision:** Live broker order placement বা auto-trading অনুমোদিত নয়।  
**Reason:** বর্তমান project scope analysis, backtesting ও explainable signal classification-এ সীমাবদ্ধ; order execution-এর জন্য আলাদা authorization ও safeguards প্রয়োজন।  
**Current handling:** Engine কোনো live order submit করবে না।  
**Reactivation conditions:** আলাদা user approval; broker/API permission; authentication/security design; order preview ও confirmation; position/risk limits; kill switch; error handling; immutable audit; paper-trading ও staged validation।  
**Cross-reference:** Applied Rule AR-011.

### RR-004 — Episode 19 থেকে অনুমানভিত্তিক Trailing Stop Loss algorithm
**Status:** REJECTED AS AN EPISODE-19 DERIVATION  
**Decision:** Episode 19-এর বক্তব্য থেকে complete trailing-stop algorithm বানানো বা দাবি করা যাবে না।  
**Reason:** Episode 19 complete algorithm, trigger, step size বা exit timeframe নির্দিষ্ট করে না।  
**Current handling:** Episode 19-এর নামে কোনো trailing-stop production rule থাকবে না।  
**Reactivation conditions:** আলাদা নির্ভরযোগ্য source/research; exact deterministic rule; DSE backtest; risk/exit impact review; user approval। নতুন rule-টি Episode 19-এর rule বলে উপস্থাপন করা যাবে না।  
**Cross-reference:** Applied Rule AR-012.

### RR-005 — Unapproved numerical thresholds
**Status:** DEFERRED  
**Decision:** অনির্ধারিত threshold অনুমান করে code/configuration-এ বসানো যাবে না।  
**Reason:** Threshold-গুলো DSE data, strategy logic ও risk outcome-এ বড় প্রভাব ফেলে; অনুমানভিত্তিক সংখ্যা false precision তৈরি করবে।  
**Current handling:** Minimum score, minimum R:R, risk limits, liquidity/spread thresholds, zone invalidation threshold, LOTL distance ও repeated-test penalty pending থাকবে।  
**Reactivation conditions:** প্রতিটি threshold-এর definition, unit, timeframe, calibration method, DSE validation, sensitivity analysis এবং user approval।  
**Cross-reference:** Applied Rule Book §3; Master Rulebook pending items.

### RR-006 — Research idea promoted directly to Production
**Status:** REJECTED  
**Decision:** কোনো episode-derived concept, indicator, pattern বা research note-কে test ও approval ছাড়া Production rule করা যাবে না।  
**Reason:** Research hypothesis এবং validated DSE rule এক নয়; overfitting ও look-ahead risk রয়েছে।  
**Current handling:** Research-only status বজায় থাকবে।  
**Reactivation conditions:** Reproducible specification, point-in-time DSE backtest, bias checks, out-of-sample review, impact report এবং user approval।  
**Cross-reference:** Applied Rule AR-008.

### RR-007 — Intraday analysis without verified intraday data
**Status:** DEFERRED  
**Decision:** Verified intraday source ও storage না থাকলে intraday structure/entry analysis চালু করা যাবে না।  
**Reason:** বর্তমান data policy Daily OHLCV-কেন্দ্রিক; intraday availability অনুমান করা যাবে না।  
**Current handling:** Intraday timeframe unavailable/insufficient দেখাতে হবে; fabricated বা interpolated candle নয়।  
**Reactivation conditions:** Reliable source, permitted data access, timestamp/timezone validation, storage design, missing-data policy ও user approval।  
**Cross-reference:** Applied Rule AR-006.

### RR-008 — RSI + Stochastic double scoring
**Status:** REJECTED  
**Decision:** RSI এবং Stochastic একসঙ্গে confirm করলেই দুইটি আলাদা point বা অতিরিক্ত point দেওয়া যাবে না।  
**Reason:** Double counting এবং approved 13-point ceiling/RSI cap অক্ষুণ্ণ রাখা।  
**Current handling:** Stochastic-এর আলাদা point নেই; RSI সর্বোচ্চ ১ point।  
**Reactivation conditions:** বর্তমান সিদ্ধান্ত পরিবর্তনের জন্য explicit user approval ও নতুন score allocation proposal লাগবে; ১৩-point maximum পরিবর্তনও আলাদা approval ছাড়া সম্ভব নয়।  
**Cross-reference:** Applied Rule AR-002 and AR-003.

## 3. Reconsideration / Rejection Review Procedure

কোনো Rejected/Excluded/Deferred entry পুনরায় বিবেচনার সময়:

1. সংশ্লিষ্ট RR-ID উল্লেখ করতে হবে।
2. কেন আগের সিদ্ধান্ত বদলানোর প্রয়োজন তা লিখতে হবে।
3. নতুন source, evidence বা user requirement যুক্ত করতে হবে।
4. Data, code, scoring, risk, bypass ও user-interface impact দেখাতে হবে।
5. প্রয়োজন হলে DSE backtest ও out-of-sample validation করতে হবে।
6. সিদ্ধান্ত হবে APPROVE / REJECT / DEFER / NEEDS_REVISION।
7. অনুমোদিত হলে নতুন বা সংশোধিত Applied Rule ID তৈরি/আপডেট করতে হবে।
8. এই বইয়ে আগের entry মুছে না দিয়ে status ও cross-reference update করতে হবে।
9. Git commit, version, approval date ও change summary লিখতে হবে।

**কোনো Rejected Rule শুধু এই বইয়ে থাকার কারণে পুনরায় active হবে না।**

## 4. Reconsideration Request Template

| Field | Required information |
|---|---|
| Request ID | Unique ID |
| RR-ID | যে entry পুনর্বিবেচনা হবে |
| Requested status | RECONSIDER / REACTIVATE |
| Reason | কেন পুনরায় বিবেচনা দরকার |
| New evidence | নতুন source/data/test |
| Proposed change | কী যোগ/পরিবর্তন হবে |
| Risk & dependency | সম্ভাব্য প্রভাব |
| Validation | Backtest/QA/impact |
| Decision | APPROVED / REJECTED / DEFERRED / NEEDS_REVISION |
| Approval & date | ব্যবহারকারীর অনুমোদন ও তারিখ |
| Applied Rule ID | অনুমোদিত হলে সংশ্লিষ্ট AR-ID |

## 5. Change History

| Version | Date | Change | Approval |
|---|---|---|---|
| 1.0 | 2026-12-24 | Initial register created from confirmed exclusions, non-authorizations and pending decisions | Existing user decisions recorded; reactivation requires new approval |

## 6. Related Documents

- [Applied Rule Book](APPLIED_RULE_BOOK.md) — currently active rules.
- [Master Rulebook](DSE_SMART_MONEY_MONITOR_RULEBOOK.md) — overall governance and technical framework.
- [Engine Rules & Bypass Policy](ENGINE_RULES_AND_BYPASS_POLICY.md) — detailed engine control framework.

**End of Rejected Rule Book — Version 1.0**
