# DSE Smart Money Monitor — Rejected Rule Book

**Document ID:** DSE-SMC-RRB-001  
**Version:** 2.0  
**Status:** EMPTY REGISTER — awaiting newly discussed decisions  
**Purpose:** ব্যবহারকারী স্পষ্টভাবে প্রত্যাখ্যান, বাদ বা স্থগিত করার সিদ্ধান্ত দিলে কেবল সেই সিদ্ধান্তগুলো কারণ ও review condition-সহ এখানে রাখা হবে।

> **নতুন Rule Governance:** প্রতিটি বিষয় একবারে একটি করে আলোচনা হবে। ব্যবহারকারীর স্পষ্ট সিদ্ধান্ত ছাড়া কোনো প্রস্তাব Rejected Rule Book-এ যোগ করা যাবে না। আগের সব Rejected Rule/Entry এই সংস্করণে বহাল নেই।

---

## 1. Disposition / Status Definitions

| Status | অর্থ |
|---|---|
| REJECTED | প্রস্তাব বিবেচনা করে গ্রহণ করা হয়নি |
| EXCLUDED | বর্তমান project scope থেকে বাদ |
| DEFERRED | ভবিষ্যৎ বিবেচনার জন্য স্থগিত |
| RETIRED | আগে কার্যকর ছিল, পরে বন্ধ করা হয়েছে |
| UNDER_REVIEW | পুনর্বিবেচনা চলছে; এখনো কার্যকর নয় |

## 2. Rejected / Excluded / Deferred Register

**বর্তমান অবস্থা: কোনো Rule/Entry নেই।**

ব্যবহারকারীর স্পষ্ট সিদ্ধান্তের পরেই এখানে entry যুক্ত হবে।

## 3. New Entry Template

| Field | Required information |
|---|---|
| Entry ID | Unique ID |
| Title | সংক্ষিপ্ত নাম |
| Exact Decision | REJECTED / EXCLUDED / DEFERRED / RETIRED |
| Proposal / Rule | কোন প্রস্তাব বা নিয়মের বিষয়ে সিদ্ধান্ত |
| Reason | সিদ্ধান্তের কারণ |
| Evidence / Source | প্রাসঙ্গিক তথ্য/উৎস |
| Current Handling | বর্তমানে কীভাবে পরিচালিত হবে |
| Reconsideration Conditions | কী হলে আবার বিবেচনা করা যাবে |
| User Decision & Date | ব্যবহারকারীর স্পষ্ট সিদ্ধান্ত ও তারিখ |
| Related Applied Rule | থাকলে সংশ্লিষ্ট Rule ID |

## 4. Reconsideration Procedure

1. সংশ্লিষ্ট Entry ID উল্লেখ করতে হবে।
2. পুনর্বিবেচনার কারণ ও নতুন evidence দিতে হবে।
3. সম্ভাব্য scope, data, scoring, risk ও implementation impact পর্যালোচনা করতে হবে।
4. ব্যবহারকারীর স্পষ্ট সিদ্ধান্ত নিতে হবে।
5. অনুমোদিত হলে Applied Rule Book-এ আলাদা অনুমোদিত Rule entry তৈরি করতে হবে।
6. সিদ্ধান্ত ও cross-reference নথিভুক্ত করতে হবে।

কোনো entry শুধু পুনর্বিবেচনার অনুরোধের কারণে স্বয়ংক্রিয়ভাবে ACTIVE হবে না।

## 5. Reconsideration Request Template

| Field | Required information |
|---|---|
| Request ID | Unique ID |
| Entry ID | যে entry পুনর্বিবেচনা হবে |
| Reason | কেন পুনর্বিবেচনা প্রয়োজন |
| New Evidence | নতুন source/data/test |
| Proposed Change | প্রস্তাবিত পরিবর্তন |
| Impact / Risk | সম্ভাব্য প্রভাব |
| User Decision | APPROVE / REJECT / DEFER / NEEDS_REVISION |
| Decision Date | সিদ্ধান্তের তারিখ |

## 6. Change History

| Version | Change |
|---|---|
| 2.0 | আগের সব Rejected Rule/Entry সরিয়ে register নতুন করে শুরু করা হয়েছে। |

## 7. Related Documents

- [Applied Rule Book](APPLIED_RULE_BOOK.md)
- [Master Rulebook](DSE_SMART_MONEY_MONITOR_RULEBOOK.md)
- [Engine Rules & Bypass Policy](ENGINE_RULES_AND_BYPASS_POLICY.md)

**End of Rejected Rule Book — Version 2.0**
