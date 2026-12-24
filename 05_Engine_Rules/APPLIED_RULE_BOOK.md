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
