# DSE Smart Money Monitor — Engine Rules & Bypass Policy
**Document ID:** DSE-SMC-ERP-001  
**Version:** 0.1 (Draft for approval)  
**Status:** Rule specification draft — not yet executable/live-trading authorization  
**Prepared:** 2026-12-24

---

## 1. উদ্দেশ্য

এই ডকুমেন্টটি DSE Smart Money Monitor-এর Technical Points Engine এবং পরবর্তী Trading Setup/Signal Engine তৈরির আগে একটি অভিন্ন Rulebook নির্ধারণ করবে। এতে থাকবে:

1. Engine-এর কাজের ক্রম ও সিদ্ধান্তের স্তর;
2. অনুমোদিত ১৩-পয়েন্ট Technical Points scoring;
3. Hard Block, Soft Warning এবং Conditional Bypass;
4. কোন অবস্থায় উচ্চ স্কোর থাকা সত্ত্বেও Setup বাতিল/স্থগিত হবে;
5. কোন নিয়ম কখনো bypass করা যাবে না;
6. Research-only ধারণাকে Production Rule-এ নেওয়ার অনুমোদন প্রক্রিয়া।

**গুরুত্বপূর্ণ:** এই সংস্করণ একটি draft specification। যেসব সংখ্যাগত threshold, score cutoff, risk limit বা execution parameter পূর্বে অনুমোদিত নয়, সেগুলো এখানে বানিয়ে নির্ধারণ করা হয়নি। সেগুলো DSE data validation ও ব্যবহারকারীর অনুমোদনের পর আলাদা configuration-এ স্থির হবে।

## 2. Engine-এর মূল নীতি

- Demand/Supply এবং Top-down Market Structure হবে মূল বিশ্লেষণ কাঠামো।
- Technical Points হলো setup quality assessment; এটি একা Buy/Sell instruction নয়।
- Hard risk/data/structure failure-কে কোনো score দিয়ে ঢেকে রাখা যাবে না।
- Higher-timeframe context, zone origin, freshness, strength, trend ও execution timeframe একসঙ্গে বিবেচিত হবে।
- Episode research থেকে পাওয়া ধারণা সরাসরি production-এ যাবে না; আগে DSE-তে backtest ও validation লাগবে।
- Engine-এর প্রতিটি সিদ্ধান্তের সঙ্গে কারণ, timeframe, candle/date reference, rule ID এবং data-quality status সংরক্ষণ করতে হবে।
- Historical analysis-এ future candle বা future confirmation ব্যবহার করে অতীতের signal তৈরি করা যাবে না (look-ahead নিষিদ্ধ)।

## 3. Engine-এর সিদ্ধান্তের ধাপ

Engine-কে নিচের ক্রমে কাজ করতে হবে:

1. **Data Validation Gate** — প্রয়োজনীয় OHLCV ও metadata নির্ভরযোগ্য কি না।
2. **Universe/Eligibility Gate** — symbol বর্তমানে analysis-এর জন্য eligible কি না।
3. **Market Structure & Top-down Context** — External/Internal structure, BOS, CHoCH, MSS, swing/protected levels এবং HTF Demand/Supply।
4. **Zone Qualification** — zone type, origin, strength, freshness, tests, achievement ও invalidation।
5. **Hard Bypass/Block Checks** — কোনো বাধ্যতামূলক নিষেধাজ্ঞা আছে কি না।
6. **Technical Points Calculation** — অনুমোদিত ১৩-পয়েন্ট স্কোর।
7. **Soft Warning & Research Context** — LOTL, trap risk, pattern label, indicator confluence ইত্যাদি।
8. **Execution/Risk Validation** — entry, structural stop, available room, reward-to-risk এবং execution feasibility।
9. **Final Classification** — BLOCKED / INVALID / WATCH / QUALIFIED / RESEARCH_ONLY / INSUFFICIENT_DATA।
10. **Audit Log** — score breakdown, blocked rules, warnings, data references ও engine version।

কোনো পরবর্তী ধাপ আগের ধাপের Hard Block বাতিল করতে পারবে না।

## 4. অনুমোদিত Technical Points — সর্বোচ্চ ১৩

**সর্বোচ্চ স্কোর ১৩। নতুন কোনো category যোগ করে এই সীমা বাড়ানো যাবে না।**

| Category | অনুমোদিত স্কোর |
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
| **Total** | **13** |

### 4.1 Scoring restrictions

- প্রতিটি category তার নির্ধারিত সর্বোচ্চ সীমার বেশি পাবে না।
- কোনো missing/unknown value-কে স্বয়ংক্রিয়ভাবে positive score দেওয়া যাবে না।
- Data না থাকলে 0 দিয়ে quality failure বোঝানো যাবে না; প্রয়োজনে score-কে incomplete দেখাতে হবে এবং status হবে INSUFFICIENT_DATA।
- একই evidence একাধিক category-তে double-count করা যাবে না।
- score calculation-এর সঙ্গে প্রতিটি point-এর কারণ/প্রমাণ রাখতে হবে।
- score threshold (যেমন কত স্কোরে Watch বা Qualified) এই draft-এ স্থির করা হয়নি; আলাদা অনুমোদন প্রয়োজন।
- RSI category সর্বোচ্চ ১ পয়েন্টই থাকবে।
- Stochastic-এর জন্য আলাদা point নেই; ১৩-পয়েন্ট maximum অপরিবর্তিত।

### 4.2 Category boundaries

- **Strength (0–2):** zone/price departure-এর গুণমান; নির্দিষ্ট measurable criteria পরে অনুমোদন করতে হবে।
- **Base Candle (0–2):** base structure ও candle-origin quality; duplicate evidence নয়।
- **Freshness (0–3):** zone কতবার এবং কীভাবে test/consume হয়েছে তা বিবেচনা করবে।
- **MLTFA (0–1):** multi-timeframe alignment/context।
- **EMA 20 (0–1):** বিদ্যমান project rule অনুযায়ী; নতুন Episode 19 rule হিসেবে কোনো অতিরিক্ত EMA condition যোগ নয়।
- **RSI (0–1):** valid Demand/Supply setup-এর supplementary confirmation। RSI divergence বিবেচ্য হতে পারে; indicator একা trade trigger নয়।
- **Sector Support (0–1):** sector/index context; stock-এর নিজস্ব structure-এর বিকল্প নয়।
- **Origin (0–1):** relevant origin এবং প্রয়োজন হলে backside/hidden origin review।
- **Trend (0–1):** prevailing trend ও higher-timeframe trend conflict।

এই category-গুলোর বিস্তারিত numerical scoring rubric আলাদা অনুমোদিত scoring specification-এ স্থির করতে হবে। এই নথি নিজে অজানা threshold তৈরি করছে না।

## 5. Bypass ও Block Policy — সংজ্ঞা

এই প্রকল্পে **Bypass** বলতে কোনো rule check এড়িয়ে যাওয়া বা একটি setup-কে স্বাভাবিক score-based flow থেকে আলাদা status-এ পাঠানো বোঝায়। Bypass মানে ঝুঁকি উপেক্ষা করে trade অনুমোদন নয়।

তিনটি স্তর থাকবে:

- **HARD BLOCK:** Setup বাতিল/নিষিদ্ধ। Score বা অন্য indicator দিয়ে bypass করা যাবে না।
- **SOFT WARNING:** Setup বাতিল নয়; সতর্কতা, কম confidence বা manual review প্রয়োজন হতে পারে। Warning মুছে ফেলা যাবে না।
- **CONDITIONAL BYPASS:** নির্দিষ্ট, লিখিত ও অনুমোদিত শর্তে কেবল কোনো optional filter এড়িয়ে যাওয়া যাবে। Hard Block কখনো conditional bypass-এর আওতায় পড়বে না।

## 6. HARD BLOCK — বাধ্যতামূলক No-Trade / No-Score conditions

নিচের যেকোনো একটি সত্য হলে Engine setup-কে BLOCKED, INVALID অথবা INSUFFICIENT_DATA করবে। ১৩/১৩ স্কোর হলেও এই বাধা উঠবে না।

### HB-01 — Invalid বা অবিশ্বস্ত data
- OHLCV candle malformed, duplicate বা logically impossible হলে সংশ্লিষ্ট data validation না হওয়া পর্যন্ত setup block।
- Required timeframe data অনুপস্থিত/অসম্পূর্ণ হলে সেই timeframe-নির্ভর সিদ্ধান্ত তৈরি করা যাবে না।
- Source conflict বা unresolved corporate-action metadata analysis-কে প্রভাবিত করলে সংশ্লিষ্ট symbol/period review ছাড়া qualified signal নয়।
- Engine কখনো missing candle নিজে থেকে বানাবে না, forward-fill করবে না বা অনুমানভিত্তিক OHLCV তৈরি করবে না।

### HB-02 — Zone invalidation
- Demand/Supply zone-এর অনুমোদিত invalidation condition পূরণ হলে সেই zone-কে active setup হিসেবে ব্যবহার করা যাবে না।
- Invalidation-এর সংজ্ঞা (wick/close/structural break) আলাদা zone specification-এ নির্ধারিত হবে; Engine নিজে থেকে নিয়ম বদলাবে না।
- Invalidated zone-কে score বা indicator দিয়ে পুনরায় valid করা যাবে না।

### HB-03 — Structural stop নির্ধারণ করা যাচ্ছে না
- Valid structural boundary নির্ধারণ করা না গেলে setup qualified হবে না।
- LOTL Demand হলে stop boundary সম্পূর্ণ merged structure-এর নিচে; LOTL Supply হলে সম্পূর্ণ merged structure-এর উপরে নির্ধারণ করতে হবে।
- Hidden/backside origin stop-কে প্রভাবিত করতে পারে—এটি unresolved থাকলে tighter convenient stop ব্যবহার করে trade qualify করা যাবে না।

### HB-04 — Risk/Reward execution gate ব্যর্থ
- Structural stop, সম্ভাব্য entry, target বা বাস্তবসম্মত reward-to-risk হিসাব করা না গেলে qualified setup নয়।
- Risk limit বা minimum reward-to-risk threshold ভবিষ্যতে অনুমোদিত configuration থেকে আসবে; অজানা threshold hard-code করা যাবে না।
- Entry miss হওয়ার পর price chase করে আগের setup-কে valid দেখানো যাবে না।
- Stop distance লুকাতে zone boundary বা entry price কৃত্রিমভাবে পরিবর্তন করা যাবে না।

### HB-05 — Higher-timeframe opposing zone conflict
- Entry-এর সামনে/কাছে শক্তিশালী opposing HTF Demand/Supply থাকলে setup স্বয়ংক্রিয়ভাবে qualified হবে না।
- Available room ও target feasibility যাচাই করতে হবে।
- Conflict সমাধান না হলে WATCH/REVIEW বা BLOCKED status; শুধু lower-timeframe candle বা high score দিয়ে override নয়।
- Counter-trend trade কেবল আলাদা, স্পষ্টভাবে অনুমোদিত strategy category ও পৃথক backtest থাকলে বিবেচ্য।

### HB-06 — Look-ahead / future-data contamination
- Signal timestamp-এর পরে পাওয়া candle, zone confirmation, disclosure বা indicator value signal তৈরিতে ব্যবহার করা যাবে না।
- Future data ব্যবহার ধরা পড়লে সংশ্লিষ্ট backtest/signal invalid।

### HB-07 — Ineligible symbol / market status
- Universe registry-তে symbol excluded/delisted বা analysis-এর জন্য নিষিদ্ধ status-এ থাকলে স্বাভাবিক qualified signal নয়।
- Suspended বা trading halt status-এ execution signal স্থগিত থাকবে।
- Status/eligibility metadata অনুপস্থিত হলে review ছাড়া qualified signal নয়।

## 7. SOFT WARNING — score বাতিল না করে সতর্কতা

নিচের বিষয়গুলো warning/review flag তৈরি করবে; এগুলো একা hard block নয়, তবে execution/risk gate-এ প্রভাব ফেলতে পারে:

- **SW-01:** Bull Trap risk — local breakout-এর সামনে HTF Supply সক্রিয়।
- **SW-02:** Bear Trap risk — local support breakdown-এর নিচে HTF Demand সক্রিয়।
- **SW-03:** LOTL candidate — nearby zones; merge rationale ও full boundary যাচাই প্রয়োজন।
- **SW-04:** Backside/hidden origin candidate — lower timeframe origin higher timeframe candle-এর আড়ালে থাকতে পারে।
- **SW-05:** Repeated testing — test count/depth ও reaction strength নথিভুক্ত করতে হবে; প্রতিটি test-কে fixed penalty দেওয়া যাবে না যতক্ষণ না validated।
- **SW-06:** Pattern-only setup — Head & Shoulders, Double Top, Flag, Triangle, Trendline বা breakout নাম একা signal নয়।
- **SW-07:** RSI divergence / Stochastic confluence — valid zone ছাড়া কোনো signal নয়; supplementary only।
- **SW-08:** Sector/index support mismatch — sector context stock-এর নিজস্ব structure override করতে পারবে না।
- **SW-09:** HTF/LTF trend disagreement — counter-trend exposure আলাদা করে চিহ্নিত।
- **SW-10:** Low liquidity / spread / price-limit / execution uncertainty — বাস্তব execution review দরকার; numeric limits আলাদা approval-এ নির্ধারিত হবে।

## 8. CONDITIONAL BYPASS — সীমিত অনুমতি

নিচের optional filters ভবিষ্যতে bypass করা যেতে পারে, কিন্তু কেবল explicit configuration ও audit log সহ:

1. **Optional indicator confirmation bypass:** RSI/Stochastic data অনুপস্থিত হলে indicator confirmation বাদ দিয়ে core zone/structure analysis চালানো যেতে পারে; তবে RSI point-কে positive ধরে নেওয়া যাবে না। Score incomplete/adjusted হিসেবে দেখাতে হবে।
2. **Optional pattern label bypass:** Pattern recognition module ব্যর্থ হলেও Demand/Supply core analysis চলতে পারে; pattern label ছাড়া setup ব্যাখ্যা করা যাবে।
3. **Optional LOTL merge bypass:** দুইটি level-এর merge evidence অনিশ্চিত হলে জোর করে merge নয়; প্রতিটি zone আলাদাভাবে evaluate হবে এবং ambiguity flag থাকবে।
4. **Optional sector data bypass:** Sector data অনুপস্থিত হলে Sector Support point positive হবে না; অন্য core analysis চলতে পারে, তবে sector context unknown দেখাতে হবে।
5. **Optional news context bypass:** News feed unavailable হলে price/structure engine চলতে পারে; news sentiment-কে neutral বা positive ধরে নেওয়া যাবে না এবং news module status unavailable দেখাতে হবে।

**কোনো conditional bypass কখনো HB-01 থেকে HB-07-এর Hard Block অতিক্রম করতে পারবে না।** Bypass-এর কারণ, operator/configuration, সময়, affected rule এবং ফলাফল audit log-এ থাকবে। Manual bypass-এর জন্য ব্যবহারকারীর explicit approval এবং পরবর্তী review record লাগবে।

## 9. Episode 19 থেকে অন্তর্ভুক্ত Research Rules

এগুলো Engine-এ প্রথমে non-scoring research/context হিসেবে থাকবে:

### 9.1 LOTL
- কাছাকাছি Demand/Supply level আগে আলাদাভাবে identify করতে হবে।
- origin, movement, achievement, freshness ও timeframe দেখে merge করা হবে।
- একই rally/drop থেকে এসেছে ধরে নেওয়া যাবে না।
- Merged Demand-এর structural stop নিচের সম্পূর্ণ boundary-এর নিচে; merged Supply-এর stop উপরের সম্পূর্ণ boundary-এর উপরে।
- Upper/Lower/Middle/Split entry-এর কোনোটি universal default নয়; comparative DSE backtest দরকার।

### 9.2 Market traps
- Bull Trap: breakout-এর সামনে সক্রিয় Supply ও দুর্বল underlying structure পরীক্ষা।
- Bear Trap: breakdown-এর নিচে Demand বা hidden origin আছে কি না পরীক্ষা।
- Trap flag নিজে trade signal নয়।

### 9.3 Conventional patterns
- Support/Resistance, Head & Shoulders, Double/Triple Top-Bottom, Cup & Handle, Flag, Pennant, Channel, Triangle ও Trendline কেবল descriptive label।
- Pattern target guaranteed নয়; পরবর্তী relevant Demand/Supply zone ও available room বেশি গুরুত্বপূর্ণ।
- Pattern label-এর জন্য আলাদা Technical Point নেই।

### 9.4 RSI / Stochastic
- RSI ও Stochastic আলাদা আলাদা score পাবে না।
- অনুমোদিত ১৩-point maximum ও RSI-এর সর্বোচ্চ ১-point ceiling অপরিবর্তিত।
- দুই indicator একসঙ্গে থাকলেও নতুন point তৈরি হবে না।
- Valid Demand/Supply setup ছাড়া indicator reading trade trigger নয়।
- Implementation যদি বিদ্যমান RSI point-এর সংজ্ঞা না বদলে combined confluence ধরতে না পারে, তাহলে দুটিকে non-scoring research flag হিসেবেই রাখতে হবে।

### 9.5 Trailing Stop Loss
Episode 19 পূর্ণ trailing algorithm, trigger, step size বা exit timeframe দেয় না। তাই এই episode থেকে কোনো trailing stop rule তৈরি করা যাবে না। আলাদা source/research ও approval লাগবে।

## 10. Engine output contract

প্রতিটি candidate setup-এর জন্য অন্তত নিচের output দিতে হবে:

- Symbol, signal date/time, data source ও data status
- Direction (Demand/long candidate অথবা Supply/short candidate)
- Setup timeframe ও relevant higher timeframes
- Zone ID, boundaries, origin, freshness, strength, tests, invalidation status
- Structure events (যেমন BOS/CHoCH/MSS) এবং তাদের candle references
- Score total / 13 এবং category-wise breakdown
- Hard Block rule IDs এবং block reasons
- Soft Warning IDs এবং explanation
- Conditional bypass applied? কোন rule, কেন, কার অনুমোদনে
- Proposed entry, structural stop, target, planned risk/reward — যদি হিসাবযোগ্য হয়
- Final status: INSUFFICIENT_DATA / BLOCKED / INVALID / WATCH / QUALIFIED / RESEARCH_ONLY
- Engine version, ruleset version ও calculation timestamp

Engine output-এ “Guaranteed”, “Sure Buy”, “Sure Sell” বা নিশ্চিত লাভের ভাষা ব্যবহার করা যাবে না।

## 11. DSE Validation ও Production Approval

প্রতিটি নতুন rule production-এ নেওয়ার আগে:

1. Rule-এর source episode/document ও exact rationale উল্লেখ করতে হবে।
2. Rule-কে deterministic এবং reproducible করতে হবে।
3. DSE historical OHLCV-তে point-in-time backtest করতে হবে।
4. Look-ahead ও survivorship bias পরীক্ষা করতে হবে।
5. Transaction cost, spread, slippage, price limits এবং বাস্তব fill assumption অন্তর্ভুক্ত করতে হবে।
6. In-sample ও out-of-sample ফল আলাদা দেখাতে হবে।
7. Sample size, expectancy, win/loss, drawdown, MFE/MAE এবং confidence interval রিপোর্ট করতে হবে।
8. Existing baseline-এর সঙ্গে তুলনা করতে হবে; নতুন rule incremental value যোগ করছে কি না যাচাই করতে হবে।
9. False positive, missed opportunity ও data failure আলাদা করে বিশ্লেষণ করতে হবে।
10. User approval ছাড়া production scoring/Hard Block rule পরিবর্তন করা যাবে না।

প্রতিটি rule-এর lifecycle:
**RESEARCH_ONLY → TESTING → VALIDATED → APPROVED → PRODUCTION**  
ব্যর্থ হলে: **REJECTED** বা **NEEDS_REVISION**।

## 12. যেসব বিষয় এখনো অনুমোদন বাকি

নিচের বিষয়গুলো ইচ্ছাকৃতভাবে স্থির করা হয়নি:

- ১৩-point score-এর প্রতিটি subcategory-র precise measurable rubric;
- WATCH/QUALIFIED status-এর minimum score;
- Minimum reward-to-risk;
- Per-trade ও aggregate risk limits;
- Liquidity/volume/spread thresholds;
- Zone invalidation-এর exact wick/close/structure definition;
- HTF opposing zone-এর distance/strength threshold;
- LOTL “nearby” distance threshold;
- Repeated test-এর measurable penalty;
- Counter-trend strategy eligibility;
- Trailing Stop Loss algorithm;
- Live order execution বা auto-trading permission।

এই বিষয়গুলো আলাদা সিদ্ধান্ত ও versioned configuration ছাড়া কোডে hard-code করা যাবে না।

## 13. বর্তমান প্রকল্প-সীমা

- Fundamental Analysis module অন্তর্ভুক্ত নয়।
- Holdings/Portfolio/Watchlist Management module অন্তর্ভুক্ত নয়।
- Technical Points maximum ১৩।
- Raw video transcript immutable থাকবে।
- Research document ও production rule আলাদা থাকবে।
- বর্তমান OHLCV storage policy Daily data-কেন্দ্রিক; intraday data উপস্থিত আছে ধরে নেওয়া যাবে না।
- Engine প্রথমে analysis/backtesting ও explainable signal classification দেবে; স্বয়ংক্রিয় order execution এই document দ্বারা অনুমোদিত নয়।

## 14. Approval record

| বিষয় | অবস্থা |
|---|---|
| ১৩-point category ও maximum | পূর্বে নির্ধারিত; এখানে সংরক্ষিত |
| Hard Block / Soft Warning / Conditional Bypass framework | Draft — user approval প্রয়োজন |
| Episode 19 research rules | Research-only boundary সংরক্ষিত |
| Numeric thresholds | Pending |
| Production engine implementation | এই document approval-এর পর |

**End of document — Version 0.1**
