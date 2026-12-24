# DSE Smart Money Monitor — Applied Rule Book

**Document ID:** DSE-SMC-ARB-001  
**Version:** 2.0  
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

### Remaining Freshness Work

- Episode 8-এর Tested Once = 1.5 এবং Tested 2+ = 0 scoring-এর সঙ্গে Approved Completed Test definition reconcile করতে হবে।
- Episode 3/4-এর fresh-zone-only / one-time-use guidance এবং Core 7/7 mandatory gate-এর সামঞ্জস্য পর্যালোচনা করতে হবে।
- Supply Zone-এর বিপরীতমুখী Completed Test rule আলাদা করে প্রস্তাব ও অনুমোদন নিতে হবে; Demand approval স্বয়ংক্রিয়ভাবে Supply approval নয়।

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

## 6. Related Documents

- [Rejected Rule Book](REJECTED_RULE_BOOK.md)
- [Master Rulebook](DSE_SMART_MONEY_MONITOR_RULEBOOK.md)
- [Engine Rules & Bypass Policy](ENGINE_RULES_AND_BYPASS_POLICY.md)

**End of Applied Rule Book — Version 2.1**
