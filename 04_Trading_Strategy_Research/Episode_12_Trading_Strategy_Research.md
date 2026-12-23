# Episode 12 — Trading Strategy Research
## Moving Average and their Correlation

**Source:** `Hindi Moving Average and their Correlation _ Trading in the Zone _ Episode_ 12.docx`  
**Source length:** 53 pages  
**Research basis:** Complete Bangla translation, pages 1–53, checked against the original Hindi DOCX page sequence and source timestamps.  
**Status:** Strategy research reference; not a guaranteed method and not yet validated on DSE data.

## 1. Core strategy principle

Moving Averages and EMA 20/50 Crossovers are secondary context tools. The trader must first identify a valid Demand/Supply setup using the established top-down process. A Golden or Death Crossover may add optional confluence when it appears near the matching zone and on a relevant timeframe, but it must never replace Location, Trend, Execution, Closing quality, Stop-loss and target planning.

The episode rejects the conventional automatic rule “Buy on Golden Crossover and Sell on Death Crossover.” The averages lag price and may cross repeatedly during small fluctuations.

## 2. Top-down workflow

1. **Location:** identify the relevant Monthly/Quarterly and other higher-timeframe Demand/Supply zones.
2. **Trend:** determine the directional context on the selected higher/intermediate timeframe.
3. **Execution:** identify the actual lower-timeframe setup, its base, Leg-in/Leg-out, closing quality and entry area.
4. **Opposing zone:** identify whether a stronger higher-timeframe Supply/Demand zone blocks the trade or target path.
5. **Optional MA check:** only after the setup exists, inspect EMA 20/50 on the Execution Timeframe; optionally check Intermediate Timeframe.
6. **Decision:** take, wait or skip based on the original setup and risk plan. Crossover alone cannot create a trade.

The lecture's repeated instruction is to keep the usual Trade Setup approach unchanged and use Moving Average only as an optional extra.

## 3. When a crossover may add confluence

### 3.1 Long candidate
A Golden Crossover (EMA 20 crossing above EMA 50 in the episode's example) may be considered as optional extra context when:
- A valid Demand setup already exists.
- The crossover is in or near the relevant Demand Zone.
- It is reasonably close to the zone's Proximal/Distal area and Entry/Base/Leg-in/Leg-out structure.
- It appears on the Execution Timeframe, or optionally on the Intermediate Timeframe.
- The broader market condition is trending rather than sideways.
- Higher-timeframe Supply does not make the trade location or target path unacceptable.

### 3.2 Short candidate
A Death Crossover (EMA 20 crossing below EMA 50) may be considered as optional extra context when:
- A valid Supply setup already exists.
- The crossover is in or near the relevant Supply Zone.
- It is close to the relevant zone structure.
- It appears on the Execution Timeframe, or optionally on the Intermediate Timeframe.
- The broader market condition is trending rather than sideways.
- Higher-timeframe Demand does not make the short location unsafe.

The episode does not establish a numerical proximity threshold. Any measurable distance rule must be separately researched and tested.

## 4. When not to use the crossover

- **Sideways market:** averages can repeatedly intersect, creating false or rapidly reversing signals.
- **Crossover far from the zone:** it is not meaningful extra confirmation for that Demand/Supply setup.
- **No valid setup:** do not hunt for a crossover and then invent an entry.
- **Weak Execution:** crossover cannot repair a poor base, weak close or unclear entry.
- **Higher-timeframe conflict:** a lower-timeframe crossover does not override active higher-timeframe opposing Supply/Demand.
- **Unconfirmed candle:** a provisional intrabar intersection should not be represented as a completed crossover.
- **Crossover absent:** do not reject an otherwise valid setup solely because no crossover exists.

## 5. Entry discipline and aggressiveness

The episode discusses a crossover slightly above or below the relevant setup range and notes that an aggressive entry may sometimes be considered if the underlying Trade Setup itself permits it. This is not permission to enter aggressively merely because a Moving Average is nearby.

Practical interpretation:
- If the base setup is strong and the Location supports it, an aggressive entry may be studied as an alternative.
- If the setup is only average or Execution is weak, do not upgrade it solely because of a crossover.
- A slightly missed entry is acceptable; do not chase price.
- If price returns and a fresh valid Execution appears, reassess it from the top down.
- Keep Stop-loss at a structurally justified invalidation point. Page 46 mentions a slightly wider Stop-loss in a particular crossover/price relationship, but the source wording is not sufficiently clear to turn this into a fixed rule. Do not automate Stop-loss widening from that passage.

## 6. Do not use Golden/Death Crossover as automatic Buy/Sell or Exit

This is the episode's strongest strategic warning.

- Do not Buy automatically when Golden Crossover appears.
- Do not Sell automatically when Death Crossover appears.
- Do not square off a Long simply because Death Crossover appears.
- Do not reverse or re-enter automatically when Golden Crossover appears again.
- Do not use crossover as a trailing-stop method.

A small downward candle can produce Death Crossover, followed by a Golden Crossover on the next upward candle. A trader following each cross may sell low and buy back higher, or give back a substantial part of an open profit while waiting for a later crossover.

Use the already-defined trade management and invalidation rules. The episode points to a separate Trailing method as the appropriate way to manage an extended move, rather than treating EMA crossovers as trailing instructions.

## 7. Trade management and outcome discipline

The Q&A reinforces that once Entry, Stop-loss and Target have been planned, a trader should not automatically exit at break-even merely because price approached the target and then pulled back. The planned outcome may still be Target or Stop-loss; a single candle can move either way. This is not an instruction to ignore a changed setup or risk emergency—follow the predefined trade-management and invalidation plan rather than improvising from fear.

Trailing is described as a method to manage a trade when the maximum potential move is unknown and there is no nearby opposing Supply zone. The goal is to follow the move while protecting the trade, not to predict the final target. The detailed trailing rules are deferred to a later lesson and must not be invented from this episode.

## 8. Platform and chart workflow

- Use clear Demand/Supply colours and readable rectangle opacity so candles remain visible.
- Price Alerts can be attached to a zone or planned setup with a message describing why the stock is being monitored.
- Maintain a manageable stock list and review relevant setups rather than watching every crossover in the market.
- TradingView's multi-device synchronization is a workflow advantage described by the speaker; it is not a trading edge or evidence that its signals are more accurate.
- Platform-specific Price Alert limits mentioned in the Q&A are anecdotal and should not be hard-coded as universal limits.

## 9. Suggested strategy states for the software

These are explanatory states only, not trade commands:

- **Valid setup — no crossover:** original Demand/Supply setup remains eligible for normal review.
- **Optional confluence — Golden near Demand:** a Golden Crossover is near a valid Demand setup in a trending market.
- **Optional confluence — Death near Supply:** a Death Crossover is near a valid Supply setup in a trending market.
- **Crossover not relevant:** crossover is distant from the zone or appears in a sideways regime.
- **Higher-timeframe conflict:** a valid lower-timeframe setup faces active opposing higher-timeframe Supply/Demand.
- **Execution weak:** crossover exists but the underlying setup lacks sufficient execution quality.
- **No setup:** no valid Demand/Supply structure; do not create a trade from the crossover.
- **Wait for candle close:** crossover is provisional until the relevant candle closes.

The interface must explain which conditions triggered each label and must not display crossover labels as guaranteed Buy/Sell recommendations.

## 10. DSE backtesting and validation

1. Test on the approved DSE share universe; preserve marginal/non-marginal classification.
2. Use validated daily data and only add other timeframe data when its provenance and candle construction are verified.
3. Test Long and Short setups separately.
4. Compare the same setup class with and without a zone-aligned crossover.
5. Separate trending and sideways market regimes.
6. Compare Execution-Timeframe and Intermediate-Timeframe crossover cases.
7. Test zone proximity and candle-close confirmation without look-ahead.
8. Measure incremental expectancy, win rate, average R, drawdown, false crosses, whipsaw exits, missed entries and trade frequency.
9. Include fees, slippage, liquidity, gaps and DSE price-limit constraints.
10. Keep crossover outside the existing 13-point score unless the user explicitly approves a change after validation.
11. Do not implement crossover-based automatic entries, exits or trailing.

## 11. Conclusion

Episode 12 supports a disciplined, optional use of EMA 20/50 crossover as extra context near a matching Demand/Supply setup in a trending market. The normal top-down Trade Setup remains unchanged and always has priority. The crossover is not a standalone Buy/Sell signal, not a substitute for execution quality, and not an exit/trailing rule. Any DSE implementation must first demonstrate incremental value through backtesting.
