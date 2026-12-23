# Episode 6 — Price Action Behind the Candles
## Trading Strategy Research

**Source:** Hindi Price Action Behind the Candles — Trading in the Zone, Episode 6  
**Source length:** 59 pages  
**Derived from:** `02_Bangla_Translations/Episode_06_Bangla_Translation.md`  
**Status:** Strategy research framework; not a complete, backtested trading system or a recommendation to trade.

---

## 1. Strategy objective

Use candle closing behaviour, Demand/Supply strength, Origin, distribution, Garbage Area filtering and multi-timeframe context to select better-quality trade candidates. The central lesson is to avoid forcing trades from visually attractive but structurally weak patterns.

## 2. Market and timeframe context first

1. Start with the broader market/sector and higher-timeframe context.
2. Mark meaningful Weekly/Monthly Demand and Supply areas where relevant.
3. Check whether the current Daily structure is reacting inside a higher-timeframe zone.
4. If the Daily chart has no clean Origin or entry, inspect a smaller execution timeframe or a larger context timeframe.
5. Do not assume that a higher-timeframe zone must produce an immediate breakout; prolonged consolidation and buyer-seller battles can occur.

Higher-timeframe context supports the decision; it does not replace entry confirmation.

## 3. Candidate-zone selection

### Demand candidate
- Look for a meaningful rally/displacement from a clear Origin.
- Prefer a Leg-out close above the relevant Leg-in/Base range.
- Check whether the move has overcome nearby Supply or pending sellers.
- Be cautious when price only wicks above the reference level and closes back inside/below it.
- Assess whether the zone is a clean structure or part of a broad Garbage/Distribution area.

### Supply candidate
- Apply the reverse logic: meaningful drop/displacement from a clear Origin, with a bearish close below the relevant Leg-in/Base range.
- Check whether price has overcome nearby Demand/pending buyers.
- Avoid treating a weak drop from a congested Base cluster as a high-quality Supply zone.

### Do not force a setup
If there is no clear Origin, no meaningful displacement, or the whole area is Garbage, leave it unmarked. Missing a trade is not itself a loss.

## 4. Assess the strength of the opposing zone

- A Supply zone that has already driven price down has demonstrated selling response.
- A Demand zone that only rallies into that Supply has not yet demonstrated that it can overcome the sellers.
- If Demand pushes through the full relevant Supply range and closes above it, confidence in buyer strength improves.
- Apply the mirror test for Supply overcoming Demand.
- Do not assume the opposing zone is consumed simply because price touched or briefly pierced it.

This comparison helps avoid taking a trade solely because a Demand/Supply label appears on the chart.

## 5. Entry planning: broad zone versus Origin-based entry

The lesson describes a trade-off rather than one universally best entry.

### Broader/conservative zone entry
- A broader area may increase the chance that price reaches the planned entry.
- A wider zone can produce a larger stop distance and may reduce reward relative to the target.
- Define the stop and target before entry; do not widen risk just to make the trade fit.

### Narrow/Origin-based or Wick-to-Wick entry
- A narrower Origin-based entry may provide a tighter stop and better potential reward.
- Price may not retrace deeply enough, so the order can be missed.
- Use only when the Origin and structure are clear.
- Wick-to-Wick marking can be considered where justified by the actual movement; it is not mandatory for every structure.

### Aggressive versus conservative decision
- Choose the entry style based on zone quality, higher-timeframe opposing zones, clarity of Origin, stop distance and the likely reward.
- A strong nearby higher-timeframe Supply may justify waiting for a deeper/lower Demand entry.
- Do not be permanently conservative merely to avoid missing a trade; equally, do not become aggressive when the structure is unclear.

## 6. Stop-loss and target discipline

- Set the Stop-loss from the chosen structural level and calculate position risk before entering.
- If the Origin-based and broad-zone markings create very different stop distances, compare them with the available target.
- A wide Stop-loss can be controlled through position sizing, but it may still make the trade unattractive if the target is too close.
- A deeper entry may improve reward potential, but it also increases the chance that price never reaches the entry.
- Do not move a Stop-loss farther away after it is hit.
- Do not average down merely because the original zone looked strong.
- Do not risk all capital on one setup. Even a zone with several favourable conditions can fail.

The lesson's flood-mark analogy: moving the Stop-loss farther away does not remove the underlying risk; it only changes where the loss is recognised.

## 7. Distribution and timeframe switching

When price repeatedly Gap-up opens and forms Base Candles without clean directional displacement:
- Treat the area as a possible Distribution of Buying / buyer-seller contest.
- Do not assume that all buyers are concentrated at one price.
- The distributed buyers may lack unity; the outcome depends on the strength of subsequent selling/buying pressure.
- If the current timeframe offers no clear entry and stop, switch to a smaller or larger timeframe.
- Apply the same reasoning to Distribution of Selling.

## 8. Avoiding Garbage Area trades

Do not trade a pattern only because its candle sequence resembles DBR, DBD, RBR or RBD.

Avoid or downgrade a candidate when:
- The Leg-out cannot escape the Base range.
- There is no meaningful imbalance/displacement.
- Multiple Base Candles form one broad congested area.
- A supposed new zone remains inside the old Garbage/Consolidation range.
- The true Origin cannot be identified.
- The setup depends on arbitrary selection of one candle from a larger congested area.

If a structure is confusing, inspect another timeframe or skip it. Do not manufacture an entry.

## 9. Reactions are not proof of a high-quality setup

- A zone may create a small reaction or scalp opportunity without being a high-quality trade.
- A zone can react even when closing is not ideal, but that reaction does not prove the zone was strong.
- Judge quality from the complete context, not from one successful example.
- Good zones can fail when larger order flow overwhelms them.
- There is no 100% accurate zone or setup.

## 10. Practical pre-trade workflow

1. Identify market/sector and higher-timeframe context.
2. Mark only meaningful Demand/Supply areas.
3. Identify the complete Base/Leg-in range.
4. Check Leg-out closing and displacement.
5. Locate the true Origin of the move.
6. Check nearby opposing zones and pending-order areas.
7. Classify the area as clean, distributed, or Garbage.
8. Select broad or Origin-based entry and record why.
9. Calculate stop distance, position size and target/reward before entry.
10. If the chart is unclear or reward is inadequate, skip the trade.
11. Once in the trade, follow the pre-defined Stop-loss and risk rules.
12. Record the outcome and review whether the original structural reasoning was valid.

## 11. Post-trade review fields

For each tested setup, record:
- Share/symbol and date.
- Market/sector condition.
- Higher-timeframe zone/context.
- Demand or Supply direction.
- Base/Leg-in range and Leg-out closing.
- Displacement/imbalance evidence.
- Origin marking method (broad, narrow, Wick-to-Wick).
- Garbage/Distribution assessment.
- Opposing zone/pending-order context.
- Entry, Stop-loss, target and planned reward-to-risk.
- Whether entry was missed, filled, stopped or reached target.
- Maximum favourable/adverse excursion, if available.
- Screenshot and notes on rule adherence.

## 12. DSE Smart Money Monitor implementation cautions

- Convert qualitative concepts into explicit, testable rules before automation.
- Use only data available at the decision time; avoid future-candle leakage.
- Backtest on multiple DSE shares, including both marginal and non-marginal shares where applicable.
- Separate zone-quality evaluation from trade execution and risk sizing.
- Track missed entries as well as filled trades to measure the trade-off between broad and narrow entries.
- Include failed zones and no-trade examples in validation.
- Do not interpret this lesson as a buy/sell recommendation or as proof of profitability.

---

**Research status:** Episode 6 strategy framework extracted. Requires explicit rule definitions, DSE historical testing and forward validation before deployment.
