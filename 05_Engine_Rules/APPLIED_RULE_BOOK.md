# DSE Smart Money Monitor — Applied Rule Book

**Document ID:** DSE-SMC-ARB-001  
**Version:** 2.0  
**Status:** EMPTY REGISTER — awaiting newly discussed and explicitly approved rules  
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

### Current Discussion — Freshness / Demand Zone Test Definition

**Status:** SOURCE REVIEW COMPLETED — PROPOSED INTERPRETATION PENDING USER DECISION; NOT APPROVED.

**Raw sources reviewed in full:**
- Episode 3: `Hindi Demand & Supply in the Stock Market _ Demand & Supply Zone Marking _ Trading in the Zone _ Episode_3.docx`
  - 53:30–54:52: First Leg-out-এর পরে Price Proximal Line touch করে Demand Zone থেকে উপরে চলে গেলে zone Played Out / Tested; pending orders picked up; আর trade না করার নির্দেশ।
  - 54:10–56:56: Zone-এর ভেতরে প্রবেশ করলেই Tested নয়; Price zone-এর ভেতরে থাকলে Freshness বাতিল হয় না। Touch-এর পর zone থেকে বেরিয়ে গেলে Tested।
  - 56:56–57:36: শুধু touch নয়—Price zone-এ ঢুকে এখনো zone-এর ভেতরে থাকলে Tested নয়; zone থেকে বের হলে Tested।
  - 1:21:49–1:24:34: একই logic Supply Zone-এ বিপরীত দিকে প্রয়োগ; First Leg-out-এর পর পরবর্তী candle, এমনকি Second Leg-out candle-ও Proximal Line touch করে বিপরীত দিকে বের হলে Tested। সব Leg-out candle আলাদা করে নতুন করে গণনা নয়; First Leg-out-কে reference ধরা।
  - 1:42:10–1:42:51: First Leg-out-এর পর পরবর্তী Base বা Second Leg-out candle Proximal Line touch করে Price উপরে গেলে Demand Zone Tested।
  - 2:12:57–2:15:00: একই freshness logic পুনরায় নিশ্চিত; pending order কিছু বাকি থাকলেও zone আবার ব্যবহার নয়। Lightly Tested/Pending Zone ভবিষ্যতে বিবেচনার কথা বলা হয়েছে, কিন্তু বর্তমান নিয়মে তা বাদ রাখতে বলা হয়েছে।
- Episode 4: `Hindi Best way to mark Entry, Stoploss and Target _ Trading in the Zone _ Episode_ 4.docx`
  - 12:01–12:41: First Leg-out-এর পরে Proximal Line touch না হলে Demand/Supply zone Fresh।
  - 18:16–18:57: Proximal Line touch না হওয়া পর্যন্ত Fresh; touch করে বিপরীত দিকে ফিরে গেলে Tested।
  - 28:13–28:55: First Leg-out-এর পরে Proximal Line touch না হওয়াই Fresh থাকার ভিত্তি।
  - 2:00:30–2:03:13: Entry নেওয়ার জন্য স্বাভাবিকভাবে Zone-এ ঢোকা মাত্র Tested নয়; Entry হওয়ার পরে Price Zone থেকে উপরে সরে গেলে pending orders picked / zone played out—পুনরায় consider নয়।
  - 2:05:50–2:06:31: Price Proximal Line স্পর্শ করে Zone-এর ভেতরে থাকলে Tested নয়; Zone থেকে বের হলে Entry নেওয়া যাবে না।
  - 2:16:04–2:16:46: Entry পাওয়ার পর Price target-side-এ চলে গেলে আর Fresh setup হিসেবে পুনরায় consider নয়; Stop-loss hit হলে zone invalid।
  
**Source-based interpretation to present for user decision (not an approved rule):**
- Demand Zone: First Leg-out candle-এর পর থেকে পরবর্তী price action পর্যবেক্ষণ করতে হবে। Price Proximal Line touch করে Zone-এর ভেতরে থাকলে এখনো Completed Test নয়। Touch করার পর Price Zone থেকে উপরে বেরিয়ে গেলে একটি Completed Test হিসেবে গণ্য হবে।
- একবার Completed Test হলে Episode 3 অনুযায়ী অবশিষ্ট pending orders থাকার সম্ভাবনা সত্ত্বেও একই zone-এ পুনরায় trade নয়।
- Body-to-Wick marking-এর Proximal Line-ই এই freshness check-এর reference; zone marking method বদলালে আলাদা review দরকার।
- Episode 3-এর lightly-tested/pending-zone future possibility বর্তমান Primary Rule-এর অংশ নয়; আলাদা Optional/Conditional research item থাকবে।
- Episode 3/4-এর “Fresh zone only” trade-selection language এবং Episode 8-এর “Tested once = 1.5 Freshness score” একসঙ্গে কীভাবে Core 7/7 gate-এ কাজ করবে, তা আলাদা করে reconcile করতে হবে। কোনো অনুমান করে 1.5 score-কে trade-eligible ধরা যাবে না।

**Next pending user decision:** Demand Zone-এ First Leg-out-এর পর Proximal Line touch করে Price Zone থেকে উপরে বের হলে সেটিকে একটি Completed Test হিসেবে গণ্য করা হবে কি না?

## 2. Applied Rule Register

**বর্তমান অবস্থা: কোনো Rule/Entry নেই।**

নতুন Rule কেবল ব্যবহারকারীর স্পষ্ট অনুমোদনের পর এখানে যুক্ত হবে।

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

## 6. Related Documents

- [Rejected Rule Book](REJECTED_RULE_BOOK.md)
- [Master Rulebook](DSE_SMART_MONEY_MONITOR_RULEBOOK.md)
- [Engine Rules & Bypass Policy](ENGINE_RULES_AND_BYPASS_POLICY.md)

**End of Applied Rule Book — Version 2.0**
