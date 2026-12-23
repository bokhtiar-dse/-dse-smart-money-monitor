# Episode 03 — Trading Strategy Research
## Demand & Supply Zone Marking
Source: Episode 3 Hindi transcript, 45 pages.

## 1. What this episode contributes to a trading strategy
This episode teaches how to identify, classify, draw and assess Demand and Supply zones. It does **not** yet provide a complete trade-entry, stop-loss or target method. It should therefore be used as a zone-identification layer, not as a standalone trading system.

## 2. Candidate strategy workflow
1. Select a stock and timeframe.
2. Record CMP at the analysis time and draw a horizontal reference line.
3. For Demand, inspect left/down for an explosive upward move. For Supply, inspect left/up for an explosive downward move.
4. Confirm the full Leg-in + Base + Leg-out structure.
5. Classify the pattern:
   - DBR: Demand Reversal
   - RBR: Demand Continuation
   - RBD: Supply Reversal
   - DBD: Supply Continuation
6. Draw zone boundaries from all Base candles:
   - Demand: Proximal = highest Base Body; Distal = lowest Base Wick.
   - Supply: Proximal = lowest Base Body; Distal = highest Base Wick.
7. Evaluate the zone's Leg-out quality and relative strength.
8. Check price action after the first Leg-out:
   - No Proximal touch: Fresh.
   - Proximal touched: Tested; exclude under this lesson's current rule.
9. Record the result. If no qualifying Fresh zone exists, record “No Fresh Demand Zone” or “No Fresh Supply Zone”; do not fabricate one.

## 3. Interpreting zone quality
- Prefer a clearly explosive Leg-out over a weak/small departure.
- Multiple Leg-outs may indicate greater strength, but the episode supplies no numeric threshold.
- A complete pattern with a weak Leg-out may be structurally valid yet strategically poor.
- Reversal patterns are described as generally more powerful than continuation patterns in ordinary price action. This is a preliminary qualitative preference only; do not automatically rank every reversal above every continuation without backtesting.
- A zone's quality must be judged from the chart's actual behaviour.

## 4. Timeframe use
The episode practises Daily, Weekly, 60-minute and 15-minute charts. It warns that zone markings can differ between timeframes because candles aggregate different periods. A larger-timeframe base may become clearer on a smaller timeframe.

Strategy research should store each zone with its own timeframe. Do not copy Daily boundaries onto Weekly or intraday charts without recalculation.

## 5. Revisit and freshness logic
The lesson's current operational rule is conservative:
- First Leg-out establishes the reference point.
- Subsequent price touching the Proximal Line changes the zone to Tested.
- Tested zones are excluded from the current Fresh-zone approach.
- Freshness must be recalculated as new candles arrive; a zone that was Fresh historically can later become Tested.

The instructor mentions that lightly tested zones may be discussed later, but this episode does not authorize using them.

## 6. Practice tasks specified in the episode
- Bank Nifty: inspect Daily and Weekly charts for Demand and Supply zones.
- D-Mart: inspect Daily and Weekly charts; homework specifically asks for a Demand and a Supply zone on Daily.
- Kotak Bank: inspect the 60-minute chart after selecting a 30-day view; identify whatever Demand and Supply zones genuinely exist.
- Additional practice may use Nifty 50, Nifty 100, Nifty 200 or Nifty 500 constituents, across Daily, Weekly, Monthly, 60-minute and 15-minute timeframes.
- Submit clear, legible chart markings privately to the assigned Mentor rather than posting answers in the group.

## 7. What cannot yet be traded from this episode alone
This episode does not establish:
- The exact entry trigger at or near a zone.
- Whether entry is limit, confirmation-based or another order type.
- Stop-loss placement.
- Profit target or exit conditions.
- Position sizing, risk per trade or portfolio exposure.
- How to resolve overlapping zones or select one zone when several are present.
- Whether a Fresh zone should be traded without additional confirmation.
- How to handle gaps, news events or market regime changes comprehensively.

Do not convert the zone-marking lesson into an automatic buy/sell signal. Wait for the later entry, stop-loss and target lessons, then validate the combined rules with historical DSE data.

## 8. Suggested backtest record (research template)
For each candidate zone, record:
- Symbol, date/time detected, timeframe
- Demand/Supply and pattern type
- Leg-in, Base and Leg-out candle indices
- Proximal and Distal prices
- Base candle count
- Leg-out size/strength (define objective formula later)
- Fresh/Tested state and retest timestamp
- Whether price revisited the zone
- Subsequent maximum favourable/adverse excursion (only after a future test protocol is defined)
- Screenshot/source reference
- Outcome classification and notes

## 9. Research status
This is a faithful strategy-research extraction, not a final executable strategy. Entry, stop-loss, target, confirmation and risk-management rules must be sourced from later episodes and tested independently before implementation.