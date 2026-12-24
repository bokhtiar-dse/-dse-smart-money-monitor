# DSE Smart Money Monitor — Rejected Rule Book

**Document ID:** DSE-SMC-RRB-001  
**Version:** 2.5  
**Status:** ACTIVE DISPOSITION REGISTER — rejected, excluded, deferred and retired items are recorded below  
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

**বর্তমান অবস্থা: ৭টি disposition entry নথিভুক্ত; এর মধ্যে ১টি RETIRED entry (BC-CHAR-RET-001)।**


### BC-PA-001 — Standalone Price-Action Base Criteria

| Field | Details |
|---|---|
| Entry ID | BC-PA-001 |
| Title | Standalone Price-Action Base Identification Criteria |
| Exact Decision | REJECTED for use as standalone Base Candle criteria |
| Proposal / Rule | Earlier review-sheet criteria A1–A3 and A5–A8, which attempted to identify Base using standalone price-action descriptions such as buyer/seller struggle, pause, slowdown or movement context. |
| Reason | User marked these criteria “bad” and chose a combined Price Action + Candle Structure approach instead. |
| Evidence / Source | User's Base Candle Criteria Review Sheet and subsequent clarification. |
| Current Handling | Do not use these rejected items as independent Base Candle identification criteria. This does not reject all Price Action context; it only rejects those standalone criteria in the reviewed form. |
| Reconsideration Conditions | Reconsider only if the user explicitly requests a revised formulation supported by specific source evidence. |
| User Decision & Date | Explicit rejection in the user's review response; recorded 2026-12-24. |
| Related Applied Rule | Base Candle Discovery Status Register, BC-01–BC-19 (Discussion only; not Approved). |


### BC-CHAR-RET-001 — BC-C04 Wick-to-Body Character (Retired)

| Field | Details |
|---|---|
| Entry ID | BC-CHAR-RET-001 |
| Title | Wick-to-Body Character Rule |
| Exact Decision | RETIRED — user instructed deletion from Applied Rule Book on 2026-12-24 |
| Proposal / Rule | “Wick-এর দৈর্ঘ্য Body-এর তুলনায় বেশি হবে।” (Former Approved Rule BC-C04) |
| Reason | User explicitly instructed: “delete”. No additional reason was supplied; no reason is inferred. |
| Current Handling | Removed from the Active Applied Rule Register. Preserve this entry only as an audit record; do not apply it in the Engine. BC-C05 remains separately Approved and Active. |
| Reconsideration Conditions | Only if the user explicitly requests reconsideration and approves a new exact wording. |
| User Decision & Date | Explicit deletion instruction; recorded 2026-12-24 |
| Related Applied Rule | BC-C05 (separate rule; unchanged) |



### BC-CHAR-EX-003 — BC-C02 Duplicate of BC-C05 (Excluded)

| Field | Details |
|---|---|
| Entry ID | BC-CHAR-EX-003 |
| Title | Revised Wick-Part Range Character Proposal |
| Exact Decision | EXCLUDED — user confirmed the duplicate relationship on 2026-12-24 |
| Proposal / Rule | BC-C02 revised wording: “Base Candle-এর Wick Part-এর মোট Range (High–Low), Body-এর তুলনায় বড় হবে।” Wick Part means Upper Wick + Lower Wick. |
| Reason | The condition is equivalent in meaning to approved BC-C05: “Upper Wick ও Lower Wick-এর সম্মিলিত দৈর্ঘ্য Body-এর দৈর্ঘ্যের চেয়ে বেশি হবে।” Keeping both would duplicate the same condition. |
| Current Handling | Exclude BC-C02 as a separate criterion. BC-C05 remains the sole approved Wick-total character rule; no change is made to its wording or status. |
| Reconsideration Conditions | Only if the user later identifies a materially different measurement or condition and explicitly requests a new review. |
| User Decision & Date | User answered “yes” to excluding BC-C02 as a duplicate of BC-C05; recorded 2026-12-24. |
| Related Applied Rule | BC-C05 |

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
| 2.1 | User-এর Base Candle review-এ প্রত্যাখ্যাত standalone Price-Action criteria A1–A3 ও A5–A8, BC-PA-001 হিসেবে কারণ ও পুনর্বিবেচনার শর্তসহ নথিভুক্ত। |
| 2.2 | EC-06 Option B ও D ব্যবহারকারীর A ও C নির্বাচনে নির্বাচিত হয়নি; ভুলভাবে REJECTED দাবি না করে DEFERRED / NOT SELECTED হিসেবে কারণ ও reconsideration condition-সহ নথিভুক্ত। |
| 2.4 | ব্যবহারকারীর নির্দেশে পূর্বে Approved BC-C04 Applied Rule Book থেকে RETIRED; audit record BC-CHAR-RET-001 হিসেবে যোগ করা হয়েছে। |
| 2.5 | ব্যবহারকারী BC-C02-কে BC-C05-এর duplicate হিসেবে EXCLUDED করেছেন; BC-CHAR-EX-003 যোগ করা হয়েছে।

## 7. Related Documents

- [Applied Rule Book](APPLIED_RULE_BOOK.md)
- [Master Rulebook](DSE_SMART_MONEY_MONITOR_RULEBOOK.md)
- [Engine Rules & Bypass Policy](ENGINE_RULES_AND_BYPASS_POLICY.md)




### EC06-UNSEL-001 — Leg-out Larger Than Leg-in Criterion (Not Selected)

| Field | Details |
|---|---|
| Entry ID | EC06-UNSEL-001 |
| Title | Leg-out Must Be Larger Than Leg-in |
| Exact Decision | DEFERRED — NOT SELECTED in the user's EC-06 selection on 2026-12-24 |
| Proposal / Rule | EC-06 Option B: Leg-out should be larger than Leg-in. |
| Reason | User selected only A and C for EC-06. Option B was not selected and must not be treated as an accepted criterion. |
| Evidence / Source | Episode 3, 45:13–45:55 gives a comparative teaching/example but no defined measurement method. |
| Current Handling | Do not include as a selected EC-06 criterion or operational rule. This disposition does not assert that the source teaching is false. |
| Reconsideration Conditions | Revisit only if the user requests it or later source review establishes a clear, measurable comparison. |
| User Decision & Date | Not selected in EC-06 response; recorded 2026-12-24. |
| Related Applied Rule | EC-06 Progress Update — selected criteria A and C only. |

### EC06-UNSEL-002 — Small Leg-out / Poor Zone Distinction (Not Selected)

| Field | Details |
|---|---|
| Entry ID | EC06-UNSEL-002 |
| Title | Small Leg-out May Be Exciting but Produce a Poor Zone |
| Exact Decision | DEFERRED — NOT SELECTED in the user's EC-06 selection on 2026-12-24 |
| Proposal / Rule | EC-06 Option D: A small Leg-out may still qualify as an Exciting Candle, while the resulting Zone may be Poor. |
| Reason | User selected only A and C for EC-06. Option D was not selected and must not be treated as an accepted criterion. |
| Evidence / Source | Episode 3, 2:08:06 onward contains this source teaching. |
| Current Handling | Do not include as a selected EC-06 criterion or operational rule. The source observation may remain available as evidence when distinguishing Exciting Candle qualification from Zone quality, if the user later asks to revisit it. |
| Reconsideration Conditions | Revisit only if the user requests it or if the distinction is needed to resolve a direct conflict in the proposed rule. |
| User Decision & Date | Not selected in EC-06 response; recorded 2026-12-24. |
| Related Applied Rule | EC-06 Progress Update — selected criteria A and C only. |


### BC-CHAR-EX-001 — BC-C03 Duplicate of BC-C05 (Excluded)

| Field | Details |
|---|---|
| Entry ID | BC-CHAR-EX-001 |
| Title | Duplicate Wick-Length Character Proposal |
| Exact Decision | EXCLUDED — user instructed “bad daw” on 2026-12-24 |
| Proposal / Rule | BC-C03 revised wording: “Wick-এর মোট দৈর্ঘ্য Body-এর দৈর্ঘ্যের চেয়ে বেশি হবে।” |
| Reason | This wording duplicates the already approved BC-C05: “Upper Wick ও Lower Wick-এর সম্মিলিত দৈর্ঘ্য Body-এর দৈর্ঘ্যের চেয়ে বেশি হবে।” |
| Current Handling | Remove BC-C03 from the active character review list. Retain this disposition record for audit history. BC-C05 remains the approved rule. |
| Reconsideration Conditions | Only if the user explicitly requests a distinct, non-duplicative Wick character. |
| User Decision & Date | Explicit instruction to remove; recorded 2026-12-24 |
| Related Applied Rule | BC-C05 |

### BC-CHAR-EX-002 — BC-C06 Combined Character Proposal (Excluded)

| Field | Details |
|---|---|
| Entry ID | BC-CHAR-EX-002 |
| Title | Combined Small Body and Total Wick Character Proposal |
| Exact Decision | EXCLUDED — user instructed “bad daw” on 2026-12-24 |
| Proposal / Rule | BC-C06 revised wording: “Body ছোট হবে এবং দুই Wick-এর সম্মিলিত দৈর্ঘ্য Body-এর চেয়ে বেশি হবে।” |
| Reason | This is a combined restatement of the already approved BC-C01 (Small Body) and BC-C05 (Combined Upper and Lower Wick length). It is not retained as a separate character rule. |
| Current Handling | Remove BC-C06 from the active character review list. Retain this disposition record for audit history. BC-C01 and BC-C05 remain independently approved. |
| Reconsideration Conditions | Only if the user explicitly requests a distinct combined rule with a separate purpose and effect. |
| User Decision & Date | Explicit instruction to remove; recorded 2026-12-24 |
| Related Applied Rules | BC-C01, BC-C05 |

| 2.3 | BC-C03 and BC-C06 excluded from the active character review list at the user's instruction because they duplicate BC-C05 or combine already approved rules; dispositions recorded as EXCLUDED. |

**End of Rejected Rule Book — Version 2.4**
