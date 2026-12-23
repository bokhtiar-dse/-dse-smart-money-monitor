# Episode 10 — Trading Strategy Research
## Risk Management, Position Sizing, Trade Selection and Rule-Based Execution

**Source:** `Hindi Risk Management in Stock Market _ Trading in the Zone _ Episode_ 10.docx`  
**Source length:** 59 pages  
**Research basis:** Complete Bangla translation (pages 1–59), checked against the Hindi source.  
**Status:** Strategy research extraction; not a guaranteed method and not yet validated on DSE data.

## 1. Purpose

This document converts the episode's risk-management and execution lessons into a structured strategy reference for the DSE Smart Money Monitor. The episode emphasizes that trade quality, quantity, stop distance, risk per trade, discipline and review matter more than arbitrary trade frequency.

## 2. Position sizing: calculate quantity from risk

The speaker rejects choosing a fixed quantity without considering the Entry–Stop distance.

**Long trade formula**

`Quantity = Risk Budget ÷ (Entry Price − Stop Loss Price)`

Example from the lecture's framework: Capital Tk 100,000; illustrative risk budget 1% = Tk 1,000. If Entry is Tk 983 and Stop is Tk 963, distance is Tk 20, so quantity is 50 shares (before fees, slippage and lot/market constraints).

If the stop distance widens, quantity falls. The monetary risk budget remains the same if the formula is followed.

**Short trade formula**

`Quantity = Risk Budget ÷ (Stop Loss Price − Entry Price)`

Use the correct positive distance and validate the short-sale mechanics available in the relevant market/instrument.

**Implementation notes**
- Risk budget is a user/configuration input, not an inferred guarantee.
- Quantity must be rounded down to a valid tradable quantity.
- Include brokerage, fees, spread, slippage and gap risk.
- If the required quantity cannot be traded safely, reduce risk or skip the trade.
- Do not widen the stop simply to increase quantity or improve a displayed reward ratio.

## 3. Risk per Trade and capital preservation

The speaker uses 1% of capital as a beginner example and discusses 1%–2% in later examples. He warns against risking a large fraction of capital on one trade.

Illustrative arithmetic:
- Capital Tk 100,000 × 1% = Tk 1,000 planned risk.
- Capital Tk 100,000 × 2% = Tk 2,000 planned risk.
- Three consecutive full losses at 1% of the original capital would represent approximately Tk 3,000 before compounding and costs; actual sequential risk changes if recalculated on current equity.

**Important:** The episode's percentages are instructor examples, not personalized recommendations or a guarantee that 1% or 2% is safe. The DSE project must allow explicit risk configuration and show the possible drawdown from consecutive losses.

## 4. Risk–Reward planning

The speaker repeatedly uses 2:1 Risk–Reward as a preferred illustrative baseline and discusses 3:1 or larger targets where chart structure permits.

Research rules:
1. Define the stop from technical invalidation, not from desired quantity.
2. Identify a realistic target from the next Supply/Demand area or relevant structure.
3. Calculate the actual R multiple after fees and realistic execution.
4. Do not force a distant target solely to display a high R:R.
5. Do not treat a 2:1 or 3:1 plan as proof that the trade will reach target.
6. Track planned R:R separately from realized R.

The lecture's 50%, 60% and 70% accuracy calculations contain OCR-unclear figures. They must not be reconstructed into a performance forecast. The speaker's claims about possible income and accuracy are not independently verified.

## 5. Pre-entry checklist

Before any trade:
- Is the Demand/Supply location valid and sufficiently high quality?
- Is the broader market supportive or adverse?
- Is the relevant sector supportive or adverse?
- Is the trend aligned with the trade direction?
- Has the correct timeframe workflow been completed?
- Is the current trend still valid at the actual arrival/entry time?
- Is the Entry level explicit?
- Is the Stop Loss level explicit and technically defensible?
- Is the target based on chart structure?
- Is the risk budget known?
- Has quantity been calculated from Entry–Stop distance?
- Is the expected R:R acceptable under the project's validated rules?
- Are liquidity, gap, spread and execution risks acceptable?
- Is the setup still valid, or has the planned entry already been missed?

If essential conditions are not met, mark “No Trade” rather than force an entry.

## 6. Entry discipline and post-entry rules

The speaker identifies recurring execution errors:
- Chasing price after a missed entry.
- Delaying entry until the price has moved and the stop distance becomes worse.
- Increasing quantity or averaging after entry.
- Moving the Stop Loss farther away.
- Refusing to exit after Stop Loss is hit.
- Changing the plan after hearing News, Rumours, TV commentary or another person's opinion.

**Research rules**
- Missed entry = missed trade; do not chase.
- Stop hit = exit according to the pre-defined rule.
- Do not average/increase quantity after entry as a loss-recovery method.
- Do not move the stop farther away after entry.
- Any allowed pre-entry revision requires recalculating quantity and risk.
- Record every deviation from the plan.

A gap or slippage may cause actual loss to exceed the planned amount. The project should display planned risk and realized risk separately.

## 7. Trade selection: quality over quantity

The speaker recommends a learning target of about 10 quality trades per month and a 100-trade practice/review sample. These are course recommendations, not a universal optimum or mandatory live-trading quota.

The strategic principle:
- Do not take a weak trade merely because time has been spent watching charts.
- Do not fill a monthly trade quota with low-quality setups.
- Do not accumulate several simultaneous positions without valid independent setups.
- A missed opportunity is preferable to a rule-breaking trade.
- Review a sufficiently broad sample across different market conditions before judging a strategy.

The speaker discusses 100 trades across market phases as a way to evaluate execution and strategy. The sample size is not a guarantee of statistical certainty; the project should also report confidence intervals, regime splits and out-of-sample results.

## 8. Capital allocation across trading styles

The speaker discourages rigidly dividing capital into fixed AIT/DIT/WIT/MIT buckets. His reasoning is that opportunities do not arrive evenly across styles; capital may remain unused in one bucket while another style has a valid setup.

Research interpretation:
- Do not reserve capital in arbitrary style silos by default.
- Allocate based on current valid setups and total portfolio risk.
- Avoid simultaneous positions that collectively exceed the configured risk budget.
- A position may use a large share of available cash because of its price/stop geometry, but this does not mean the monetary risk is larger if quantity is correctly calculated.
- Capital concentration and monetary stop risk are different measures; show both.
- Never use Margin as a workaround for inadequate capital or too many positions.

The speaker's statement that Margin is unnecessary is his course position. The DSE app's default simulation should assume no leverage; any leveraged instrument requires separate approval and risk modelling.

## 9. Trading style and learning sequence

The speaker suggests greater initial focus on WIT and MIT, while treating DIT/AIT as requiring more active attention and execution speed. This is his educational preference, not a proven universal hierarchy.

Practical learning workflow:
1. Understand chart and zone behaviour before increasing activity.
2. Start with a manageable stock sample.
3. Practise with low risk and a written rule set.
4. Record 100 quality setups/trades over time, not by rushing to meet a deadline.
5. Review the reasons for every Stop Loss and every deviation.
6. Increase the risk setting only after consistent rule adherence and evidence; do not increase risk merely after a winning streak.

The speaker says 1% can be used initially and 2% considered after consistent execution. These are examples from the lecture, not a personalized risk recommendation.

## 10. Multi-timeframe execution workflow

The episode's Q&A describes:
- **MIT:** mark the broader location.
- **WIT:** assess the Weekly trend.
- **DIT:** mark the Daily execution.
- **At arrival:** re-check the Weekly trend at the time price reaches the Daily execution area.

If the trend has materially changed, reassess or cancel the setup. A location marked earlier does not automatically remain valid forever.

The project should store the timestamp of each timeframe reading so that backtests do not use future information.

## 11. Options and short-trade caution

The speaker warns beginners not to use Futures Sell or Put Option Buy as a quick substitute for short cash-market opportunities. Price can remain sideways for a long time; Option Premium may decay during consolidation even if price initially reacts from a Demand/Supply area.

Strategy implications:
- Do not convert a cash-market setup into an Option signal automatically.
- Do not buy an Option solely because price reaches a zone.
- Time decay, expiry and sideways-market duration require separate analysis.
- The episode does not provide a complete Options framework; no Option engine rule should be implemented from this lesson alone.
- Beginner workflow should prioritize understanding Equity/Cash price action before considering complex derivatives.

## 12. Trade Journal and mistake prevention

For each trade, record:
- Symbol, sector and timeframe.
- Date/time, direction and trading style.
- Location/zone and context.
- Planned Entry, Stop, Target and quantity.
- Risk budget and planned R:R.
- Actual fill, actual exit and realized R.
- Stop hit / target hit / manual exit.
- Slippage, gap and liquidity conditions.
- Whether the rules were followed.
- Error category and corrective action.

Suggested error categories:
- Chased entry.
- Late entry / worsened R:R.
- Stop widened.
- Stop hit but no exit.
- Averaging after entry.
- News/rumour-driven plan change.
- HTF trend not rechecked.
- Weak location or zone quality.
- Forced trade / quota chasing.
- Incorrect quantity calculation.

The speaker's key behavioural instruction is to avoid repeating an identified mistake. A journal should distinguish a valid losing trade from an execution error; not every Stop Loss is proof that the setup was invalid.

## 13. Risk controls suitable for the DSE Monitor

Candidate controls for controlled testing:
1. Calculate quantity from the user-defined risk budget and Entry–Stop distance.
2. Reject setups without a defensible stop.
3. Warn when quantity or capital usage is unusually high.
4. Display both monetary risk and capital utilization.
5. Flag post-entry stop widening or averaging.
6. Flag entry after the planned level has been missed.
7. Revalidate Weekly trend when price reaches the Daily execution area.
8. Enforce a configurable maximum aggregate open risk.
9. Keep Margin/leverage disabled in default strategy simulation.
10. Provide a trade journal and error-review dashboard.
11. Track results by style and market regime.
12. Compare planned versus realized R after transaction costs.

These are proposed system controls and require user approval and DSE validation before production.

## 14. DSE-specific validation plan

Use the project's approved 16-share first-stage sample, preserving marginal/non-marginal group labels. Test:
- 1% and 2% risk settings as separate simulations, not recommendations.
- 2:1 and structure-based target plans.
- WIT/MIT versus DIT/AIT only where sufficient data exists.
- Consecutive loss sequences and maximum drawdown.
- Actual price gaps, spread, slippage, price limits and liquidity.
- Position utilization and total portfolio exposure.
- Rule-compliant versus rule-breaking trades.
- Results by market regime and sector.

Do not assume Indian-market examples or the speaker's personal results transfer to DSE.

## 15. Limitations and safeguards

- The episode does not establish a fully verified DSE trading edge.
- OCR-unclear calculation values are not reconstructed.
- The speaker's accuracy, return and capital-growth statements are attributed examples, not guarantees.
- Risk percentages must remain configurable and tested.
- Option time-decay discussion is conceptual, not a complete derivative strategy.
- Capital usage is not the same as monetary risk; display both.
- This research does not introduce Fundamental Analysis or Holdings/Watchlist Management.
- It does not alter the agreed 13-point Technical Points score.

## 16. Conclusion

Episode 10's central strategic lesson is to decide the technical stop first, calculate quantity from a fixed risk budget, select only quality setups, accept missed entries, exit when the stop is hit, avoid averaging and review every trade. Its 10-trade/month and 100-trade learning suggestions should be treated as course guidance, while all numeric risk and performance claims require independent DSE backtesting before use.
