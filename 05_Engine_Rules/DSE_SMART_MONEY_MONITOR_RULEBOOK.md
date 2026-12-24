# DSE Smart Money Monitor — Master Rulebook
**Document ID:** DSE-SMC-RB-001  
**Version:** 0.1  
**Status:** Draft for user approval  
**Prepared:** 2026-12-24  
**Purpose:** Production Engine development-এর আগে সব অনুমোদিত নীতি, scoring boundary, decision hierarchy, bypass এবং validation process এক জায়গায় নির্ধারণ করা।

> **গুরুত্বপূর্ণ:** এটি Engine-এর governing Rulebook-এর draft। এখানে পূর্বে নির্ধারিত project decisions অপরিবর্তিত রাখা হয়েছে। যেসব numerical threshold বা execution parameter এখনো নির্ধারিত হয়নি, সেগুলো অনুমান করে যোগ করা হয়নি। User approval ছাড়া কোনো Draft/Research rule Production rule হবে না।

---

# PART A — GOVERNANCE & ENGINE SCOPE

## 1. Rulebook-এর কর্তৃত্ব

1. Engine-এর code, configuration, dashboard ও backtest এই Rulebook-এর সঙ্গে সামঞ্জস্যপূর্ণ হতে হবে।
2. কোনো episode, indicator, chart pattern বা নতুন research note এই Rulebook-কে নীরবে পরিবর্তন করতে পারবে না।
3. Rule পরিবর্তনের আগে:
   - Rule ID ও বর্তমান wording উল্লেখ করতে হবে;
   - কেন পরিবর্তন দরকার তা লিখতে হবে;
   - DSE data-তে প্রভাব/পরীক্ষা দেখাতে হবে;
   - user approval নিতে হবে;
   - version ও change log update করতে হবে।
4. Research-only ধারণা production score, signal বা bypass-এ ব্যবহার করা যাবে না।
5. কোনো rule-এর status অস্পষ্ট হলে conservative status হবে REVIEW / RESEARCH_ONLY; নিজে থেকে অনুমোদিত ধরে নেওয়া যাবে না।

## 2. Project scope — অন্তর্ভুক্ত ও বাদ

### 2.1 অন্তর্ভুক্ত
- DSE share price ও validated OHLCV ভিত্তিক technical analysis।
- Complete SMC Market Structure: External/Internal structure, BOS, CHoCH, MSS, HH/HL/LH/LL, swing points, protected highs/lows।
- Demand/Supply zone analysis, origin, strength, freshness, achievement ও tests।
- Multi-timeframe / Top-down analysis।
- Approved 13-point Technical Points Engine।
- Risk, entry, structural stop, target ও reward-to-risk assessment — approved rules/configuration অনুযায়ী।
- News Intelligence: DSE disclosures/PSI, dividends, AGM, quarterly results, sector/news coverage, sentiment ও cautious impact context; source ও uncertainty স্পষ্টভাবে দেখাতে হবে।

### 2.2 স্পষ্টভাবে বাদ
- Fundamental Analysis module।
- Holdings, Portfolio ও Watchlist Management module।
- এই Rulebook থেকে স্বয়ংক্রিয় live order placement বা auto-trading authorization।
- Episode 19 থেকে অনুমান করে তৈরি কোনো Trailing Stop Loss algorithm।

## 3. Data governance

**DG-01 — Raw source preservation:** Raw OHLCV archive ও raw video transcript অপরিবর্তিত থাকবে। Analysis-ready copy-তে documented transformation করা যাবে; raw archive overwrite নয়।

**DG-02 — Data validation:** Duplicate, malformed বা logically inconsistent candle শনাক্ত হলে তা silently correct করা যাবে না। Invalid row reject/flag করতে হবে এবং source audit রাখতে হবে।

**DG-03 — Missing candles:** Missing candle বানানো, forward-fill বা অনুমান করে OHLCV তৈরি করা যাবে না। Gap candidate-কে confirmed missing candle বলা যাবে না যতক্ষণ source verification না হয়।

**DG-04 — Corporate actions:** Verified metadata ছাড়া face-value/corporate-action cutoff বা adjustment প্রয়োগ করা যাবে না। Symbol-specific effective date ব্যবহার করতে হবে; এক common cutoff সব share-এ প্রয়োগ নয়।

**DG-05 — Timeframe availability:** বর্তমানে project storage policy Daily OHLCV-কেন্দ্রিক। Intraday data আছে বলে ধরে নেওয়া যাবে না। কোনো timeframe-এর source data না থাকলে সেই timeframe-এর analysis INSUFFICIENT_DATA হবে।

**DG-06 — Point-in-time integrity:** Signal date-এ যা জানা সম্ভব ছিল শুধু তাই ব্যবহার করা যাবে। Future candle, later zone confirmation বা পরবর্তী disclosure অতীত signal-এ backfill করা যাবে না।

**DG-07 — Source transparency:** Data source, last update, validation status এবং missing-data warning UI ও audit log-এ দেখাতে হবে।

---

# PART B — ENGINE DECISION HIERARCHY

## 4. বাধ্যতামূলক processing order

Engine নিচের ক্রমে কাজ করবে। কোনো পরের ধাপ আগের Hard Block বাতিল করতে পারবে না।

1. Data Validation Gate
2. Symbol/Market Eligibility Gate
3. Market Structure Detection
4. Higher-timeframe Top-down Context
5. Demand/Supply Zone Qualification
6. Hard Block Checks
7. Technical Points Scoring (maximum 13)
8. Soft Warning / Research Context
9. Entry, Structural Stop, Target ও Risk/Reward feasibility
10. Final Status ও Explanation
11. Immutable Audit Event / Versioned Decision Record

## 5. Market structure rules

**MS-01 — Structure before signal:** BOS, CHoCH, MSS বা swing label একা trade signal নয়; Demand/Supply location ও broader context-এর সঙ্গে পড়তে হবে।

**MS-02 — External/Internal:** External ও Internal structure আলাদা label ও timeframe context-এ রাখতে হবে; একটিকে অন্যটির বিকল্প হিসেবে ব্যবহার নয়।

**MS-03 — Swing classification:** HH, HL, LH, LL নির্ধারণে confirmed swing logic ব্যবহার করতে হবে। Confirmation-এর পরে পাওয়া তথ্য দিয়ে আগের timestamp-এ signal তৈরি করা যাবে না।

**MS-04 — Protected levels:** Protected High/Low-এর status, source swing ও invalidation event record করতে হবে। Protected level ভাঙার সংজ্ঞা আলাদা approved structure specification-এ স্থির হবে।

**MS-05 — MSS:** Displacement-confirmed MSS-ই project-এর MSS candidate হিসেবে বিবেচ্য; শুধু minor pivot break-কে MSS বলা যাবে না। Exact displacement criteria versioned technical specification-এ নির্ধারিত হবে।

**MS-06 — Multi-timeframe:** Higher timeframe context আগে, execution timeframe পরে। Higher timeframe-এর opposing zone/structure উপেক্ষা করে lower timeframe signal qualify করা যাবে না।

**MS-07 — Data limitation:** যে timeframe-এর candle data নেই, সেখানে structure event fabricate বা interpolate করা যাবে না।

---

# PART C — DEMAND/SUPPLY ZONE RULES

## 6. Zone qualification

প্রতিটি zone-এর জন্য সংরক্ষণ করতে হবে:
- Unique Zone ID এবং symbol;
- Demand/Supply type;
- Source timeframe ও origin candle(s);
- Price boundaries;
- Creation timestamp ও confirmation timestamp;
- Departure/achievement characteristics;
- Freshness ও prior test count;
- Test depth/penetration (যদি পরিমাপযোগ্য);
- Active / tested / weakened / invalidated / uncertain status;
- Higher-timeframe context এবং evidence references।

**ZS-01 — Independent marking:** কাছাকাছি zone-গুলো আগে আলাদা করে identify করতে হবে; merge করার আগে প্রতিটির origin ও structure পরীক্ষা করতে হবে।

**ZS-02 — Freshness:** Freshness নির্ধারণে prior tests ও zone consumption বিবেচনা হবে। প্রতিটি test-এর জন্য fixed penalty এখনো অনুমোদিত নয়।

**ZS-03 — Strength/achievement:** Departure ও achievement-এর criteria versioned scoring specification-এ নির্ধারিত হবে। Visual impression একা reproducible score নয়।

**ZS-04 — Invalidation:** Zone invalidation-এর wick/close/structure rule এই draft-এ নির্দিষ্ট নয়। Approved definition ছাড়া Engine নিজের মতো করে boundary বা invalidation logic পরিবর্তন করবে না।

**ZS-05 — Origin review:** Hidden/backside বা lower-timeframe origin প্রাসঙ্গিক হলে flag করতে হবে। Hidden origin একটি structural possibility; প্রতিটি stop-out-এর নিশ্চিত ব্যাখ্যা নয়।

**ZS-06 — Repeated tests:** Test count, depth ও reaction record করতে হবে। Repeated tests zone দুর্বল করতে পারে; DSE validation ছাড়া deterministic penalty প্রয়োগ নয়।

## 7. LOTL rules — Episode 19 research

**LOTL-01:** দুই বা ততোধিক nearby Demand অথবা Supply level-কে সম্ভাব্য LOTL হিসেবে চিহ্নিত করা যায়।

**LOTL-02:** একই rally/drop থেকে তৈরি হয়েছে ধরে নেওয়া যাবে না। আলাদা origin ও movement পরীক্ষা করতে হবে।

**LOTL-03:** Merge কেবল documented structural rationale থাকলে। সন্দেহ থাকলে separate zones হিসেবেই evaluate হবে।

**LOTL-04:** Merged Demand-এর structural stop সম্পূর্ণ merged structure-এর নিচে; Merged Supply-এর structural stop সম্পূর্ণ merged structure-এর উপরে।

**LOTL-05:** Upper / Lower / Middle / Split entry কোনোটি universal default নয়। DSE backtest ও approved execution method ছাড়া preferred entry hard-code নয়।

**LOTL-06:** LOTL candidate detection প্রথমে non-scoring research/context feature। Existing 13-point category-র বাইরে LOTL-এর আলাদা point নেই।

---

# PART D — TECHNICAL POINTS ENGINE

## 8. Approved scorecard — maximum 13

| Category | Range / Maximum |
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

**TP-01:** Maximum score সর্বদা ১৩। নতুন category যোগ বা score ceiling বাড়ানো যাবে না, user approval ছাড়া।

**TP-02:** প্রতিটি category তার নির্ধারিত maximum অতিক্রম করতে পারবে না।

**TP-03:** Missing/unknown evidence positive point পাবে না। Missing data-কে quality score 0 হিসেবে ভুলভাবে ব্যাখ্যা না করে score completeness আলাদা দেখাতে হবে।

**TP-04:** একই evidence একাধিক category-তে double-count করা যাবে না।

**TP-05:** প্রতিটি point-এর reason, timeframe ও evidence reference দেখাতে হবে।

**TP-06:** Minimum score বা Qualified cutoff এখনো অনুমোদিত নয়। Research থেকে সংখ্যা কল্পনা করে বসানো যাবে না।

### 8.1 Category interpretation boundaries

- **Strength (0–2):** Zone/departure strength; exact measurable rubric pending approval।
- **Base Candle (0–2):** Base structure ও candle-origin quality; duplicate evidence নয়।
- **Freshness (0–3):** Previous tests ও consumption বিবেচনা।
- **MLTFA (0–1):** Multi-timeframe alignment/context।
- **EMA 20 (0–1):** Existing approved project definition অনুযায়ী; Episode 19 কোনো নতুন EMA rule যোগ করে না।
- **RSI (0–1):** Valid Demand/Supply setup-এ supplementary confirmation; divergence গবেষণাযোগ্য।
- **Sector Support (0–1):** Sector/index context; stock's own structure-এর বিকল্প নয়।
- **Origin (0–1):** Relevant origin এবং backside context review।
- **Trend (0–1):** Prevailing ও higher-timeframe trend context।

**TP-07 — Stochastic:** Stochastic-এর আলাদা score নেই। RSI ও Stochastic একত্রে থাকলেও দ্বিতীয় point তৈরি হবে না। Existing RSI point-এর approved definition-এ safely fit না করলে দুটিই non-scoring research flags থাকবে।

**TP-08 — Score is not a signal:** Score একা Buy/Sell, execution approval বা guaranteed outcome বোঝায় না।

---

# PART E — HARD BLOCK / NO-TRADE RULES

## 9. Hard Block policy

Hard Block মানে সংশ্লিষ্ট setup BLOCKED / INVALID / INSUFFICIENT_DATA হবে। ১৩/১৩ score, RSI, Stochastic, pattern বা manual preference দিয়ে Hard Block override করা যাবে না।

| Rule ID | Hard Block condition | Engine action |
|---|---|---|
| HB-01 | Required OHLCV invalid, malformed বা unresolved source conflict | INSUFFICIENT_DATA / BLOCKED |
| HB-02 | Zone approved invalidation condition পূরণ করেছে | INVALID |
| HB-03 | Structural stop/boundary নির্ধারণ করা যাচ্ছে না | BLOCKED |
| HB-04 | Approved risk/execution gate পূরণ হচ্ছে না | BLOCKED |
| HB-05 | Strong opposing HTF zone conflict unresolved; realistic room নেই | WATCH / BLOCKED |
| HB-06 | Look-ahead বা future-data contamination | INVALID |
| HB-07 | Symbol ineligible, delisted/excluded, suspended/halted | BLOCKED / INSUFFICIENT_DATA |
| HB-08 | Required timeframe/context অনুপস্থিত অথচ decision তার ওপর নির্ভরশীল | INSUFFICIENT_DATA |

### 9.1 Hard Block details

- Invalid OHLCV silently repair নয়।
- Invalidated zone score দিয়ে পুনরুজ্জীবিত নয়।
- Hidden origin stop boundary-কে প্রভাবিত করলে convenient tighter stop নয়।
- Risk limit ও minimum R:R কেবল approved config থেকে; অজানা মান hard-code নয়।
- HTF opposing zone conflict থাকলে শুধু lower timeframe candle দিয়ে override নয়।
- Backtest-এ future confirmation আগের entry-তে ব্যবহার নয়।
- Suspended/halted share-এর জন্য execution-ready signal নয়।

---

# PART F — SOFT WARNING & RESEARCH FLAGS

## 10. Soft Warning rules

Soft Warning নিজে Hard Block নয়; তবে explanation, review বা risk reassessment বাধ্যতামূলক হতে পারে।

| Rule ID | Warning | ব্যাখ্যা |
|---|---|---|
| SW-01 | Bull Trap risk | Breakout-এর সামনে active HTF Supply |
| SW-02 | Bear Trap risk | Breakdown-এর নিচে HTF Demand |
| SW-03 | LOTL candidate | Nearby levels; merge rationale প্রয়োজন |
| SW-04 | Backside origin candidate | Hidden/lower-timeframe origin সম্ভাবনা |
| SW-05 | Repeated tests | Test count/depth ও reaction quality দেখাতে হবে |
| SW-06 | Pattern-only | Pattern name একা signal নয় |
| SW-07 | Indicator divergence | RSI/Stochastic supplementary only |
| SW-08 | Sector mismatch | Sector context stock structure override করে না |
| SW-09 | HTF/LTF trend conflict | Trend disagreement স্পষ্ট দেখাতে হবে |
| SW-10 | Liquidity/spread/execution uncertainty | Execution review প্রয়োজন |
| SW-11 | News source uncertainty | News/sentiment heuristic; original disclosure যাচাই দরকার |
| SW-12 | Incomplete score | Required category evidence অনুপস্থিত |

Warnings লুকানো বা মুছে ফেলা যাবে না। User acknowledgement থাকলে সেটি audit log-এ রাখা যাবে; warning-এর মূল record থাকবে।

---

# PART G — BYPASS POLICY

## 11. Bypass-এর ধরন

- **No Bypass:** Hard Block কখনো bypass করা যাবে না।
- **Conditional Optional-Filter Bypass:** কেবল optional feature অনুপস্থিত/ব্যর্থ হলে core analysis চালানো যাবে; feature-টিকে positive ধরে নেওয়া যাবে না।
- **Manual Override:** Draft-এ production trade approval হিসেবে অনুমোদিত নয়। ভবিষ্যতে user approval ও explicit audit design ছাড়া যোগ করা যাবে না।

## 12. Conditional bypass matrix

| Bypass ID | Optional item | Allowed behaviour | Forbidden behaviour |
|---|---|---|---|
| BY-01 | RSI/Stochastic unavailable | Core zone/structure analysis চলতে পারে; indicator flag unavailable | RSI point positive ধরে নেওয়া |
| BY-02 | Pattern detector unavailable | Pattern label বাদ দিয়ে core analysis চলতে পারে | Pattern অনুমান করে তৈরি |
| BY-03 | LOTL merge ambiguous | Zones আলাদা evaluate হবে; ambiguity flag | জোর করে merge |
| BY-04 | Sector data unavailable | Core analysis চলতে পারে; Sector Support positive নয় | Sector support অনুমান |
| BY-05 | News feed unavailable | Price/structure analysis চলতে পারে; news status unavailable | Sentiment neutral/positive ধরে নেওয়া |
| BY-06 | Optional chart rendering unavailable | Backend analysis সম্ভব হলে text result রাখা যায় | Chart না থাকায় data/logic পরিবর্তন |

### 12.1 Bypass audit requirements

প্রতিটি bypass event-এ রাখতে হবে:
- Bypass ID ও affected rule;
- কারণ (missing data / module error / ambiguity);
- Symbol ও signal timestamp;
- কোন feature বাদ পড়েছে;
- Score completeness/adjustment;
- Configuration ও engine version;
- Initiator/approval identity, যেখানে প্রযোজ্য;
- Final classification।

**BY-07:** Conditional bypass কখনো HB-01–HB-08 override করবে না।  
**BY-08:** Bypass-এর ফলে বাদ পড়া feature-কে pass/positive দেখানো যাবে না।  
**BY-09:** Bypass করা setup-কে Qualified দেখানোর আগে approved score-completeness ও risk rules পূরণ করতে হবে; না হলে WATCH / INSUFFICIENT_DATA।

---

# PART H — STRATEGY, TRAPS & INDICATORS

## 13. Bull Trap / Bear Trap

**TR-01 — Bull Trap:** Local upside breakout-এর সামনে active HTF Supply, weak structure বা insufficient room আছে কি না পরীক্ষা। Breakout line cross একা confirmation নয়।

**TR-02 — Bear Trap:** Local support breakdown-এর নিচে HTF Demand বা hidden origin আছে কি না পরীক্ষা। Support break একা continuation proof নয়।

**TR-03:** Trap flag একটি warning/context label; standalone Buy/Sell signal নয়।

## 14. Conventional chart patterns

Support/Resistance, Head & Shoulders, Inverse Head & Shoulders, Double/Triple Top/Bottom, Cup & Handle, Flag, Pennant, Channel, Triangle ও Trendline descriptive labels মাত্র।

**PT-01:** Pattern name-এর জন্য আলাদা Technical Point নেই।  
**PT-02:** Pattern breakout বা measured target guaranteed নয়।  
**PT-03:** Underlying Demand/Supply, origin, test history, HTF conflict ও available room আগে evaluate হবে।  
**PT-04:** Pattern detector-এর ফল research/context হিসেবে রাখা হবে; validated incremental value ছাড়া production signal নয়।

## 15. RSI / Stochastic

**IN-01:** Indicator valid Demand/Supply setup-এর পরে supplementary confirmation হিসেবে দেখা যাবে।  
**IN-02:** RSI/Stochastic একা Buy/Sell trigger নয়।  
**IN-03:** Indicator reading execution timeframe-এ context হিসেবে দেখাতে হবে; timeframe mismatch স্পষ্ট করতে হবে।  
**IN-04:** RSI divergence reversal guarantee নয়।  
**IN-05:** Stochastic crossover lagging হতে পারে; mechanical crossover wait বা entry rule হিসেবে প্রয়োগ নয়, যদি না আলাদাভাবে validated/approved হয়।  
**IN-06:** RSI সর্বোচ্চ ১ existing point; Stochastic নতুন point নয়।

## 16. Trailing Stop Loss

Episode 19 trailing stop-এর ধারণা উল্লেখ করে, কিন্তু পূর্ণ algorithm, trigger, step size, timeframe বা exit rule দেয় না। তাই:
- Episode 19 থেকে trailing stop code করা যাবে না;
- আলাদা source/research ও DSE backtest লাগবে;
- user approval ছাড়া production exit rule হবে না।

---

# PART I — RISK & EXECUTION GATES

## 17. Entry / Stop / Target

**EX-01:** Entry approved execution method অনুযায়ী নির্ধারিত হবে।  
**EX-02:** Stop প্রকৃত structural invalidation boundary-এর বাইরে হবে; convenient nearby line নয়।  
**EX-03:** LOTL merged Demand/Supply হলে stop full merged boundary-এর বাইরে।  
**EX-04:** Target পরবর্তী relevant opposing Demand/Supply zone ও realistic available room বিবেচনায় নির্ধারিত হবে।  
**EX-05:** Missed entry-এর পরে price chase করে আগের setup qualify নয়।  
**EX-06:** Entry, stop, target বা risk calculation অনুপস্থিত হলে execution-ready Qualified status নয়।

### 17.1 Pending numerical risk configuration

নিচের মানগুলো এই Rulebook-এ নির্ধারিত নয়; আলাদা user-approved configuration প্রয়োজন:
- Per-trade maximum risk;
- Aggregate/concurrent risk cap;
- Minimum reward-to-risk;
- Liquidity/volume/spread thresholds;
- Slippage/transaction cost assumptions;
- Maximum stop distance;
- Entry expiry ও re-entry policy।

কোনো developer নিজের মতো করে এসব মান স্থির করতে পারবেন না।

---

# PART J — FINAL STATUS & OUTPUT

## 18. Standard final status

| Status | অর্থ |
|---|---|
| INSUFFICIENT_DATA | সিদ্ধান্তের জন্য প্রয়োজনীয় data/context নেই |
| BLOCKED | Hard Block আছে |
| INVALID | Zone/setup invalidated বা data integrity violation |
| WATCH | সম্ভাব্য setup; conflict/warning/review বাকি |
| QUALIFIED | সব approved gates পূরণ; analysis candidate, guaranteed trade নয় |
| RESEARCH_ONLY | Feature এখনো validated/approved production rule নয় |

**Qualified মানে guaranteed profit নয় এবং auto-order permission নয়।**

## 19. Required output fields

প্রতিটি setup record-এ অন্তত:
- Symbol, date/time, data source, data status;
- Direction ও setup/execution timeframe;
- Relevant higher timeframes;
- Zone ID, type, boundaries, origin, freshness, strength, tests ও status;
- Structure events: BOS/CHoCH/MSS, swing labels, protected levels ও candle references;
- Score total / 13 এবং category breakdown;
- Missing score evidence;
- Hard Block IDs/reasons;
- Soft Warning IDs/explanations;
- Bypass IDs, reason ও audit data;
- Entry, structural stop, target ও planned R:R, যদি নির্ধারণযোগ্য হয়;
- Final status;
- Engine version, Rulebook version, configuration version ও calculation timestamp।

---

# PART K — TESTING, RELEASE & CHANGE CONTROL

## 20. Rule lifecycle

প্রতিটি নতুন/পরিবর্তিত rule-এর lifecycle:

**RESEARCH_ONLY → TESTING → VALIDATED → USER_APPROVED → PRODUCTION**

ব্যর্থ/অসম্পূর্ণ হলে:
**REJECTED / NEEDS_REVISION / ON_HOLD**

কোনো rule testing পাস করলেই স্বয়ংক্রিয়ভাবে Production হবে না; user approval বাধ্যতামূলক।

## 21. DSE backtesting minimum requirements

- Point-in-time zone/structure marking;
- Look-ahead ও survivorship bias পরীক্ষা;
- In-sample এবং out-of-sample separation;
- Realistic fill, spread, slippage, transaction cost ও price-limit assumptions;
- Sample size ও coverage;
- Expectancy, win rate, average win/loss, drawdown;
- MFE/MAE এবং confidence intervals;
- False positive, missed setup ও data failure review;
- Existing baseline-এর সঙ্গে incremental value comparison;
- Long/short এবং market regime আলাদা ফলাফল;
- Rule version ও test dataset hash/period সংরক্ষণ।

Indian-market lecture examples DSE performance evidence নয়।

## 22. Approval gates before coding

Engine coding শুরু করার আগে user-এর approval প্রয়োজন:
1. Rulebook-এর Hard Block / Soft Warning / Bypass framework;
2. ১৩-point category boundaries ও detailed scoring rubric;
3. Minimum score / Watch / Qualified cutoff;
4. Zone invalidation definition;
5. Structural stop and execution policy;
6. Per-trade ও aggregate risk configuration;
7. Minimum reward-to-risk;
8. Liquidity/spread thresholds;
9. Counter-trend setup policy;
10. News/sector optionality ও score treatment।

এই pending items-এর জন্য Engine-এ placeholder configuration থাকতে পারে, কিন্তু অনুমানভিত্তিক default নয়।

## 23. Change log

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-24 | Initial Master Rulebook draft; project constraints, 13-point score, structure/zone rules, hard blocks, warnings, bypass policy ও validation lifecycle consolidated |

---

**End of Rulebook — Version 0.1 (Draft for user approval)**

**Related document:** [ENGINE_RULES_AND_BYPASS_POLICY.md](ENGINE_RULES_AND_BYPASS_POLICY.md) — detailed rule and bypass policy reference.

---

# PART L — TWO-BOOK RULE GOVERNANCE

The project maintains two living rule registers. These are the operational source of truth for rule status:

1. **Applied Rule Book** — [APPLIED_RULE_BOOK.md](APPLIED_RULE_BOOK.md): only currently approved/applied rules and confirmed project decisions.
2. **Rejected Rule Book** — [REJECTED_RULE_BOOK.md](REJECTED_RULE_BOOK.md): rejected, excluded, deferred, retired or not-authorized items, with reasons and conditions for reconsideration.

## Rule lifecycle and authority

- A research idea or draft proposal is not an Applied Rule.
- A rule becomes ACTIVE only after explicit user approval and an Applied Rule Book entry.
- A rule removed from active use must retain its history and be recorded in the Rejected Rule Book with the correct disposition; it must not simply be erased.
- Reconsidering an item in the Rejected Rule Book does not reactivate it. Approval and an Applied Rule Book update are required.
- Each rule must have a unique ID, exact wording, rationale/source, status, effective date/version, approval record and change history.
- When documents conflict, the latest explicitly approved Applied Rule Book entry governs current implementation. Pending or draft sections in this Master Rulebook do not silently override it.
- Code/configuration changes must reference the applicable Rule ID and ruleset version.

## Change control

For every ADD / AMEND / SUSPEND / RETIRE request, preserve the previous wording, record the reason and evidence, assess score/risk/bypass/data impact, obtain user approval, update both relevant registers, and commit the change with a clear Git message.

**The two books are living registers.** New rules and revisions should be added transparently; do not silently rewrite or delete rule history.
