# DSE Smart Money Monitor — Applied Rule Book

**Document ID:** DSE-SMC-ARB-001  
**Version:** 1.0  
**Status:** ACTIVE — confirmed project decisions only  
**Prepared:** 2026-12-24  
**Purpose:** এই নথিতে কেবল ব্যবহারকারীর দ্বারা নিশ্চিত/অনুমোদিত এবং বর্তমানে প্রকল্পে প্রযোজ্য সিদ্ধান্ত ও নিয়ম রাখা হবে। নতুন নিয়ম, পরিবর্তন, ব্যতিক্রম এবং কার্যকর হওয়ার তারিখ এখানে version history-সহ নথিভুক্ত হবে।

> **গুরুত্বপূর্ণ নীতি:** কোনো Research ধারণা, Draft proposal বা অনির্ধারিত numerical threshold এই বইয়ে Applied Rule হিসেবে ঢোকানো যাবে না। প্রতিটি নিয়মের status ও approval record থাকতে হবে। কোনো Applied Rule পরিবর্তন হলে পুরোনো wording মুছে ফেলা যাবে না; Change History-তে সংরক্ষণ করতে হবে।

---

## 1. Rule status ও ব্যবহারের নিয়ম

| Status | অর্থ |
|---|---|
| ACTIVE | ব্যবহারকারীর অনুমোদিত এবং বর্তমানে প্রযোজ্য |
| AMENDED | পূর্বের নিয়ম পরিবর্তন করে নতুন wording কার্যকর |
| SUSPENDED | সাময়িকভাবে প্রয়োগ বন্ধ; কারণ ও পুনর্বিবেচনার তারিখ লিখতে হবে |
| RETIRED | আর প্রয়োগ হবে না; প্রয়োজন হলে Rejected Rule Book-এ cross-reference থাকবে |

- প্রতিটি নিয়মের unique Rule ID থাকবে।
- প্রতিটি নিয়মে scope, exact wording, rationale/source, effective version/date, approval status এবং impact লিখতে হবে।
- Rule ID পুনরায় ব্যবহার করা যাবে না।
- একই বিষয় নিয়ে Applied ও Rejected বইয়ে conflicting active rule রাখা যাবে না।
- কোনো পরিবর্তন সরাসরি code-এ প্রয়োগের আগে সংশ্লিষ্ট rulebook update ও approval record করতে হবে।
- অস্পষ্ট বা অসম্পূর্ণ নিয়মকে ACTIVE হিসেবে ধরা যাবে না।

## 2. বর্তমানে কার্যকর Project Rules

### AR-001 — Technical Points maximum
**Status:** ACTIVE  
**Rule:** Technical Points Engine-এর সর্বোচ্চ স্কোর ১৩। নতুন category বা ১৩-এর বেশি maximum user approval ছাড়া যোগ করা যাবে না।  
**Rationale:** ব্যবহারকারীর নির্ধারিত score ceiling।  
**Effective:** 2026-12-24

### AR-002 — Technical Points category allocation
**Status:** ACTIVE  
**Rule:** Score allocation হবে:

| Category | Score |
|---|---:|
| Strength | 0–2 |
| Base Candle | 0–2 |
| Freshness | 0–3 |
| MLTFA | 0–1 |
| EMA 20 | 0–1 |
| RSI | 0–1 |
| Sector Support | 0–1 |
| Origin | 0–1 |
| Trend | 0–1 |
| **Maximum** | **13** |

প্রতিটি category তার নির্ধারিত maximum অতিক্রম করতে পারবে না।  
**Rationale:** ব্যবহারকারীর চূড়ান্তভাবে নির্ধারিত ১৩-point structure।  
**Effective:** 2026-12-24

### AR-003 — Stochastic-এর আলাদা point নেই
**Status:** ACTIVE  
**Rule:** Stochastic-এর জন্য আলাদা Technical Point থাকবে না। RSI ও Stochastic একসঙ্গে confirm করলেও অতিরিক্ত বা দ্বিতীয় point তৈরি হবে না।  
**Rationale:** Double counting ও score inflation প্রতিরোধ।  
**Effective:** 2026-12-24

### AR-004 — Complete SMC Market Structure scope
**Status:** ACTIVE — scope requirement  
**Rule:** Market Structure Analysis-এর কাঙ্ক্ষিত scope-এ BOS, CHoCH, MSS, Internal/External Structure, Protected High/Low, HH/HL/LH/LL, Swing Points এবং Multi-Timeframe Analysis থাকবে।  
**Boundary:** এই scope approval প্রতিটি detection threshold বা algorithm স্বয়ংক্রিয়ভাবে অনুমোদন করে না। সুনির্দিষ্ট measurable logic আলাদা specification ও validation-এর মাধ্যমে অনুমোদিত হবে।  
**Effective:** 2026-12-24

### AR-005 — News Intelligence scope
**Status:** ACTIVE — scope requirement  
**Rule:** News Intelligence-এর scope-এ DSE disclosures/PSI, dividends, AGM, quarterly results, sector/news coverage, sentiment, সম্ভাব্য positive/negative impact, event calendar এবং সতর্ক price-impact assessment থাকবে।  
**Boundary:** Source, timestamp, uncertainty ও evidence দেখাতে হবে। News sentiment-কে নিশ্চিত price prediction হিসেবে দেখানো যাবে না। Feed unavailable হলে সেটি স্পষ্টভাবে unavailable দেখাতে হবে।  
**Effective:** 2026-12-24

### AR-006 — Daily OHLCV data assumption
**Status:** ACTIVE  
**Rule:** বর্তমান project storage policy Daily OHLCV-কেন্দ্রিক। Intraday data সংরক্ষিত বা উপলব্ধ আছে বলে ধরে নেওয়া যাবে না। কোনো timeframe-এর প্রয়োজনীয় source data না থাকলে সেই timeframe analysis unavailable/insufficient হিসেবে চিহ্নিত হবে।  
**Effective:** 2026-12-24

### AR-007 — Raw transcript preservation
**Status:** ACTIVE  
**Rule:** Hindi raw video transcript DOCX হলো immutable source record। Raw transcript overwrite, edit বা replace করা যাবে না। Translation, Technical Points Research ও Trading Strategy Research আলাদা derived documents হিসেবে তৈরি হবে।  
**Effective:** 2026-12-24

### AR-008 — Research বনাম Production separation
**Status:** ACTIVE  
**Rule:** Episode research, interpretation বা hypothesis সরাসরি Production Engine rule নয়। DSE data-তে test, result review এবং user approval ছাড়া কোনো research concept production scoring, block বা execution logic-এ প্রয়োগ করা যাবে না।  
**Effective:** 2026-12-24

### AR-009 — Fundamental Analysis excluded
**Status:** ACTIVE — excluded from project scope  
**Rule:** Fundamental Analysis module বর্তমান DSE Smart Money Monitor scope-এর অংশ নয়।  
**Reactivation:** অন্তর্ভুক্ত করতে হলে Rejected Rule Book-এর সংশ্লিষ্ট entry পুনর্বিবেচনা করে user approval নিতে হবে।  
**Effective:** 2026-12-24

### AR-010 — Holdings / Portfolio / Watchlist Management excluded
**Status:** ACTIVE — excluded from project scope  
**Rule:** Holdings, Portfolio এবং Watchlist Management module বর্তমান project scope-এর অংশ নয়।  
**Reactivation:** অন্তর্ভুক্ত করতে হলে Rejected Rule Book-এর সংশ্লিষ্ট entry পুনর্বিবেচনা করে user approval নিতে হবে।  
**Effective:** 2026-12-24

### AR-011 — No automatic live order execution
**Status:** ACTIVE — authorization boundary  
**Rule:** বর্তমান project decisions live order placement বা auto-trading অনুমোদন করে না। Engine-এর analysis বা signal classification-কে broker order execution permission হিসেবে ধরা যাবে না।  
**Reactivation:** ভবিষ্যতে বিবেচনা করতে হলে আলাদা risk, security, broker integration, user confirmation ও audit specification এবং explicit approval লাগবে।  
**Effective:** 2026-12-24

### AR-012 — No invented Episode 19 trailing-stop algorithm
**Status:** ACTIVE — source limitation  
**Rule:** Episode 19 থেকে complete Trailing Stop Loss algorithm অনুমান করে তৈরি করা যাবে না। অন্য নির্ভরযোগ্য source/research, measurable specification, DSE validation ও user approval ছাড়া trailing-stop rule production-এ যোগ করা যাবে না।  
**Effective:** 2026-12-24

---

## 3. Pending / Not Yet Applied

নিচের বিষয়গুলো এখনো ACTIVE rule নয়। এগুলো আলাদা specification, পরীক্ষা ও অনুমোদন না পাওয়া পর্যন্ত production code-এ hard-code করা যাবে না।

- ১৩-point score-এর প্রতিটি subcategory-র precise measurable rubric;
- WATCH / QUALIFIED status-এর minimum score;
- Minimum reward-to-risk;
- Per-trade ও aggregate risk limits;
- Liquidity, volume ও spread thresholds;
- Zone invalidation-এর exact wick/close/structure definition;
- HTF opposing-zone distance/strength threshold;
- LOTL nearby-distance threshold ও merge criteria;
- Repeated-test penalty;
- Counter-trend strategy eligibility;
- Trailing Stop Loss algorithm;
- Manual override ও conditional bypass-এর production authority;
- Intraday analysis, যতক্ষণ না validated intraday data source/storage অনুমোদিত হয়।

## 4. Rule Change Request Template

নতুন rule বা পরিবর্তনের প্রস্তাব এলে নিচের তথ্য পূরণ করতে হবে:

| Field | Required information |
|---|---|
| Change Request ID | Unique ID |
| Related Rule ID | Existing rule, if any |
| Change type | ADD / AMEND / SUSPEND / RETIRE |
| Current wording | বর্তমান নিয়ম |
| Proposed wording | নতুন নিয়ম |
| Reason | কেন পরিবর্তন দরকার |
| Source / evidence | Episode, document, DSE data বা test |
| Backtest / impact | ফলাফল, সীমাবদ্ধতা, side effects |
| Risk / bypass impact | Hard Block, warning, score বা execution-এ প্রভাব |
| Decision | APPROVED / REJECTED / NEEDS_REVISION / DEFERRED |
| Approval & date | ব্যবহারকারীর সিদ্ধান্ত ও তারিখ |
| Effective version | কোন version থেকে কার্যকর |

## 5. Change History

| Version | Date | Change | Approval |
|---|---|---|---|
| 1.0 | 2026-12-24 | Initial active-rule register created from previously confirmed project decisions | Existing user decisions recorded; new proposals still require approval |

## 6. Related Documents

- [Master Rulebook](DSE_SMART_MONEY_MONITOR_RULEBOOK.md) — overall governance and technical framework.
- [Engine Rules & Bypass Policy](ENGINE_RULES_AND_BYPASS_POLICY.md) — detailed proposed engine controls; draft approval status must be respected.
- [Rejected Rule Book](REJECTED_RULE_BOOK.md) — excluded, rejected, retired or deferred rules and reactivation conditions.

**End of Applied Rule Book — Version 1.0**
