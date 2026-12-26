# DSE Smart Money Monitor — Applied Rule Book

**Document ID:** DSE-SMC-ARB-001  
**Version:** 5.3  
**Status:** ACTIVE REGISTER — explicitly approved Rules  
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



### Approved Base Candle — Single-Candle Pattern Classification Rules

**Status:** ACTIVE — explicitly approved by the user on 2026-12-25. These Rules classify single-candle anatomy/pattern shape only. They do not independently qualify a candle as a Base Candle, create a Zone, generate a signal, or add Technical Points.

#### BC-C09 — Doji Classification
| Field | Details |
|---|---|
| Rule ID | BC-C09 |
| Exact Rule | কোনো Candle-এর Open ও Close সমান বা প্রায় সমান হলে এবং Real Body অত্যন্ত ছোট বা প্রায় শূন্য হলে সেটিকে Doji হিসেবে শ্রেণিবদ্ধ করতে হবে। Upper ও Lower Wick-এর দৈর্ঘ্য ভিন্ন হতে পারে। |
| Scope | Base Candle single-candle pattern classification |
| Boundary | Doji নাম একা Base Candle eligibility, reversal বা trade signal নিশ্চিত করে না; কোনো numeric threshold এখনো নির্ধারিত নয়। |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — quantitative threshold and DSE validation pending |

#### BC-C10 — Spinning Top Classification
| Field | Details |
|---|---|
| Rule ID | BC-C10 |
| Exact Rule | কোনো Candle-এর Real Body তুলনামূলক ছোট এবং তার উপরে ও নিচে উভয় দিকে Wick থাকলে সেটিকে Spinning Top হিসেবে শ্রেণিবদ্ধ করতে হবে। |
| Scope | Base Candle single-candle pattern classification |
| Boundary | এটি BC-C01 ও BC-C05-এর সঙ্গে সম্পর্কিত; কোনো numeric body/wick ratio নির্ধারণ করে না এবং একা Base Candle eligibility নিশ্চিত করে না। |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — quantitative threshold and DSE validation pending |

#### BC-C11 — Hammer Classification
| Field | Details |
|---|---|
| Rule ID | BC-C11 |
| Exact Rule | কোনো Candle-এর Real Body range-এর উপরের দিকে অবস্থান করলে, Lower Wick দীর্ঘ হলে এবং Upper Wick ছোট বা অনুপস্থিত হলে সেটিকে Hammer হিসেবে শ্রেণিবদ্ধ করতে হবে। |
| Scope | Base Candle single-candle pattern classification |
| Boundary | প্রচলিত reversal interpretation-এর জন্য পূর্ববর্তী downtrend/context বিবেচ্য; শুধু আকৃতি Base Candle বা reversal নিশ্চিত করে না। |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — quantitative threshold and DSE validation pending |

#### BC-C12 — Inverted Hammer Classification
| Field | Details |
|---|---|
| Rule ID | BC-C12 |
| Exact Rule | কোনো Candle-এর Real Body range-এর নিচের দিকে অবস্থান করলে, Upper Wick দীর্ঘ হলে এবং Lower Wick ছোট বা অনুপস্থিত হলে সেটিকে Inverted Hammer হিসেবে শ্রেণিবদ্ধ করতে হবে। |
| Scope | Base Candle single-candle pattern classification |
| Boundary | প্রচলিত reversal interpretation-এর জন্য পূর্ববর্তী downtrend/context বিবেচ্য; শুধু আকৃতি Base Candle বা reversal নিশ্চিত করে না। |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — quantitative threshold and DSE validation pending |

#### BC-C13 — Shooting Star Classification
| Field | Details |
|---|---|
| Rule ID | BC-C13 |
| Exact Rule | কোনো Candle-এর Real Body range-এর নিচের দিকে অবস্থান করলে, Upper Wick দীর্ঘ হলে এবং Lower Wick ছোট বা অনুপস্থিত হলে সেটিকে Shooting Star হিসেবে শ্রেণিবদ্ধ করতে হবে, যখন এটি পূর্ববর্তী uptrend/context-এর পরে গঠিত হয়। |
| Scope | Base Candle single-candle pattern classification |
| Boundary | Hammer-family-এর বিপরীত market context-এ এই নাম ব্যবহৃত হয়; শুধু আকৃতি Base Candle বা reversal নিশ্চিত করে না। |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — quantitative threshold and DSE validation pending |

**Application boundaries**
1. BC-C09–BC-C13 হলো Single-Candle Pattern Classification Rules; এগুলো BC-C01, BC-C05 ও BC-C08-কে প্রতিস্থাপন বা বাতিল করে না।
2. Doji ও Spinning Top-এর small-body বৈশিষ্ট্য বিদ্যমান BC-C01/BC-C05-এর সঙ্গে overlap করতে পারে; এগুলোকে আলাদা Technical Point হিসেবে গণনা করা যাবে না।
3. Hammer, Inverted Hammer ও Shooting Star-এর wick asymmetry ও trend-context classification আলাদা করে বিবেচনা করতে হবে।
4. কোনো numeric body, wick, range বা ratio threshold এই Rules দ্বারা নির্ধারিত হয়নি; পরিমাপ ও DSE OHLCV validation বাকি।
5. Pattern label একা Base Candle eligibility, Zone creation, Entry Signal বা Trade Qualification নিশ্চিত করে না।
6. Marubozu বাদ দেওয়া হয়েছে; এটি BC-C01 Small Body-এর সঙ্গে সাধারণত অসামঞ্জস্যপূর্ণ। Engulfing বাদ দেওয়া হয়েছে, কারণ এটি two-candle pattern।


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


### Additional Approved Base Candle Operational Rules

#### BC-C14 — Candle Close Confirmation

| Field | Details |
|---|---|
| Rule ID | BC-C14 |
| Exact Rule | কোনো Candle সম্পূর্ণ Close হওয়ার আগে সেটিকে চূড়ান্তভাবে Confirmed Base Candle হিসেবে গণ্য করা যাবে না। |
| Scope | Base Candle confirmation |
| Boundary | এটি Candle Close-এর আগে চলমান অবস্থায় Base Candle হিসেবে final classification আটকায়; অন্য কোনো Base Candle criterion পরিবর্তন করে না। |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — implementation pending overall rulebook completion |

#### BC-C15 — Lower Timeframe Base Candle Search

| Field | Details |
|---|---|
| Rule ID | BC-C15 |
| Exact Rule | বর্তমান Timeframe-এ Base Candle শনাক্ত করা না গেলে, Base Candle খুঁজতে Lower Timeframe পরীক্ষা করতে হবে। |
| Scope | Base Candle discovery / timeframe fallback |
| Boundary | কতগুলো Lower Timeframe বা সর্বনিম্ন কোন Timeframe পর্যন্ত অনুসন্ধান চলবে, তা এখনো নির্ধারিত নয়; এই Rule কোনো নির্দিষ্ট search depth অনুমোদন করে না। |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — search-depth specification and validation pending |

#### BC-C16 — Zone Boundary Based on Base Candle

| Field | Details |
|---|---|
| Rule ID | BC-C16 |
| Exact Rule | Zone Boundary নির্ধারণ Base Candle-এর অবস্থান ও গঠনের ভিত্তিতে করতে হবে। |
| Scope | Base Candle → Zone Boundary determination |
| Boundary | Demand ও Supply Zone-এর সুনির্দিষ্ট Proximal / Distal Boundary calculation সংশ্লিষ্ট Zone Rules-এ নির্ধারিত হবে; এই Rule নিজে কোনো নতুন boundary formula নির্ধারণ করে না। |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — alignment with Demand/Supply Zone marking rules required |

**Additional application boundaries**
1. BC-C14–BC-C16 নতুন Technical Points তৈরি করে না এবং বিদ্যমান scoring বা Core 7/7 qualification পরিবর্তন করে না।
2. BC-C15-এ Lower Timeframe search বাধ্যতামূলক; search depth এখনো Research Question।
3. BC-C16 Base Candle-ভিত্তিক Zone Boundary নীতি নিশ্চিত করে; এটি Base Candle Group Boundary-এর আলাদা Highest Body / Lowest Wick rule অনুমোদন করে না।
4. Alternative Marking when no Base Candle is found even on lower timeframes is not included here; its conditions and meaning remain under research.


#### BC-C17 — Adjacent Base Candle Price-Envelope Exception

| Field | Details |
|---|---|
| Rule ID | BC-C17 |
| Exact Rule | আশপাশের শনাক্তকৃত Base Candle-গুলোর সর্বোচ্চ High এবং সর্বনিম্ন Low দিয়ে গঠিত Price Envelope-এর মধ্যে কোনো Adjacent Candle-এর সম্পূর্ণ High-Low Range অবস্থান করলে, Combined Wick Body-এর সমান বা ছোট হলেও সেই Candle-কে Base Candle হিসেবে গণ্য করতে হবে। |
| Scope | Adjacent Base Candle identification within an existing Base Candle structure |
| Boundary | Adjacent Candle-এর Low অবশ্যই Envelope-এর সর্বনিম্ন Low-এর সমান বা বেশি এবং High অবশ্যই Envelope-এর সর্বোচ্চ High-এর সমান বা কম হতে হবে। এই বিশেষ ক্ষেত্রে BC-C05-এর Combined Wick > Body শর্ত প্রযোজ্য হবে না। এটি BC-C05-এর সাধারণ প্রয়োগ বাতিল করে না; শুধু এই নির্দিষ্ট Adjacent Candle exception-এ override করবে। Envelope-এর বাইরে High বা Low থাকলে এই Rule-এর অধীনে Candle-টি Base হিসেবে গণ্য হবে না। |
| Rationale | User-confirmed BC-RQ-22 price-envelope interpretation; surrounding Base Candles-এর একই price area-তে থাকা adjacent candle-কে Base হিসেবে অন্তর্ভুক্ত করা। |
| Approval | User explicitly instructed: “বিচার বিশএন্ড ব২২ যদি চূড়ান্ত হয়ে থাকে এড করে দাও ২১ নিয়ে আমরা কাজ করব” — BC-RQ-22 final decision approved for addition. |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — implementation pending overall rulebook completion; validation required |


### Exciting Candle Rule

#### EC-C01 — Exciting Candle Body-to-Range Ratio

| Field | Details |
|---|---|
| Rule ID | EC-C01 |
| Exact Rule | কোনো Candle-কে Exciting Candle হিসেবে শ্রেণিবদ্ধ করতে হলে তার Real Body-এর দৈর্ঘ্য (absolute Open–Close difference) মোট High–Low Range-এর ৫০%-এর বেশি হতে হবে। |
| Measurement | Real Body = \\( |Close - Open| \\); Total Range = High - Low; Exciting Candle শর্ত: Real Body / Total Range > 0.50। |
| Boundary | অনুপাত ঠিক ৫০% হলে বা ৫০%-এর কম হলে Candle এই Rule অনুযায়ী Exciting Candle নয়। এই Rule Explosive Candle-এর সংজ্ঞা বা Threshold নির্ধারণ করে না; Price Achievement, Leg-out Strength, Zone Strength বা Technical Points-এর কোনো অতিরিক্ত শর্তও তৈরি করে না। |
| Scope | Exciting Candle single-candle anatomical classification |
| Rationale / Source | Episode 4 এবং Episode 15; Episode 15 source timestamp: 58:13–59:35. Episode 4-এর একই Body-to-Range definition source review-তে পাওয়া গেছে। |
| Validation | DSE OHLCV candle classification and edge-case validation required before engine implementation; zero-range candle handling remains to be specified. |
| Approval | Explicitly approved by user |
| Approval Date | 2026-12-25 |
| Effective Version | 3.7 |
| Status | ACTIVE — approved rule; implementation pending overall rulebook completion |

**Application boundaries**
1. EC-C01 কেবল Exciting Candle-এর Body-to-Range গঠনগত শর্ত নির্ধারণ করে।
2. Exciting Candle হওয়া মানেই Explosive Candle হওয়া নয়।
3. Explosive Candle-এর কোনো fixed percentage, ATR multiplier বা minimum price expansion এই Rule দ্বারা নির্ধারিত হয়নি।
4. EC-C01 কোনো নতুন Technical Point, Strength score, Core 7/7 condition বা Trade Entry Signal তৈরি করে না।
5. Base Candle Rules BC-C01 ও BC-C05 স্বতন্ত্রভাবে কার্যকর থাকবে; EC-C01 সেগুলো পরিবর্তন করে না।


#### EC-C02 — Green and Red Exciting Candle Classification

| Field | Details |
|---|---|
| Rule ID | EC-C02 |
| Exact Rule | EC-C01 অনুযায়ী Exciting Candle হলে Close > Open হলে সেটিকে Green Exciting Candle এবং Close < Open হলে Red Exciting Candle হিসেবে শ্রেণিবদ্ধ করতে হবে। |
| Scope | Exciting Candle directional classification |
| Boundary | Close = Open হলে Candle-টি Green বা Red Exciting হিসেবে শ্রেণিবদ্ধ হবে না। এই Rule একা Zone Direction বা Trade Signal নির্ধারণ করে না। |
| Rationale / Source | Episode 2-এর Green/Red candle terminology; Episode 3-এর Demand-side Green Exciting reference. |
| Approval | Explicitly approved by user through Exciting Candle Rule Selection — Part 1 |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — implementation pending overall rulebook completion |

#### EC-C03 — Leg-in and Leg-out Exciting Character Expectation

| Field | Details |
|---|---|
| Rule ID | EC-C03 |
| Exact Rule | Standard Zone Structure মূল্যায়নের সময় Leg-in এবং Leg-out—উভয়ের Exciting Candle বৈশিষ্ট্য প্রত্যাশা করতে হবে। Exciting হওয়ার anatomical test EC-C01 অনুযায়ী নির্ধারিত হবে। |
| Scope | Standard Zone Structure / Leg-in and Leg-out quality assessment |
| Boundary | এটি Standard Zone Structure-এর expectation; কোনো candle EC-C01 পূরণ করলেই স্বয়ংক্রিয়ভাবে আলাদা Leg-in বা Leg-out হয়ে যায় না। Structural role আলাদাভাবে নির্ধারণ করতে হবে। |
| Rationale / Source | Course source synthesis; Episodes 3, 4 and consolidated course teaching. |
| Approval | Explicitly approved by user through Exciting Candle Rule Selection — Part 1 |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — structural interpretation and DSE validation required |

#### EC-C04 — Demand and Supply Leg-out Colour

| Field | Details |
|---|---|
| Rule ID | EC-C04 |
| Exact Rule | Demand Zone-এর Leg-out Green Exciting Candle হতে হবে এবং Supply Zone-এর Leg-out Red Exciting Candle হতে হবে। |
| Scope | Demand / Supply Leg-out directional candle classification |
| Boundary | Green/Red classification EC-C02 অনুযায়ী হবে। Gap-based invisible Leg-out এই Rule-এর আওতায় স্বয়ংক্রিয়ভাবে অন্তর্ভুক্ত নয়; Gap recognition আলাদা approved Gap Rule-এর অধীন হবে। |
| Rationale / Source | Episode 3 Demand-side Green Exciting reference; Supply-side Red Leg-out teaching and Episode 13 Supply context. |
| Approval | Explicitly approved by user through Exciting Candle Rule Selection — Part 1 |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — implementation pending overall rulebook completion |

#### EC-C05 — Price Achievement Assessment for Leg-out

| Field | Details |
|---|---|
| Rule ID | EC-C05 |
| Exact Rule | Zone-এর Leg-out Quality মূল্যায়নের সময় Base থেকে Leg-out-এর পরবর্তী Price Achievement অবশ্যই বিবেচনা করতে হবে। শুধু EC-C01-এর Body-to-Range শর্ত পূরণ করলেই Leg-out বা Zone শক্তিশালী বলে গণ্য হবে না। |
| Scope | Leg-out quality / Zone strength assessment |
| Boundary | Price Achievement-এর Numeric Threshold, measurement window এবং exact calculation এখনো নির্ধারিত নয়; এগুলো Research ও DSE OHLCV Backtesting-এর মাধ্যমে নির্ধারণ করতে হবে। এই Rule কোনো অজানা threshold অনুমান করে না এবং EC-C01-এর anatomical definition পরিবর্তন করে না। |
| Rationale / Source | Episode 3 (2:08:06 onward); Episode 9 (1:06:52–1:07:32); Episodes 3, 4 and 9 Price Achievement teaching. |
| Approval | Explicitly approved by user; user selected Policy A: Price Achievement is mandatory for assessment, with numeric threshold to be determined through research/backtesting |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — measurement specification and DSE validation pending |

#### EC-C06 — Exciting and Explosive are Separate Classifications

| Field | Details |
|---|---|
| Rule ID | EC-C06 |
| Exact Rule | Exciting Candle হলো EC-C01 অনুযায়ী নির্ধারিত anatomical classification। Explosive হলো তুলনামূলকভাবে অধিক forceful / বড় Price Movement-এর qualitative classification; তাই কোনো Candle Exciting হলেই সেটি স্বয়ংক্রিয়ভাবে Explosive হবে না। Explosive বিচার করার সময় Leg-out-এর Price Achievement বিবেচনা করতে হবে। |
| Scope | Exciting Candle anatomy vs. Explosive movement quality |
| Boundary | Explosive-এর fixed percentage, ATR multiplier, volume threshold বা numeric cutoff এখনো অনুমোদিত নয়। Sufficient Price Achievement এবং তার চেয়ে বড় Explosive Movement-এর measurable boundary Research ও Backtesting-এ নির্ধারণ করতে হবে। Anatomy এবং Price Achievement আলাদা থাকবে। |
| Rationale / Source | Episode 3 (19:27–20:09; 2:08:06 onward); Episode 15 (58:13–59:35); Episode 9 (1:06:52–1:07:32). |
| Approval | Explicitly approved by user through Exciting Candle Rule Selection — Part 1; user clarified that Anatomy and Price Achievement remain separate |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — qualitative distinction approved; numeric measurement pending |

#### EC-C07 — Anatomical Classification and Zone Structural Grouping are Separate

| Field | Details |
|---|---|
| Rule ID | EC-C07 |
| Exact Rule | কোনো Candle EC-C01 অনুযায়ী Exciting হলেও Zone Structure-এর Price Area / Base grouping context অনুযায়ী সেটি Base Area-এর অংশ হিসেবে group করা যেতে পারে। Candle-এর anatomical identity এবং Zone Structure-এ তার functional role আলাদাভাবে নির্ধারণ করতে হবে। |
| Scope | Candle anatomy vs. Zone structural grouping |
| Boundary | Structural grouping EC-C01-এর >50% anatomical threshold পরিবর্তন বা বাতিল করে না। কোনো >50% Body Candle-কে Base Area-তে group করার সিদ্ধান্ত surrounding price range, origin এবং meaningful separate expansion হয়েছে কি না—এসব structural context-এর ভিত্তিতে নিতে হবে; নতুন numeric threshold এই Rule নির্ধারণ করে না। |
| Rationale / Source | Episode 3 (1:53:35–1:54:27; 1:55:07 onward); Episode 4 (7:11 onward; 1:55:32–1:56:54). |
| Approval | Explicitly approved by user through Exciting Candle Rule Selection — Part 1 |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — structural grouping criteria require validation |

#### EC-C08 — Multiple Consecutive Exciting Candles

| Field | Details |
|---|---|
| Rule ID | EC-C08 |
| Exact Rule | একই ধারাবাহিক Candle Sequence-এ পরপর কমপক্ষে দুইটি EC-C01-qualified Exciting Candle থাকলে সেটিকে Multiple Consecutive Exciting Candles হিসেবে গণ্য করতে হবে। |
| Scope | Consecutive Exciting Candle sequence identification |
| Boundary | মাঝখানে একটি Non-Exciting Candle থাকলেও আগের ধারাবাহিকতা ভেঙে যাবে। এই Rule নিজে কোনো অতিরিক্ত Strength Point দেয় না; Strength scoring EC-C12-এর সীমার মধ্যে থাকবে। |
| Rationale / Source | Episode 12 (1:33:06–1:33:46) consecutive Green Exciting Candle example; Episodes 5, 12, 16 and 18 multiple-candle context. Minimum count and consecutive requirement explicitly selected by user. |
| Approval | Explicitly approved by user; minimum two and consecutive sequence explicitly confirmed |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — sequence identification and DSE validation required |

#### EC-C09 — Single Explosive Exciting Candle as a Potential Zone Leg-out

| Field | Details |
|---|---|
| Rule ID | EC-C09 |
| Exact Rule | একটি মাত্র Exciting Candle থাকলেও সেটি Explosive হলে সংশ্লিষ্ট structure-কে Zone হিসেবে বিবেচনা করা যেতে পারে। |
| Scope | Single-candle Leg-out / potential Zone consideration |
| Boundary | এটি সম্ভাব্য Zone হিসেবে বিবেচনার অনুমতি, স্বয়ংক্রিয় Zone confirmation নয়। অন্যান্য Zone Structure, Price Achievement এবং প্রযোজ্য qualification criteria পূরণ করতে হবে। Explosive-এর Numeric Threshold EC-C06 অনুযায়ী এখনো Research-এ রয়েছে। |
| Rationale / Source | Episode 12 (28:08–28:48) single Exciting Candle acceptability; Explosive quality distinction in Episodes 3 and 15; exact conditional wording explicitly supplied by user. |
| Approval | Explicitly approved by user through Single Exciting Candle decision A |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — Explosive measurement and Zone validation pending |

#### EC-C10 — Candle Close Confirmation for Exciting / Explosive Judgement

| Field | Details |
|---|---|
| Rule ID | EC-C10 |
| Exact Rule | কোনো Candle Exciting / Explosive হিসেবে Final Judgement করার আগে Candle সম্পূর্ণ Close হওয়া পর্যন্ত অপেক্ষা করতে হবে। |
| Scope | Final Exciting / Explosive candle classification |
| Boundary | Candle চলমান অবস্থায় provisional observation করা যেতে পারে, কিন্তু Close-এর আগে Final classification দেওয়া যাবে না। |
| Rationale / Source | Episode 11 (2:21:46–2:22:28). |
| Approval | Explicitly approved by user through Exciting Candle Rule Selection — Part 2 |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — implementation pending overall rulebook completion |

#### EC-C11 — Location and Execution Timeframe Context

| Field | Details |
|---|---|
| Rule ID | EC-C11 |
| Exact Rule | Location Timeframe এবং Execution Timeframe-এ Leg-out Quality expectation একইভাবে প্রয়োগ করা যাবে না। Location Timeframe-এর Zone-এ Normal / Non-Explosive Leg-out গ্রহণযোগ্য হতে পারে; Execution Timeframe-এ তুলনামূলক উচ্চ Quality প্রত্যাশা করতে হবে। |
| Scope | Multi-timeframe Zone quality assessment |
| Boundary | Location ও Execution Timeframe-এর নির্দিষ্ট Quality Threshold, timeframe pairing বা numeric criteria এই Rule নির্ধারণ করে না; এগুলো আলাদা Research ও validation-এর বিষয়। |
| Rationale / Source | Episode 7 (58:09–58:50). |
| Approval | Explicitly approved by user through Exciting Candle Rule Selection — Part 2 |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — operational criteria and timeframe validation pending |

#### EC-C12 — Exciting Leg-out Strength Score Interpretation

| Field | Details |
|---|---|
| Rule ID | EC-C12 |
| Exact Rule | Exciting Leg-out সম্পর্কিত Strength component-এর source teaching অনুযায়ী: (a) দুইটি Exciting Leg-out Candle = 2 points; (b) একটি Exciting Leg-out + qualifying Gap = 2 points; (c) একটি Exciting Leg-out without Gap = 1 point; (d) তিন বা চারটি Exciting Candle হলেও এই component-এর সর্বোচ্চ Score = 2 points। |
| Scope | Exciting Leg-out contribution to the existing Strength component (maximum 2 points) |
| Boundary | এই Rule Strength component-এর existing 0–2 সীমা বাড়ায় না, নতুন Optional Technical Point তৈরি করে না এবং Core 7/7 gate পরিবর্তন করে না। “Qualifying Gap” অবশ্যই আলাদাভাবে অনুমোদিত Gap Theory criteria পূরণ করবে; এই Rule Gap + Base recognition criteria নির্ধারণ করে না। একই structure-এ Gap ও Exciting Candle double-counting হবে কি না, তা Gap Theory consistency review-তে যাচাই করতে হবে। |
| Rationale / Source | Episode 8 (14:58–15:42; 18:00–18:29); Episode 18 (39:32) corroborating Gap + Exciting context. |
| Approval | Explicitly approved by user through Exciting Candle Rule Selection — Part 2 |
| Approval Date | 2026-12-25 |
| Effective Version | 3.8 |
| Status | ACTIVE — Gap eligibility, double-counting and source-to-engine mapping validation pending |

**Exciting Candle Rule application boundaries**
1. EC-C01 remains the sole anatomical Body-to-Range definition of an Exciting Candle; EC-C02 adds directional naming only.
2. EC-C03–EC-C04 define standard Zone expectations and Demand/Supply Leg-out colour; they do not make every Exciting Candle a separate Zone leg.
3. EC-C05 makes Price Achievement a mandatory part of Leg-out Quality assessment, but no numeric threshold or measurement formula is yet approved.
4. EC-C06 keeps Exciting anatomy separate from Explosive movement quality; no numeric Explosive threshold is approved.
5. EC-C07 permits anatomical Exciting classification and Base Area structural grouping to coexist without changing EC-C01.
6. EC-C08 requires at least two consecutive Exciting Candles; it does not create an additional score.
7. EC-C09 allows a single Explosive Exciting Candle to be considered as a potential Zone structure; it does not automatically confirm a Zone.
8. EC-C10 requires Candle Close before final judgement.
9. EC-C11 preserves different Location-Timeframe and Execution-Timeframe quality expectations; exact operational criteria remain under research.
10. EC-C12 caps the Exciting Leg-out Strength component at 2; Gap eligibility and double-counting must follow the separately approved Gap Theory rules.
11. Gap + Base / invisible Leg-out recognition is not added as a new rule in this update because the user directed that it be checked against the separate Gap Theory research first.
12. None of EC-C02–EC-C12 changes the Core 7/7 Trade Qualification gate, adds Optional Technical Points, creates an Entry Signal, or authorizes application coding.




### Demand Zone Identification Rules — User Approved

**Approval date:** 2026-12-25  
**Decision source:** Demand Zone Identification Rule Selection — Part 1  
**Approval:** User selected A for DZ01–DZ07. DZ07 is recorded as an approved direction, but its operational boundary remains incomplete and is therefore held in Research rather than activated as an executable Rule.

#### DZ-C01 — Demand Zone Formation Patterns
| Field | Details |
|---|---|
| Rule ID | DZ-C01 |
| Exact Rule | Demand Zone শনাক্তকরণের জন্য উভয় Formation Pattern বিবেচনা করতে হবে: (a) Drop–Base–Rally (DBR) — Reversal pattern; এবং (b) Rally–Base–Rally (RBR) — Continuation pattern। |
| Scope | Demand Zone structural pattern identification |
| Source | Episode 3 — DBR / RBR source teaching; source transcript review |
| Boundary | Pattern name alone does not confirm Zone quality, Freshness, Strength, or Trade Qualification. Leg-in, Base and Leg-out requirements remain applicable. |
| Approval | Explicitly approved by user — Selection Part 1, Item 1 (A) |
| Status | ACTIVE — source/episode validation and implementation pending |

#### DZ-C02 — Minimum Demand Zone Structure
| Field | Details |
|---|---|
| Rule ID | DZ-C02 |
| Exact Rule | একটি Demand Zone-এর ন্যূনতম Structure-এ অন্তত একটি Leg-in, একটি Base এবং একটি Leg-out থাকতে হবে। |
| Scope | Demand Zone minimum structural components |
| Source | Episode 3 — 15:54–16:34 |
| Boundary | এটি minimum structural requirement; একাধিক Base বা Leg-out-এর সম্ভাবনা বাতিল করে না। Single Explosive Exciting Candle-এর সম্ভাব্য Zone treatment EC-C09 অনুযায়ী আলাদাভাবে প্রযোজ্য। |
| Approval | Explicitly approved by user — Selection Part 1, Item 2 (A) |
| Status | ACTIVE — implementation and edge-case validation pending |

#### DZ-C03 — Demand Zone Directional Search
| Field | Details |
|---|---|
| Rule ID | DZ-C03 |
| Exact Rule | Demand Zone খোঁজার সময় Current Market Price (CMP)-কে reference ধরে Chart-এ বাম দিকে (Look Left) এবং নিচের দিকে (Look Down) অনুসন্ধান করতে হবে; সম্ভাব্য Green Exciting / Explosive upward price movement-এর origin ও structure পরীক্ষা করতে হবে। |
| Scope | Chart-based Demand Zone discovery workflow |
| Source | Episode 3 — 33:59–34:40; Episode 4 — 3:01–3:42 and 21:05–22:29 |
| Boundary | এটি discovery direction, Zone confirmation বা trade selection নয়। Exciting anatomy, Price Achievement, structure and quality rules independently apply. |
| Approval | Explicitly approved by user — Selection Part 1, Item 3 (A) |
| Status | ACTIVE — workflow validation pending |

#### DZ-C04 — Standard Demand Zone Proximal / Distal Boundary
| Field | Details |
|---|---|
| Rule ID | DZ-C04 |
| Exact Rule | Standard Demand Zone marking-এ Proximal Line (PL) হবে সব Base Candle-এর মধ্যে সর্বোচ্চ Body boundary; Distal Line (DL) হবে সব Base Candle-এর মধ্যে সর্বনিম্ন Wick / Low boundary। |
| Scope | Standard Demand Zone boundary marking |
| Source | Episode 4 — 5:07–6:31 |
| Boundary | এই Rule standard Base-based marking-এর জন্য। Exceptional Marking আলাদা DZ-C05-এ; Supply Zone-এর boundary formula এতে অন্তর্ভুক্ত নয়। BC-C16-এর general Base-based boundary principle-এর সঙ্গে সামঞ্জস্যপূর্ণ। |
| Approval | Explicitly approved by user — Selection Part 1, Item 4 (A) |
| Status | ACTIVE — implementation and chart-edge validation pending |

#### DZ-C05 — Exceptional Demand Zone Marking
| Field | Details |
|---|---|
| Rule ID | DZ-C05 |
| Exact Rule | Standard Base-only marking যথেষ্ট না হলে Episode 4-এ বর্ণিত Exceptional Marking বিবেচনা করতে হবে। Proximal Line standard rule অনুযায়ী Base-এর সর্বোচ্চ Body boundary-তেই থাকবে। DBR reversal structure-এ Distal boundary নির্ধারণের সময় Leg-in, Base ও Leg-out structure-এর মধ্যে সর্বনিম্ন প্রাসঙ্গিক Wick বিবেচনা করতে হবে। RBR continuation structure-এ exceptional review মূলত Leg-out-side structure-এ প্রযোজ্য হতে পারে। |
| Scope | Conditional / exceptional Demand Zone boundary marking |
| Source | Episode 4 — 57:52–59:16 |
| Boundary | Exceptional marking standard DZ-C04-কে সাধারণভাবে প্রতিস্থাপন করে না। RBR exceptional case-এর সুনির্দিষ্ট boundary selection এবং কোন পরিস্থিতিতে exception বাধ্যতামূলক হবে—তা source recheck ও chart-example validation-এ নিশ্চিত করতে হবে। |
| Approval | Explicitly approved by user — Selection Part 1, Item 5 (A) |
| Status | ACTIVE — conditional interpretation approved; RBR operational detail and validation pending |

#### DZ-C06 — Lower Timeframe Search for Demand Zone Base
| Field | Details |
|---|---|
| Rule ID | DZ-C06 |
| Exact Rule | বর্তমান Timeframe-এ Demand Zone-এর Base Candle শনাক্ত করা না গেলে Lower Timeframe-এ অনুসন্ধান করতে হবে। |
| Scope | Demand Zone Base discovery / timeframe fallback |
| Source | Episode 5 — 25:12–30:06; aligned with BC-C15 |
| Boundary | এটি BC-C15-এর Demand Zone application; নতুন বা ভিন্ন Lower Timeframe search-depth rule নয়। সর্বনিম্ন Timeframe বা search-depth limit এখনো নির্ধারিত নয়। |
| Approval | Explicitly approved by user — Selection Part 1, Item 6 (A) |
| Status | ACTIVE — operational search-depth and validation pending |

**Demand Zone rule application boundaries**
1. DZ-C01–DZ-C06 do not create a new Technical Point or alter the existing Technical Points maximum, Core 7/7 gate, Freshness scoring, or Entry Signal.
2. DZ-C06 applies the already-approved BC-C15 Lower Timeframe search requirement; it does not duplicate or supersede BC-C15.
3. DZ-C05 is conditional and its RBR exception details require source-example validation before coding.
4. Alternative Marking (DZ07) is not included as an operational formula here because BC-RQ-24's exact two-Exciting-Candle selection and boundary conditions remain unanswered. The user's A decision is recorded in the Research Document as approval to pursue the method, not permission to invent missing geometry.


#### DZ-C07 — Leg-out Price Achievement Measurement and DSE Calibration
| Field | Details |
|---|---|
| Rule ID | DZ-C07 |
| Rule Title | Leg-out Price Achievement Measurement and DSE Calibration |
| Exact Rule | Leg-out-এর Price Achievement-কে Exciting / Explosive Candle-এর anatomical classification থেকে আলাদাভাবে মূল্যায়ন করতে হবে। Zone Formation / departure qualification এবং Price Achievement measurement-কে এক মেট্রিক হিসেবে মেশানো যাবে না। Price Achievement হবে Leg-out-এর পর প্রথম Retest-এর আগে Proximal Line (PL) থেকে departure direction-এ Price-এর সর্বোচ্চ Wick excursion: Demand-এর ক্ষেত্রে ওই সময়সীমার সর্বোচ্চ Wick High থেকে Demand PL পর্যন্ত দূরত্ব; Supply-এর ক্ষেত্রে সর্বনিম্ন Wick Low থেকে Supply PL পর্যন্ত বিপরীতমুখী দূরত্ব। শুধু Exciting / Explosive Candle-এর গঠন বা সংখ্যা দেখে Leg-out Quality বা Zone Strength নিশ্চিত করা যাবে না। |
| Scope | Demand ও Supply Zone-এর Leg-out Price Achievement measurement; numeric strength threshold calibration |
| Source | Episode 3 — 14:06–14:47 এবং 2:08:06 onward; Episode 4 — 14:06–15:28; Episode 9 — 1:06:52–1:07:32; SMC / charting measurement research reviewed during DZ-C07 decision |
| Measurement Window | First Leg-out-এর পর থেকে Price প্রথমবার সংশ্লিষ্ট Zone-এর Proximal Line পুনরায় স্পর্শ করা পর্যন্ত। First Retest-এর পরের Price movement initial Leg-out Price Achievement-এর অংশ হিসেবে গণ্য হবে না। |
| Boundary | Price Achievement-এর কোনো fixed percentage, minimum distance, ATR multiple বা Strong / Explosive threshold এখনই নির্ধারিত নয়। PL থেকে Wick excursion-এর absolute distance এবং zone/volatility-অনুপাতভিত্তিক percentage বা normalized measure—কোনটি DSE-তে বেশি কার্যকর, তা Engine তৈরি হওয়ার পর DSE historical OHLCV experiment ও backtest-এর মাধ্যমে নির্ধারণ করতে হবে। ATR 1.2 / 1.5 / 2.0 বা অন্য কোনো published indicator preset-কে universal বা pre-approved threshold হিসেবে ধরা যাবে না। Formation/departure qualification-এর close-based condition এবং Price Achievement-এর wick-based excursion আলাদা data point হিসেবে রাখতে হবে; একই price movement-কে একাধিক score-এ double-count করা যাবে না। |
| Impact | Price Achievement-এর consistent measurement window ও direction নির্ধারণ করে; কোনো numeric score, Strong/Explosive classification threshold, Trade Qualification বা Entry Signal নিজে থেকে তৈরি করে না। |
| Validation | Engine implementation-এর পর DSE historical OHLCV-তে candidate percentage / normalized thresholds-এর comparative experiment, out-of-sample backtest, timeframe-wise validation এবং robustness check করতে হবে। |
| Approval | User explicitly instructed to add the researched measurement framework as a Rule and determine the numeric standard later through DSE experiments and backtesting. |
| Approval Date | 2026-12-26 |
| Effective Version | 5.3 |
| Status | ACTIVE — measurement method approved; numeric threshold explicitly deferred to DSE experimentation and backtesting |

#### DZ-C08 — Independent Assessment of Nested / Overlapping Demand Zones
| Field | Details |
|---|---|
| Rule ID | DZ-C08 |
| Exact Rule | একই Price Structure থেকে একাধিক সম্ভাব্য Demand Zone তৈরি হলে প্রতিটি Zone-কে তার নিজস্ব Leg-in, Base ও Leg-out Structure অনুযায়ী আলাদাভাবে শনাক্ত ও মূল্যায়ন করতে হবে। একই Candle এক Zone-এর Leg-in এবং অন্য Zone-এর Leg-out হিসেবে কাজ করতে পারে। একটি Zone শনাক্ত হয়েছে বলে অন্য Nested বা Overlapping Zone স্বয়ংক্রিয়ভাবে বাতিল হবে না। |
| Scope | Multiple, nested and overlapping Demand Zone identification |
| Source | Episode 4 — 25:58–26:40; Episode 6 — 43:35–45:03 |
| Boundary | এই Rule Primary / Secondary Zone ranking, reaction priority, Zone merging বা কোন Zone-এ trade নিতে হবে তা নির্ধারণ করে না। প্রতিটি Zone-এর নিজস্ব quality ও qualification criteria বহাল থাকবে। |
| Approval | Explicitly approved by user — Demand Zone Identification Part 2, DZ09 (A) |
| Status | ACTIVE — chart-example and DSE validation pending |

#### DZ-C09 — Multiple Leg-out Count and Quality Assessment
| Field | Details |
|---|---|
| Rule ID | DZ-C09 |
| Exact Rule | Demand Zone মূল্যায়নের সময় Leg-out-এর সংখ্যা এবং প্রতিটি Leg-out-এর Price Movement / Quality বিবেচনা করতে হবে। একাধিক শক্তিশালী Leg-out Zone-এর সম্ভাব্য শক্তির প্রমাণ হতে পারে; তবে শুধু Leg-out-এর সংখ্যা দিয়ে Zone Strength নির্ধারণ করা যাবে না। |
| Scope | Demand Zone structural strength assessment |
| Source | Episode 5 — 10:59–12:21; Episode 6 — 43:35–45:03 (Supply-side example; Demand-side transfer requires validation); Episode 16 — 2:44:59–2:45:42 |
| Boundary | এই Rule কোনো minimum Leg-out count, numeric quality threshold বা অতিরিক্ত Technical Point নির্ধারণ করে না। BC-ZS-001-এর Base Candle count comparison বহাল থাকবে এবং EC-C12 অনুযায়ী Exciting Leg-out Strength component-এর সর্বোচ্চ Score 2 থাকবে। |
| Approval | Explicitly approved by user — Demand Zone Identification Part 2, DZ10 (A) |
| Status | ACTIVE — source-example and DSE validation pending |

#### DZ-C10 — Demand Zone Test-History and Lifecycle Status Tracking
| Field | Details |
|---|---|
| Rule ID | DZ-C10 |
| Exact Rule | Demand Zone শনাক্ত হওয়ার পর তার Test History সংরক্ষণ করতে হবে এবং Fresh, First Tested ও Repeatedly Tested অবস্থা আলাদাভাবে চিহ্নিত করতে হবে। শুধু Zone-এর ভেতরে Price প্রবেশ করলেই Completed Test গণ্য হবে না; FR-DZ-001-এর Completed Test definition অনুসরণ করতে হবে। Testing হয়েছে বলেই Zone স্বয়ংক্রিয়ভাবে Invalidated হবে না। |
| Scope | Demand Zone freshness / test-history tracking |
| Source | Episode 3 — 59:43–1:01:07; Episode 8 — 26:10–26:55; Episodes 11, 13, 16 and 19 — repeated testing and pending-order discussion |
| Boundary | FR-DZ-001 অপরিবর্তিত থাকবে। Freshness scoring, Core 7/7 qualification, repeated-test score effect এবং Invalidation formula এই Rule পরিবর্তন বা নির্ধারণ করে না; DZ15 / পৃথক গবেষণা প্রয়োজন। Broken / Invalidated status-এর operational trigger এখানে অনুমোদিত নয়। |
| Approval | Explicitly approved by user — Demand Zone Identification Part 2, DZ12 (A) |
| Status | ACTIVE — test-history edge cases and DSE validation pending |

#### DZ-C11 — Demand Zone Authenticity Context Assessment
| Field | Details |
|---|---|
| Rule ID | DZ-C11 |
| Exact Rule | Demand Zone-এর Authenticity মূল্যায়নের সময় Higher Timeframe context, Price-এর origin, সংশ্লিষ্ট Price Reaction কোন Zone / Structure থেকে এসেছে এবং Demand Zone-এর নিজস্ব Price Achievement বিবেচনা করতে হবে। শুধু কোনো Price Reaction ঘটেছে—এ কারণে Zone-কে Authentic হিসেবে নিশ্চিত করা যাবে না। |
| Scope | Demand Zone contextual authenticity assessment |
| Source | Episode 19 — 1:21:09–1:22:33; 1:23:13–1:24:33 |
| Boundary | এই Rule কোনো নির্দিষ্ট Authenticity score, numeric threshold, automatic rejection condition বা timeframe hierarchy formula নির্ধারণ করে না। এসব operational criteria Research ও validation-এর বিষয়। |
| Approval | Explicitly approved by user — Demand Zone Identification Part 2, DZ13 (A) |
| Status | ACTIVE — operational criteria and DSE validation pending |

**Demand Zone Identification Part 2 application boundaries**
1. DZ-C07 হলো EC-C05-এর Demand Zone-specific application; EC-C05-এর mandatory Price Achievement assessment বহাল এবং কোনো numeric threshold অনুমান করা হয়নি।
2. DZ-C08 multiple Zone-কে আলাদাভাবে assess করতে বলে; এটি Zone priority, merging বা trade selection নির্ধারণ করে না।
3. DZ-C09 Leg-out count ও quality-কে বিবেচনায় আনে; BC-ZS-001 এবং EC-C12-এর বিদ্যমান সীমা অপরিবর্তিত।
4. DZ-C10 FR-DZ-001 ও বিদ্যমান Freshness scoring পরিবর্তন করে না; Invalidation formula অনুমোদন করে না।
5. DZ-C11 Authenticity-এর context factors নির্ধারণ করে; কোনো অপ্রমাণিত deterministic formula তৈরি করে না।
6. DZ11-এর বিষয়বস্তু EC-C11-এ আগে থেকেই ACTIVE; তাই কোনো duplicate Demand Zone Rule তৈরি করা হয়নি। Demand Zone application-এর ক্ষেত্রে EC-C11-কে cross-reference করতে হবে।
7. DZ14 (B — Modify) Gap Theory-এর Gap Zone Start formula যাচাই ও সংশোধিত Rule wording তৈরির জন্য Research-এ রাখা হয়েছে; Active Rule নয়।
8. DZ15 নির্বাচন করা হয়নি; Invalidation / Lifecycle-এর operational criteria এখনো অনুমোদিত নয়।
9. এই Part 2-এর কোনো সিদ্ধান্ত Technical Points maximum, Core 7/7 gate, Freshness score values, Entry Signal বা application coding authorization পরিবর্তন করে না।



### Episode 18 — Gap Theory: Approved Classification Rules

#### GAP-R01 — Inside Gap vs Outside Gap

| Field | Details |
|---|---|
| Rule ID | GAP-R01 |
| Exact Rule | পরবর্তী Candle-এর Opening Price আগের Candle-এর High–Low Range-এর মধ্যে বা বাইরে কোথায় অবস্থান করছে, তার ভিত্তিতে Gap-কে Inside Gap অথবা Outside Gap হিসেবে শ্রেণিবদ্ধ করতে হবে। Opening Price আগের Candle-এর High–Low Range-এর মধ্যে থাকলে Inside Gap; Range-এর সম্পূর্ণ বাইরে থাকলে Outside Gap। পরবর্তী Price Movement-এ Price আগের Range-এ ফিরে এলেও Opening Price-ভিত্তিক প্রাথমিক Classification পরিবর্তন করা যাবে না। |
| Scope | Gap classification using consecutive candles |
| Source | Episode 18 — 7:55–12:17 |
| Boundary | এই Rule Gap-এর classification নির্ধারণ করে; Gap-এর quality, Zone Strength, Trade Qualification বা Entry Signal নিশ্চিত করে না। |
| Approval | Explicitly approved by user — Option A; no additional comment |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — implementation pending overall rulebook completion; chart-edge validation required |

#### GAP-R02 — Novice Gap vs Pro Gap

| Field | Details |
|---|---|
| Rule ID | GAP-R02 |
| Exact Rule | Gap-এর Direction এবং Gap-এর আগের Price Movement-এর Direction তুলনা করে Gap-কে Novice Gap অথবা Pro Gap হিসেবে শ্রেণিবদ্ধ করতে হবে। পূর্ববর্তী Price Movement-এর একই দিকে Gap হলে Novice Gap; বিপরীত দিকে Gap হলে Pro Gap। |
| Scope | Gap classification by direction relative to preceding price movement |
| Source | Episode 18 — 14:20–17:18; 25:43–27:49 |
| Boundary | শুধু Novice/Pro label দিয়ে Zone Strength, setup quality, probability, Entry Signal বা Trade Qualification নিশ্চিত করা যাবে না। Trivial বা খুব ছোট Gap-এর ব্যবহারিক তাৎপর্য আলাদাভাবে যাচাই করতে হবে; কোনো minimum gap-size threshold এই Rule নির্ধারণ করে না। |
| Approval | Explicitly approved by user — Option A; no additional comment |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — implementation pending overall rulebook completion; classification and chart-context validation required |


#### GAP-R03 — Novice Gap into Demand/Supply Zone

| Field | Details |
|---|---|
| Rule ID | GAP-R03 |
| Exact Rule | কোনো Price Gap-এর মাধ্যমে সরাসরি পূর্বে শনাক্তকৃত Demand অথবা Supply Zone-এর মধ্যে Open হলে, Opening Price ও Gap Direction-এর ভিত্তিতে সেটিকে Novice Gap into Demand/Supply Zone হিসেবে রেকর্ড করতে হবে। পরবর্তীতে Gap Fill হলেও Entry-সময়ের Gap Classification ও Evidence সংরক্ষণ করতে হবে। |
| Scope | Historical and live identification of a Novice Gap opening inside an identified Demand/Supply Zone |
| Source | Episode 18 — 48:05–50:49; 49:28–50:08 |
| Boundary | Gap দিয়ে Zone-এ প্রবেশ একা Trade Qualification, Entry Signal, Zone Strength বা অতিরিক্ত Technical Point নিশ্চিত করে না। Multiple index/weighted-stock confluence may be recorded as market context, not as an automatic signal. |
| Approval | Explicitly approved by user — Option A; no additional comment |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — implementation pending overall rulebook completion; historical opening-price evidence must be retained |

#### GAP-R04 — Novice Gap into Pro Gap

| Field | Details |
|---|---|
| Rule ID | GAP-R04 |
| Exact Rule | পূর্বে শনাক্তকৃত Pro Gap Zone-এর মধ্যে Price যদি Novice Gap-এর মাধ্যমে প্রবেশ করে, তাহলে সেটিকে Novice Gap into Pro Gap Setup হিসেবে চিহ্নিত করতে হবে। তবে Gap-এর বাস্তব উপস্থিতি, Gap-এর তাৎপর্য এবং Zone-এর Quality যাচাই ছাড়া শুধু এই Classification-এর ভিত্তিতে Setup-কে উচ্চ সম্ভাবনাময় বা Trade Qualified ঘোষণা করা যাবে না। |
| Scope | Setup classification when a Novice Gap opens into a previously identified Pro Gap |
| Source | Episode 18 — 50:49–57:12; especially 53:50–56:32 |
| Boundary | Classification alone does not guarantee probability, profitability, Entry Signal, Trade Qualification or an extra score. No minimum gap-size threshold is defined by this Rule. |
| Approval | Explicitly approved by user — Option A; no additional comment |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — implementation pending overall rulebook completion; gap significance and zone quality remain separate assessments |


#### GAP-R05 — Gap Fill and Demand/Supply Strength

| Field | Details |
|---|---|
| Rule ID | GAP-R05 |
| Exact Rule | Gap Fill হলে তার Fill Status এবং Fill হওয়ার সময় পর্যবেক্ষণ ও রেকর্ড করতে হবে। Gap Fill-এর গতি Demand/Supply Strength এবং Market Context মূল্যায়নের সহায়ক তথ্য হতে পারে। তবে নির্দিষ্ট কত দিনে Gap Fill হবে—এমন পূর্বাভাস বা নিশ্চয়তা দেওয়া যাবে না। |
| Scope | Gap fill status, timing and contextual observation |
| Source | Episode 18 — 31:56–34:03; 1:07:55–1:12:47; especially 1:08:37–1:10:44 |
| Boundary | Gap Fill-এর গতি একা Zone-কে Strong বা Weak প্রমাণ করে না। Buyer/Seller behaviour, Market Context, news and other circumstances fill timing-কে প্রভাবিত করতে পারে। নির্দিষ্ট দিনের পূর্বাভাস, কোনো fixed formula বা অতিরিক্ত Technical Point এই Rule অনুমোদন করে না। |
| Approval | Explicitly approved by user — Option A; no additional comment |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — implementation pending overall rulebook completion; observation and contextual validation required |

#### GAP-R06 — Higher Timeframe Support and Gap Setup

| Field | Details |
|---|---|
| Rule ID | GAP-R06 |
| Exact Rule | Gap-based Trading Setup মূল্যায়নের সময় সংশ্লিষ্ট Zone-এর Higher Timeframe Demand/Supply Context পরীক্ষা ও রেকর্ড করতে হবে। বিশেষ করে Daily Zone-এর ক্ষেত্রে Monthly ও Quarterly Support/Resistance বিবেচনা করতে হবে। Higher Timeframe Context Setup-এর মূল্যায়নে সহায়ক হবে, তবে একে নিশ্চিত Price Direction বা Trade Signal হিসেবে ব্যবহার করা যাবে না। |
| Scope | Higher Timeframe context assessment for Gap-based Trading Setups |
| Source | Episode 18 — 1:00:59–1:03:48; 1:04:00–1:07:55 |
| Boundary | Higher Timeframe support/resistance একা Setup-কে Trade Qualified করে না এবং Entry Signal বা নিশ্চিত Price Direction দেয় না। কোনো নতুন Technical Point বা scoring change অনুমোদিত নয়; Core 7/7 Trade Qualification Gate অপরিবর্তিত থাকবে। |
| Approval | Explicitly approved by user — Option A; no additional comment |
| Approval Date | 2026-12-25 |
| Status | ACTIVE — implementation pending overall rulebook completion; multi-timeframe context validation required |

**Gap Theory application boundaries**
1. GAP-R01 ও GAP-R02 হলো Classification Rules; এগুলো নিজে কোনো Technical Point যোগ করে না।
2. GAP-R02-এর Novice/Pro classification একা Demand/Supply Zone-এর Strength বা Trade Qualification নির্ধারণ করে না।
3. Gap-এর অতিরিক্ত +1 Trade Score, Gap Fill timing, Gap into Zone, Pro Gap Zone confluence এবং Entry/Stop-loss adjustment এই দুটি Rule দ্বারা অনুমোদিত হয়নি; সেগুলো পৃথক Source Review ও User Decision-এর বিষয়।
4. GAP-R05 অনুযায়ী Gap Fill-এর status ও timing পর্যবেক্ষণযোগ্য তথ্য; নির্দিষ্ট দিনের পূর্বাভাস বা fixed formula নয়।
5. GAP-R06 অনুযায়ী Higher Timeframe context মূল্যায়নের অংশ; এটি একা Trade Qualification বা Entry Signal নয়।
6. Existing Technical Points maximum 13, Strength maximum 2 এবং Core 7/7 Trade Qualification Gate অপরিবর্তিত থাকবে।

### MTA-R01 — Mandatory Three-Timeframe Analysis Architecture

| Field | Approved specification |
|---|---|
| Rule ID | MTA-R01 |
| Status | ACTIVE |
| Approval | Explicit user approval — Option A |
| Approval date | 2026-12-25 |
| Source | Episode 7 — “Multiple Time Frame Analysis”; 0:02–1:25, 20:34–22:36, 23:17–26:45, 56:03–56:46 |
| Scope | Trade Setup analysis across Location, Trend and Execution roles |

**Rule wording**

প্রতিটি Trade Setup মূল্যায়নের জন্য কমপক্ষে তিনটি Timeframe ব্যবহার করতে হবে:

1. **Higher / Location Timeframe:** সামগ্রিক Price Location এবং সম্ভাব্য Trading Direction মূল্যায়ন করতে হবে।
2. **Intermediate / Trend Timeframe:** Location-এর সম্ভাব্য Direction-এর পক্ষে বা বিপক্ষে Trend Context যাচাই করতে হবে।
3. **Lower / Execution Timeframe:** Entry, Stop-loss এবং Target পরিকল্পনা করতে হবে।

এই তিনটি Timeframe-এর নির্দিষ্ট Interval Trading Style ও Trade Duration অনুযায়ী নির্ধারিত হবে।

**Limitations and boundaries**

- তিনটি Timeframe একই Direction দেখালেই Trade নিশ্চিতভাবে লাভজনক হবে—এমন নিশ্চয়তা নেই।
- ভালো Location একা Entry অনুমোদন করে না; Execution-এর মানও আলাদাভাবে মূল্যায়ন করতে হবে।
- ভালো Execution Zone দুর্বল Location-কে স্বয়ংক্রিয়ভাবে গ্রহণযোগ্য করে না।
- এই Rule কোনো Technical Point যোগ করে না এবং Core 7/7 Trade Qualification Gate পরিবর্তন করে না।
- নির্দিষ্ট Trading Style অনুযায়ী Timeframe Pairing-এর পূর্ণ তালিকা এই Rule-এ স্থির করা হয়নি।
- Location ও Execution Zone-এর পৃথক Quality Standard বিদ্যমান EC-C11-এর অধীনে থাকবে; MTA-R01 তিনটি Timeframe-এর দায়িত্ব নির্ধারণ করে।

### MTA-R02 — Trading Purpose-Based Timeframe Matrix

| Field | Approved specification |
|---|---|
| Rule ID | MTA-R02 |
| Status | ACTIVE |
| Approval | Explicit user approval — Option A; user comment: retain the supplied Timeframe Matrix as the primary reference |
| Approval date | 2026-12-25 |
| Source | Episode 7 — “Multiple Time Frame Analysis”; timeframe-set discussion at 26:45–34:20, with additional execution-timeframe examples at 1:43:53–1:45:14; the exact matrix below was supplied and approved by the user |
| Scope | Reference timeframe selection according to Trading Purpose, using the Location / Trend / Execution roles defined in MTA-R01 |

**Rule wording**

প্রতিটি Trade Setup-এর Trading Purpose অনুযায়ী Higher Timeframe (HTF / Location), Intermediate Timeframe (ITF / Trending) এবং Lower Timeframe (LTF / Execution) নির্বাচন করতে হবে। অনুমোদিত মূল Reference Matrix:

| Trading Purpose | HTF (Location Timeframe) | ITF (Trending Timeframe) | LTF (Execution Timeframe) |
|---|---|---|---|
| Hourly Income | 75 min | 15 min | 5 min / 3 min |
| Daily Income | Daily Chart | 75 min | 15 min / 10 min |
| Weekly Income | Weekly Chart | Daily Chart | 125 min / 75 min |
| Monthly Income | Monthly Chart | Weekly Chart | Daily Chart |

**Limitations and boundaries**

- উপরের Matrix-ই ব্যবহারকারীর অনুমোদিত মূল Reference; বিকল্পগুলো (5/3 min, 15/10 min এবং 125/75 min) অপরিবর্তিত থাকবে।
- Slash দিয়ে দেওয়া বিকল্পগুলোর মধ্যে কোনটি কখন অগ্রাধিকার পাবে, তার আলাদা selection condition এই Rule নির্ধারণ করে না।
- 75-minute ও 125-minute Candle-এর DSE session alignment, candle construction, data availability এবং historical consistency যাচাই করতে হবে; যাচাই না হওয়া পর্যন্ত এগুলোকে বাস্তবে নির্ভরযোগ্য data interval ধরে নেওয়া যাবে না।
- একই শেয়ারে ভিন্ন Trading Purpose-এর জন্য পৃথক Setup ও পৃথক Timeframe Matrix প্রয়োগ করা যেতে পারে; একটি মাত্র timeframe set বাধ্যতামূলক নয়।
- এই Rule MTA-R01-এর তিনটি Timeframe-এর ভূমিকা পরিবর্তন করে না।
- এই Rule কোনো Technical Point, Trade Score, Entry Signal বা Core 7/7 qualification change তৈরি করে না।
- Timeframe alignment একা Trade-এর profitability নিশ্চিত করে না।

### OPT-SCORE-001 — Optional Technical Score (6 Points)

| Field | Details |
|---|---|
| Rule ID | OPT-SCORE-001 |
| Rule Title | Optional Technical Score — Six Supporting Factors |
| Exact Rule | Core Technical Score-এর বাইরে ছয়টি Optional Factor মূল্যায়ন করতে হবে। প্রতিটি Factor-এর সর্বোচ্চ মান ১ পয়েন্ট; সব মিলিয়ে Optional Score সর্বোচ্চ ৬ পয়েন্ট। Factor-গুলো হলো: (1) MLTFA — Multiple Timeframe Analysis, (2) EMA 20, (3) RSI, (4) Sector Support, (5) Origin, এবং (6) Trend। সংশ্লিষ্ট Factor Setup-কে সমর্থন করলে ১ পয়েন্ট, সমর্থন না করলে ০ পয়েন্ট গণনা হবে। |
| Scope | Core 7/7-এর অতিরিক্ত supporting score; সর্বোচ্চ Optional 6 points |
| Approval | User explicitly instructed to add the six-factor Optional Score list on 2026-12-26 |
| Effective Version | 5.2 |
| Status | ACTIVE — six categories and 1-point maximum per category approved; detailed indicator thresholds / measurement criteria remain subject to source review and validation |

**Simple scoring list**

| Optional Factor | Maximum |
|---|---:|
| MLTFA — Multiple Timeframe Analysis | 1 |
| EMA 20 | 1 |
| RSI | 1 |
| Sector Support | 1 |
| Origin | 1 |
| Trend | 1 |
| **Total Optional Score** | **6** |

**Scope boundaries**
1. Optional Score সর্বোচ্চ ৬; Core Score সর্বোচ্চ ৭। মোট Technical Points সর্বোচ্চ ১৩।
2. Trade Qualified হতে Core Score অবশ্যই ৭/৭ হতে হবে। Optional Score কোনোভাবেই Core-এর ঘাটতি পূরণ করতে পারবে না।
3. এই ছয়টি Factor আলাদা Optional Factor; Core Freshness, Strength বা Time at Base-এর পয়েন্ট হিসেবে গণনা করা যাবে না।
4. একই বিষয়কে Core এবং Optional—দুই জায়গায় একই কারণে double-count করা যাবে না।
5. EMA 20 ও RSI-এর নির্দিষ্ট threshold, MLTFA-এর alignment test, Sector Support-এর proxy, Origin-এর measurement এবং Trend-এর exact scoring condition এই Rule-এ নতুন করে নির্ধারণ করা হয়নি; এগুলো source review ও validation-এর বিষয়।
6. এই Rule Entry Signal বা automatic Trade Approval তৈরি করে না এবং TQ-CORE-001 পরিবর্তন করে না।

---

### TQ-CORE-001 — Mandatory Core 7/7 Trade Qualification Rule

| Field | Details |
|---|---|
| Rule ID | TQ-CORE-001 |
| Rule Title | Mandatory Core 7/7 Trade Qualification Rule |
| Exact Rule | কোনো Zone / Trading Setup-কে Trade Qualified হিসেবে গণ্য করতে হলে Core Technical Score অবশ্যই পূর্ণ 7/7 হতে হবে: Freshness 3/3, Strength 2/2 এবং Time at Base 2/2। Core-এর যেকোনো একটি component-এ ঘাটতি থাকলে Optional Technical Points দিয়ে সেই ঘাটতি পূরণ বা compensate করা যাবে না। |
| Scope | Mandatory Trade Qualification Gate for a Zone / Trading Setup |
| Impact | এটি Trade Qualification gate; Entry Signal, Entry confirmation বা Trade execution approval নয়। |
| Boundary | Zone Break বা Cross-Timeframe Relative Strength এই Rule-এর কোনো স্বয়ংক্রিয় ব্যতিক্রম তৈরি করে না। FR-DZ-001-এর Completed Test definition এবং অনুমোদিত Freshness scoring অপরিবর্তিত থাকবে। |
| Approval | Previously explicitly approved by the user; reaffirmed through Research Decision Q5 — Option A, 2026-12-25 |
| Effective Version | 4.8 |
| Status | ACTIVE — approved Rule; implementation pending overall Rule Book completion |

**Scope boundaries**
1. Core 7/7-এর তিনটি component হলো Freshness 3/3, Strength 2/2 এবং Time at Base 2/2।
2. Core score 7/7 না হলে Optional Technical Points Trade Qualification দিতে পারবে না।
3. Zone Break, Zone dominance বা Relative Strength এই qualification gate-কে bypass করে না।
4. এই Rule নিজে কোনো Entry Signal, Entry method, Stop-loss বা Target নির্ধারণ করে না।
5. এই Rule Technical Points maximum 13 বা Optional Technical Points-এর allocation পরিবর্তন করে না।

## 3. Change History

| 5.3 | ব্যবহারকারীর নির্দেশে DZ-C07-এর Price Achievement measurement method নির্ধারণ করা হয়েছে: প্রথম Retest-এর আগে PL থেকে সর্বোচ্চ Wick excursion (Demand High / Supply Low); কোনো fixed percentage বা ATR threshold নয়—DSE historical experiment ও backtest-এর মাধ্যমে পরে নির্ধারিত হবে। |
| 5.2 | ব্যবহারকারীর স্পষ্ট নির্দেশে OPT-SCORE-001 যোগ করা হয়েছে: MLTFA, EMA 20, RSI, Sector Support, Origin ও Trend—প্রতিটি সর্বোচ্চ ১ পয়েন্ট; Optional Score সর্বোচ্চ ৬। Core 7/7 gate অপরিবর্তিত; বিস্তারিত indicator thresholds ও measurement criteria validation-এর জন্য খোলা রাখা হয়েছে। |\n| 5.1 | ব্যবহারকারীর স্পষ্ট নির্দেশে RM-PS-001 — Risk-Based Position Sizing Formula যোগ করা হয়েছে; Capital-এর 1% Risk এবং Entry–Stop-loss Price Difference দিয়ে Quantity নির্ধারণ। |\n| 5.0 | ব্যবহারকারীর স্পষ্ট নির্দেশে ENT-01 — Entry Type 1: Set & Forget যোগ করা হয়েছে। Demand/Supply-এর Entry ও Stop-loss placement, Core 7/7 gate এবং price-buffer formula-র সীমা স্পষ্ট করা হয়েছে। |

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
| 3.3 | ব্যবহারকারীর নির্দেশে ছয়টি আন্তর্জাতিক Single-Candle Reference Type নথিভুক্ত করা হয়েছিল; এগুলো তখন reference-only ছিল। |
| 3.4 | ব্যবহারকারীর স্পষ্ট অনুমোদনে Doji, Spinning Top, Hammer, Inverted Hammer ও Shooting Star-কে BC-C09–BC-C13 হিসেবে Single-Candle Pattern Classification Rules করা হয়েছে। Marubozu ও Engulfing বাদ। কোনো নতুন Technical Point বা automatic Base eligibility যোগ হয়নি। |
| 3.6 | BC-C17 Adjacent Base Candle Price-Envelope Exception added with explicit user approval; BC-C05 retained with a narrow exception for qualifying adjacent candles. |
| 3.7 | EC-C01 — Exciting Candle Body-to-Range Ratio added with explicit user approval, based on Episode 4 and Episode 15; Explosive Candle threshold remains undefined. |
| 3.8 | EC-C02–EC-C12 added with explicit user selection/approval: directional labels, Leg-in/Leg-out expectations, Demand/Supply Leg-out colour, mandatory Price Achievement assessment, Exciting vs Explosive distinction, anatomical vs structural grouping, minimum two consecutive Exciting Candles, single Explosive Exciting Candle potential-Zone consideration, Candle Close confirmation, timeframe context, and Episode 8 Strength interpretation. Gap + Base recognition remains excluded pending separate Gap Theory cross-check. |
| 3.9 | User approved Demand Zone Identification Selection Part 1 Items DZ01–DZ06. Added DZ-C01–DZ-C06; DZ-C06 aligns with existing BC-C15. Alternative Marking approval recorded for research because exact geometry remains unresolved under BC-RQ-24. |
| 4.0 | User approved DZ08, DZ09, DZ10, DZ12 and DZ13. Added DZ-C07–DZ-C11 after duplicate/conflict review. DZ11 mapped to existing EC-C11 without creating a duplicate; DZ14 remains under Gap Theory research after Modify decision; DZ15 not selected. |
| 4.1 | User explicitly approved GAP-R01 Inside Gap vs Outside Gap and GAP-R02 Novice Gap vs Pro Gap from Episode 18. Added both as classification-only Rules; no extra Technical Point, Trade Score, Zone Strength or Entry Signal effect was approved. |
| 4.2 | User explicitly approved GAP-R03 Novice Gap into Demand/Supply Zone and GAP-R04 Novice Gap into Pro Gap from Episode 18. Added both with historical gap-evidence and setup-quality boundaries; no extra score or automatic qualification was approved. |
| 4.3 | User explicitly approved GAP-R05 Gap Fill and Demand/Supply Strength and GAP-R06 Higher Timeframe Support and Gap Setup from Episode 18. Added observation/context rules; no fixed fill-time prediction, extra Technical Point, automatic qualification or Entry Signal was approved. |
| 4.4 | User explicitly approved MTA-R01 — Mandatory Three-Timeframe Analysis Architecture (Location, Trend, Execution) from Episode 7, Option A, 2026-12-25. Added the minimum three-role timeframe requirement; no fixed timeframe pairing, Technical Point or Core 7/7 change. |
| 4.5 | User explicitly approved MTA-R02 — Trading Purpose-Based Timeframe Matrix, Option A, 2026-12-25. Added the user's four-row Hourly / Daily / Weekly / Monthly Income matrix as the primary reference; DSE 75m/125m interval validation and alternate-choice conditions remain open. |
| 4.7 | User explicitly approved MTA-R04 — Comparative Assessment of Multiple Execution Zone Candidates, Option A, 2026-12-25; added the requirement to compare candidate Structure, Quality, potential Entry and Stop-loss rather than select by chart height alone. No numeric ranking, automatic Entry approval, scoring or Core 7/7 change. |
| 4.8 | Added the previously explicitly approved TQ-CORE-001 — Mandatory Core 7/7 Trade Qualification Rule to the Applied Rule Register and recorded the user's 2026-12-25 reaffirmation that Zone Break does not waive Freshness or Core 7/7. No cross-timeframe Zone Break rule was added. |
| 3.5 | ব্যবহারকারীর স্পষ্ট সিদ্ধান্তে BC-C14 Candle Close Confirmation, BC-C15 Lower Timeframe Base Candle Search এবং BC-C16 Zone Boundary Based on Base Candle যোগ করা হয়েছে। Lower Timeframe search depth ও Alternative Marking এখনো Research-এ রাখা হয়েছে। |

## 4. Related Documents

- [Rule Draft & Review Register](RULE_DRAFT_REVIEW_REGISTER.md)
- [Research Questions & Findings](RESEARCH_QUESTIONS_AND_FINDINGS.md)
- [Rejected Rule Book](REJECTED_RULE_BOOK.md)
- [Master Rulebook](DSE_SMART_MONEY_MONITOR_RULEBOOK.md)
- [Engine Rules & Bypass Policy](ENGINE_RULES_AND_BYPASS_POLICY.md)

**End of Applied Rule Book — Version 5.2**


### MTA-R03 — Curve-Based Location and Directional Bias

| Field | Details |
|---|---|
| Rule ID | MTA-R03 |
| Rule Title | Curve-Based Location and Directional Bias |
| Exact Rule | Higher / Location Timeframe-এ নিকটবর্তী Demand Zone-এর Proximal Line (PL) এবং Supply Zone-এর Proximal Line (PL) চিহ্নিত করে Price-এর অবস্থানকে পাঁচটি Curve Location-এ শ্রেণিবদ্ধ করতে হবে: Very Low, Low, Equilibrium, High এবং Very High। Very Low ও Low Location-এ Buy Direction বিবেচনা করতে হবে; High ও Very High Location-এ Sell Direction বিবেচনা করতে হবে; Equilibrium Location-এ Intermediate / Trend Timeframe-এর Trend অনুসরণ করতে হবে। প্রতিটি Location-এ Intermediate Timeframe-এর Trend যাচাই করতে হবে। Low Location-এ Trend-বিরোধী Setup ঝুঁকিপূর্ণ হিসেবে বিবেচনা করতে হবে। Very Low Location-এ Trend-বিরোধী Setup বিশেষ সতর্কতার সঙ্গে বিবেচনা করা যেতে পারে; এটি স্বয়ংক্রিয় Trade Approval নয়। Trend Sideways বা অস্পষ্ট হলে জোর করে Trading Direction নির্ধারণ করা যাবে না। Location-এর Directional Bias চূড়ান্ত Entry অনুমোদন করে না; Lower / Execution Timeframe-এ পৃথকভাবে Zone Quality ও Entry Conditions যাচাই করতে হবে। |
| Scope | Higher / Location Timeframe Curve classification and potential directional bias, checked against Intermediate / Trend Timeframe |
| Rationale / Source | Episode 7: 37:49–41:17; 42:06–45:33; 46:18–48:25; 48:25–51:53; 54:39–55:21; 1:41:08–1:43:53; 2:00:19–2:04:31; 2:34:17–2:34:57 |
| Impact | Establishes potential Buy / Sell directional bias from Location and Trend context only; does not approve Entry or create a signal |
| Validation | Curve boundary calculation, Zone PL selection, Sideways / unclear Trend handling and DSE OHLCV examples require validation before Engine implementation |
| Approval | Explicitly approved by user — Option A; no additional comment |
| Approval Date | 2026-12-25 |
| Effective Version | 4.6 |
| Status | ACTIVE — approved Rule; implementation pending overall Rule Book completion |

**Scope boundaries**
1. Five Curve sections are Very Low, Low, Equilibrium, High and Very High; the three middle sections are formed by dividing the distance between the nearest Demand PL and Supply PL into three equal parts, with Very Low below the Low boundary and Very High above the High boundary as described in Episode 7.
2. The directional mapping is a potential bias, not a guaranteed market direction or automatic Trade Approval.
3. Intermediate / Trend Timeframe must be checked in every Curve section. A Sideways or unclear Trend must not be forced into a Buy / Sell decision.
4. Very Low may permit cautious consideration of a counter-trend setup, but this Rule defines no risk percentage, position size or special Entry permission.
5. Location bias does not replace Lower / Execution Timeframe Zone Quality and Entry Conditions.
6. The approximate 25% Tested Location Zone teaching is not incorporated here; its measurement and cross-Episode Freshness reconciliation remain in Research.
7. This Rule does not add Technical Points, change the Technical Points maximum, alter the Core 7/7 qualification gate, or create an Entry Signal.


### MTA-R04 — Comparative Assessment of Multiple Execution Zone Candidates

| Field | Details |
|---|---|
| Rule ID | MTA-R04 |
| Rule Title | Comparative Assessment of Multiple Execution Zone Candidates |
| Exact Rule | একই Trade Setup-এর জন্য Lower / Execution Timeframe-এ একাধিক Zone Candidate পাওয়া গেলে প্রতিটি Candidate-এর Structure ও Quality এবং সম্ভাব্য Entry ও Stop-loss পৃথকভাবে মূল্যায়ন ও তুলনা করতে হবে। শুধু Chart-এ Zone-এর উচ্চ বা নিম্ন অবস্থানের ভিত্তিতে Candidate নির্বাচন করা যাবে না; Lower Zone, Higher Zone-এর তুলনায় ভালো Candidate হতে পারে। |
| Scope | Same-setup comparison and selection of multiple Lower / Execution Timeframe Zone candidates |
| Rationale / Source | Episode 7: E7-SR-22 (58:09–59:32), E7-SR-23 (1:00:15–1:03:00), E7-SR-24 (1:31:17–1:32:46) |
| Impact | Requires comparative assessment of candidate structure, quality, potential Entry and Stop-loss; does not prescribe a numeric ranking formula |
| Validation | Candidate comparison examples, Entry / Stop-loss feasibility and higher-timeframe Location dependency require DSE OHLCV validation before Engine implementation |
| Approval | Explicitly approved by user — Option A; no additional comment |
| Approval Date | 2026-12-25 |
| Effective Version | 4.7 |
| Status | ACTIVE — approved Rule; implementation pending overall Rule Book completion |

**Scope boundaries**
1. Lower Zone সবসময় Higher Zone-এর চেয়ে ভালো—এমন কোনো স্থায়ী অগ্রাধিকার এই Rule নির্ধারণ করে না; প্রতিটি Candidate-এর গুণগত বৈশিষ্ট্য ও সম্ভাব্য Entry / Stop-loss তুলনা করতে হবে।
2. কোনো numeric ranking score, weighting, tie-break formula বা minimum difference threshold অনুমোদিত হয়নি।
3. Candidate comparison নিজে Entry অনুমোদন করে না; পৃথক Entry Conditions এবং বিদ্যমান qualification controls অপরিবর্তিত থাকবে।
4. Execution Zone-এর Freshness requirement, Core 7/7, Technical Points allocation এবং EC-C11-এর Location বনাম Execution quality distinction অপরিবর্তিত থাকবে।
5. Higher / Location Timeframe-এর প্রাসঙ্গিক Zone ভেঙে গেলে বা অকার্যকর হলে Lower-Timeframe Candidate-এর relevance আলাদাভাবে যাচাই করতে হবে; MTA-R04 এই dependency বাতিল করে না।
6. এই Rule কোনো Technical Point, Trade Score, Entry Signal বা Core 7/7 qualification পরিবর্তন করে না।


### ZB-CF-001 — Cross-Timeframe Zone Break Confirmation Candle

| Field | Details |
|---|---|
| Rule ID | ZB-CF-001 |
| Rule Title | Cross-Timeframe Zone Break Confirmation Candle |
| Exact Rule | যখন কোনো Lower Timeframe-এর Zone একটি Higher Timeframe-এর বিপরীত Zone ভাঙে, তখন Break Confirmation-এর জন্য সেই ভাঙনকারী Lower-Timeframe Zone-এর নিজস্ব Timeframe-এর Candle Close-ই গ্রহণ করতে হবে। এর চেয়ে ছোট Timeframe-এর Candle Close এই Confirmation-এর বিকল্প হবে না। |
| Scope | Confirmation timeframe for a Lower-Timeframe Zone breaking an opposing Higher-Timeframe Zone |
| Rationale / Source | Episode 10: 2:16:21–2:17:43; user's explicit clarification and approval on 2026-12-26 |
| Impact | Fixes which timeframe's Candle Close is used for cross-timeframe break confirmation only. It does not independently define the exact break boundary, Zone invalidation, universal dominance over other Higher-Timeframe Zones, Entry approval, or scoring. |
| Validation | Confirm exact boundary (including Distal Line wording), exceptions and DSE OHLCV examples during remaining Zone Break research before Engine implementation |
| Approval | User explicitly instructed: “রুল হিসেবে অ্যাড করে দাও” after confirming the exact timeframe rule |
| Approval Date | 2026-12-26 |
| Effective Version | 4.9 |
| Status | ACTIVE — approved Rule; implementation pending overall Rule Book completion |

**Scope boundaries**
1. যে Lower-Timeframe Zone ভাঙন ঘটাচ্ছে, Confirmation Candle সেই Zone-এর নিজস্ব Timeframe-এর হতে হবে; আরও ছোট Timeframe-এর Candle Close দিয়ে এই Confirmation প্রতিস্থাপন করা যাবে না।
2. এই Rule শুধু Confirmation-এর Timeframe নির্ধারণ করে; Supply / Demand Zone কোন নির্দিষ্ট Boundary অতিক্রম করলে Break সম্পন্ন হবে, তা নিজে নির্ধারণ করে না।
3. এই Rule কোনো Lower-Timeframe Zone-কে সব Higher-Timeframe Zone-এর ওপর স্বয়ংক্রিয়ভাবে প্রাধান্য দেয় না; একাধিক Higher-Timeframe Zone-এর প্রভাব আলাদা করে বিবেচ্য থাকবে।
4. Freshness, Core 7/7 Trade Qualification, Technical Points, Entry Conditions এবং বিদ্যমান MTA Rules অপরিবর্তিত থাকবে।
5. এই Rule কোনো Entry Signal, automatic Trade Approval বা scoring change তৈরি করে না।


### ENT-01 — Entry Type 1: Set & Forget

| Field | Details |
|---|---|
| Rule ID | ENT-01 |
| Rule Title | Entry Type 1 — Set & Forget |
| Exact Rule | Trade Qualified Demand Zone-এর ক্ষেত্রে Entry Zone-এর Proximal Line-এর সামান্য উপরে এবং Stop-loss Distal Line-এর সামান্য নিচে নির্ধারণ করতে হবে। Trade Qualified Supply Zone-এর ক্ষেত্রে বিপরীতভাবে Entry Proximal Line-এর সামান্য নিচে এবং Stop-loss Distal Line-এর সামান্য উপরে নির্ধারণ করতে হবে। Entry ও Stop-loss আগে থেকে নির্ধারণ করে Set & Forget পদ্ধতিতে Trade পরিচালনা করতে হবে; অতিরিক্ত Confirmation Candle-এর জন্য অপেক্ষা করা এই Entry Type-এর অংশ নয়। |
| Scope | Demand ও Supply Zone-এর Entry Type 1 / Set & Forget Entry এবং Stop-loss placement |
| Rationale / Source | Episode 9 — “Trading Style | How to Deal with Emotions | Trading in the Zone”; Type 1 আলোচনা আনুমানিক 20:19–20:50 এবং 26:35–27:58 |
| Impact | Proximal ও Distal Line-ভিত্তিক pre-defined Entry এবং Stop-loss placement নির্ধারণ করে; Entry Type 2/3-এর Confirmation পদ্ধতি এতে অন্তর্ভুক্ত নয়। |
| Qualification Gate | TQ-CORE-001 অপরিবর্তিত: কেবল Core 7/7 (Freshness 3/3, Strength 2/2, Time at Base 2/2) Trade Qualified। ENT-01 Core 7/7-এর বিকল্প নয় এবং কোনো কম স্কোরের Zone-কে Trade Qualified করে না। |
| Boundary | “সামান্য উপরে/নিচে” কত Tick বা কী নির্দিষ্ট Price Buffer হবে, এই Rule তা নির্ধারণ করে না; buffer calculation আলাদা Research/Specification হিসেবে নির্ধারণ করতে হবে। এই Rule নিজে Target, position sizing, risk percentage বা order execution method নির্ধারণ করে না। |
| Approval | User explicitly instructed: “এন্ট্রি টাইপটাইপ ওয়ান কে রোল হিসাবে এড করে ফেলো” |
| Approval Date | 2026-12-26 |
| Effective Version | 5.0 |
| Status | ACTIVE — approved Rule; implementation pending overall Rule Book completion |

**Scope boundaries**
1. Entry Type 1-এর Demand Entry Proximal Line-এর সামান্য উপরে; Demand Stop-loss Distal Line-এর সামান্য নিচে।
2. Supply-এর ক্ষেত্রে Entry ও Stop-loss placement Demand-এর বিপরীতমুখী।
3. এটি Set & Forget পদ্ধতি; Type 2 বা Type 3-এর মতো Zone-এর ভেতরে Candle Close / পরবর্তী Candle Open / Zone Departure Confirmation অপেক্ষা করার নিয়ম এতে নেই।
4. ENT-01 কেবল TQ-CORE-001 অনুযায়ী Trade Qualified setup-এ প্রয়োগযোগ্য; Optional Technical Points দিয়ে Core 7/7 ঘাটতি পূরণ করা যাবে না।
5. “সামান্য” Price Buffer-এর নির্দিষ্ট Tick/পরিমাণ, Gap-এর কারণে Entry অতিক্রম করে Open হওয়া, এবং বাস্তব order-fill handling এখনো নির্ধারিত নয়।
6. এই Rule Technical Points, Freshness scoring, Zone Strength, Core 7/7 বা অন্য কোনো qualification gate পরিবর্তন করে না।


### RM-PS-001 — Risk-Based Position Sizing Formula

| Field | Details |
|---|---|
| Rule ID | RM-PS-001 |
| Rule Title | Risk-Based Position Sizing / Quantity Calculation |
| Exact Rule | প্রতিটি Trade-এর Quantity নির্ধারণ করতে প্রথমে Risk per Trade Amount হিসাব করতে হবে। Episode 10-এর বর্ণিত 1% Capital Risk অনুযায়ী Risk per Trade Amount = Trading Capital × 1%। এরপর Quantity = Risk per Trade Amount ÷ |Entry Price − Stop-loss Price|। অর্থাৎ, Quantity = (Trading Capital × 0.01) ÷ |Entry Price − Stop-loss Price|। |
| Scope | Equity Cash Trading-এ Entry ও Stop-loss নির্ধারণের পর Risk-based position sizing / share quantity calculation |
| Rationale / Source | Episode 10 — “Risk Management in Stock Market”; Position Sizing 15:10 onward; Risk-per-Trade quantity formula 17:18–18:00 |
| Impact | Entry ও Stop-loss-এর মধ্যবর্তী Price Distance অনুযায়ী Quantity নির্ধারণ করে, যাতে নির্ধারিত Risk Amount-এর সঙ্গে সম্ভাব্য Stop-loss loss সামঞ্জস্যপূর্ণ থাকে। Stop-loss distance বেশি হলে Quantity কমবে; distance কম হলে Quantity বাড়বে। |
| Risk Basis | Episode 10-এর উদাহরণে Capital-এর 1% হলো Risk per Trade-এর ভিত্তি। 1.5% ও 2% আলাদা progression / risk-category হিসেবে আলোচিত; এই Rule সেগুলোকে স্বয়ংক্রিয়ভাবে সক্রিয় করে না। |
| Boundary | Formula-টি Entry ও Stop-loss-এর Price Difference ব্যবহার করে; Brokerage, fees, slippage, gap-through-stop, lot-size / board-lot rounding, liquidity এবং বাস্তব fill-price adjustment এই Formula-তে অন্তর্ভুক্ত নয়। Quantity গণনার ফল পূর্ণ Share-এ নামানোর operational convention ও এসব অতিরিক্ত খরচের treatment আলাদা specification / validation-এর বিষয়। |
| Approval | User explicitly instructed: “রোল বুকে অ্যাড করে দাও” following the request to bring the Episode 10 Risk Management formula into the Rule Book. |
| Approval Date | 2026-12-26 |
| Effective Version | 5.1 |
| Status | ACTIVE — approved Rule; implementation pending overall Rule Book completion |

**Formula**

\[
\text{Risk per Trade Amount}=\text{Trading Capital}\times 1\%
\]

\[
\text{Quantity}=\frac{\text{Risk per Trade Amount}}{|\text{Entry Price}-\text{Stop-loss Price}|}
\]

**Scope boundaries**
1. Quantity হিসাবের আগে Entry Price এবং Stop-loss Price নির্ধারিত থাকতে হবে।
2. Demand ও Supply—উভয় Trade-এর ক্ষেত্রে Entry ও Stop-loss-এর absolute Price Difference ব্যবহার করতে হবে।
3. Risk per Trade Amount হলো সর্বোচ্চ পরিকল্পিত Stop-loss Risk; বাস্তব Gap, Slippage বা execution-এর কারণে প্রকৃত ক্ষতি বেশি হতে পারে।
4. এই Rule Entry Type, Zone Qualification, Core 7/7, Freshness, Strength বা Technical Points পরিবর্তন করে না।
5. এই Rule কোনো নির্দিষ্ট Risk–Reward minimum, monthly trade limit, বা 1.5% / 2% Risk Category স্বয়ংক্রিয়ভাবে অনুমোদন করে না; সেগুলো আলাদা Rule Review-এর বিষয়।
