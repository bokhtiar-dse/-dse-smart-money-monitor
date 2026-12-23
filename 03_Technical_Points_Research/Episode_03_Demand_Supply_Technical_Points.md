# Episode 03 — Technical Points Research
## Demand & Supply Zone Marking
Source: Episode 3 Hindi transcript, 45 pages. This is an extraction of concepts explicitly taught in the episode, not a finalized scoring model.

## 1. Zone structure
A valid basic zone requires all three components:
- Leg-in: price movement/candles immediately to the left of the Base.
- Base: the consolidation/base candle(s).
- Leg-out: price movement/candles immediately to the right of the Base.

Minimum: one Leg-in, one Base and one Leg-out. Multiple Leg-ins, Base candles and Leg-outs are possible. If the Base is absent, do not force a zone. (02:06:02–02:07:26; 01:44:17–01:45:41)

## 2. Four zone patterns
| Zone | Pattern | Type |
|---|---|---|
| Demand | Drop–Base–Rally (DBR) | Reversal |
| Demand | Rally–Base–Rally (RBR) | Continuation |
| Supply | Rally–Base–Drop (RBD) | Reversal |
| Supply | Drop–Base–Drop (DBD) | Continuation |

Demand Leg-out is Green; Supply Leg-out is Red. Leg-in may be Green or Red. Left of Base is Leg-in; right of Base is Leg-out. (02:05:20–02:07:26)

## 3. Explosiveness and strength
- Leg-out should be an exciting/explosive move.
- A stronger/more explosive Leg-out generally indicates a stronger zone.
- Multiple Leg-outs may add strength.
- A structurally complete zone can still be poor if the Leg-out is small and has little achievement.
- The transcript discusses ordinary, strong and very strong buying/selling as a qualitative strength continuum; it does not define numeric thresholds. (02:03:13–02:04:38; 02:07:26–02:08:06)

## 4. Demand-zone marking rules
1. Draw a horizontal line at Current Market Price (CMP).
2. Look Left and Down for an explosive upward move / Green exciting candle.
3. Confirm Leg-in + Base + Leg-out.
4. Mark Base candles using:
   - Proximal = highest Body among all Base candles.
   - Distal = lowest Wick among all Base candles.
5. Check freshness after the first Leg-out. (01:38:39–01:41:26; 02:11:35–02:12:57)

## 5. Supply-zone marking rules
1. Draw a horizontal line at CMP.
2. Look Left and Up for an explosive downward move / Red exciting candle.
3. Confirm Leg-in + Base + Leg-out.
4. Mark Base candles using:
   - Proximal = lowest Body among all Base candles.
   - Distal = highest Wick among all Base candles.
5. Check freshness after the first Leg-out. (01:47:08–01:49:20; 02:14:19–02:15:41)

## 6. Freshness / Tested status
- Examine price action after the first Leg-out candle.
- If price does not subsequently touch the Proximal Line, the zone is Fresh.
- If price touches the Proximal Line and moves away, it is Tested.
- The lesson's current rule is to use Fresh zones and exclude Tested zones.
- A later candle or second Leg-out can also cause the Proximal Line to be touched; that still makes the zone Tested.
- Freshness is time-dependent: a zone may have been Fresh on an earlier date but become Tested after price revisits it.
- The lesson mentions possible future discussion of lightly tested zones but explicitly says not to apply that idea yet. (01:42:10–01:43:32; 01:49:20–01:52:53; 02:12:57–02:14:19)

## 7. Timeframe considerations
Daily, Weekly, Monthly and intraday charts may show different candle structures and zone boundaries. A zone unclear on a higher timeframe may become clearer on a smaller timeframe. Timeframe-specific markings should not be assumed identical. Practice examples include Daily, Weekly, 60-minute and 15-minute charts. (01:36:34–01:38:39; 02:07:26–02:08:06; 02:00:07–02:01:29)

## 8. Additional observations / cautions
- Use only completed historical price action to mark the left-side structure; future right-side price action is not yet known. (02:10:55–02:11:35)
- Do not invent a zone where one or more required components are missing.
- A stock/timeframe may have no Fresh Supply Zone or no Fresh Demand Zone. Absence is a valid finding. (01:49:20–01:50:42; 02:15:00–02:15:41)
- The lesson treats Gap Down as downward movement in an earlier example; special cases are deferred.
- The 50% body discussion is handled pragmatically in the examples; the lesson does not establish a fully formal numeric classifier for every borderline candle. (01:54:27–01:55:49)
- Reversal patterns are described as generally more powerful than continuation patterns under ordinary price action, but chart behaviour must determine actual strength. This is a qualitative teaching point, not an unconditional rule. (02:08:48–02:10:10)

## 9. Not established by this episode
Do not infer or implement from this episode alone:
- Numeric thresholds for “explosive” Leg-out.
- Entry trigger, stop-loss, target, risk/reward or position sizing.
- Rules for choosing among multiple fresh zones.
- Confirmation from sector, achievement, volume, EMA, RSI or other indicators.
- A numeric freshness score or zone-strength score.
- A rule to reuse Tested or lightly tested zones.

## 10. Candidate engine fields (research proposal, not yet validated)
- timeframe
- zone_type (Demand/Supply)
- pattern (DBR/RBR/RBD/DBD)
- leg_in_start/end
- base_start/end
- leg_out_start/end
- base_candle_count
- proximal_price
- distal_price
- leg_out_direction
- leg_out_strength (requires future measurable definition)
- freshness_status (Fresh/Tested)
- first_leg_out_time
- first_proximal_retest_time
- source_episode = 3

## Source note
All concepts above are extracted from Episode 3 pages 1–45. Timestamps refer to the source recording. Preserve this as research; do not treat qualitative teaching language as production-ready code until separately validated.