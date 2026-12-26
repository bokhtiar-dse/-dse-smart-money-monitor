# DSE Smart Money Monitor

## SMC Engine
- The active SMC analysis engine is the **Universal SMC Core** in `smc_core.py`.
- It provides causal confirmed market structure (BOS/CHoCH), Fair Value Gaps, EQH/EQL liquidity-pool diagnostics, Order Blocks, and Premium/Discount context.
- Experimental parameters such as EQH/EQL tolerance and rolling dealing-range lookback are configurable diagnostics, not universal or approved Rule Book thresholds.
- The former Custom SMC V2 and Traditional-vs-Custom Head-to-Head implementation has been removed. The Universal SMC Core is the single SMC analysis engine presented in the app.
- The separate legacy backtest pages remain research utilities and are not the active Universal SMC Engine.

## Hybrid storage architecture
- GitHub: all application source code.
- Backblaze B2: compressed monthly Daily OHLCV archive for all DSE symbols.
- Supabase: permanent validated daily OHLCV store for all active DSE symbols; symbol inclusion is controlled by a re-activatable universe registry.
- Streamlit: dashboard and SMC analysis.

Backblaze B2 remains the compressed archive/backup. Supabase is the primary query store for validated historical candles and incremental updates.
The storage layer currently supports Daily OHLCV only, not intraday candles.

## Historical data and corporate-action rules
- **Per-symbol face-value conversion rule:** If a listed share's face value was changed to Tk 10 from another denomination (for example, Tk 100 or Tk 1), exclude candles before that symbol's verified first trading/resumption date under the Tk 10 denomination from the analysis dataset.
- Do not apply one common cutoff date to every share. Shares that already had Tk 10 face value retain their available lifetime history.
- Add a conversion date only after checking a reliable source (prefer official DSE/company/BSEC documents or disclosures). Store the symbol, effective date, action type, verification status, source URL, and notes in `data/corporate_actions.csv`.
- Only rows marked `verified` are applied. Unverified or missing metadata must never trigger a cutoff; flag it for review instead.
- Preserve the original OHLCV archive in Backblaze B2. Apply the rule to a separate analysis-ready copy used by charts and SMC; never delete or rewrite pre-conversion archive candles.
- This face-value rule is not an automatic adjustment for bonus shares, rights issues, cash dividends, or other corporate actions. Those require separate verified rules and must not be inferred from a face-value change.
- Example already verified: SQURPHARMA analysis starts from 2011-12-04; earlier raw candles remain archived.

## Missing-candle recovery
- The app audits Sunday–Thursday date gaps between observed candles. Friday and Saturday are excluded; only holidays and share-specific suspensions recorded as `verified` in the metadata CSVs are classified as confirmed closures.
- A remaining gap is a **candidate**, not proof that a candle is missing: the share may have had no trade, or the source may not publish a candle for that date.
- Use **Recover Missing Candles from StockNow** for an on-demand full-history source re-check. The app adds only dates returned by StockNow that are absent from the current raw history, validates the merged OHLCV, and reruns verified corporate-action/suspension rules.
- Existing dates are preserved during recovery; the app does not invent candles or forward-fill OHLCV. If StockNow does not provide a date, it remains unresolved and should be checked against another reliable source.
- For a selected Priority Share, recovered history is upserted to Supabase. The recovery does not automatically rewrite the Backblaze archive; this avoids unexpected archive reads/writes and quota use.

## Setup
1. Create a Supabase Free project and run supabase_schema.sql in its SQL Editor.
2. Create a private Backblaze B2 bucket and an application key with read/write access to that bucket.
3. Add credentials to Streamlit Community Cloud -> App Settings -> Secrets, following .streamlit/secrets.toml.example. Use the S3 endpoint shown for your bucket's region.
4. Redeploy the Streamlit app.
5. Run `supabase_all_share_schema.sql` once in the Supabase SQL Editor to create the all-share registry and storage metrics view.
6. Open the app and run the SQURPHARMA Supabase storage test first. It reuses the B2 archive when available, validates candles, excludes invalid source rows without correcting them, and upserts by symbol/date.
7. After the test, build the controlled all-active-share backfill. Existing symbols will be incrementally refreshed from the latest StockNow batch; a full extraction is only used when no complete historical copy exists.

## Important
- Initial history population is per symbol; do not bulk download all 400 symbols in one run.
- Free quotas are not lifetime guarantees. This code does not enable paid billing automatically.
- Never commit actual API keys or service-role credentials to GitHub.
- If cloud credentials are absent, the app reports that cloud storage is not configured.

## Permanent all-share database policy
- Supabase stores valid raw daily OHLCV candles for all symbols marked active in the share universe registry.
- The registry supports `active`, `suspended`, `excluded`, and `delisted`. Changing status never deletes stored candles; excluded symbols can be reactivated later.
- Upsert key is `(symbol, trade_date)`, preventing duplicate daily candles.
- The first import should be tested with SQURPHARMA and its actual table-size increase measured before a broad backfill.
- Only newly available dates should be fetched during routine updates. Historical recovery is exceptional and must be audited.
- The app must not claim a symbol's history is complete until row/date coverage has been checked.

## SMC, chart performance, and news intelligence
- The SMC dashboard analyses available validated history for external/internal structure, BOS, CHoCH, displacement-confirmed MSS, swing classifications, protected levels, Order Blocks, Fair Value Gaps, liquidity pools/sweeps, premium/discount, and Daily/Weekly/Monthly context.
- Multi-timeframe structure and independent higher-timeframe zones use Streamlit caching so unchanged historical data is not recalculated on every UI rerun.
- Chart rendering is limited to a user-selected visible candle window (150–1,500; default 600). This is a display optimisation only: SMC calculations continue to use the full analysis history.
- News Intelligence discovers symbol and Bangladesh market headlines through Google News RSS, tags broad categories and keyword-based sentiment, and marks direct DSE/BSEC domain URLs when identifiable. It is not an official real-time DSE PSI API and does not replace checking the original DSE/BSEC/company disclosure. Sentiment and potential price relevance are informational heuristics, not forecasts.
- News results are cached for 15 minutes; use Refresh News for an on-demand refresh.

## Video Knowledge Library
The episode-based source and research index is maintained in [VIDEO_KNOWLEDGE_LIBRARY_INDEX.md](VIDEO_KNOWLEDGE_LIBRARY_INDEX.md). Processing progress and checkpoint history are maintained in [VIDEO_KNOWLEDGE_LIBRARY_PROGRESS.md](VIDEO_KNOWLEDGE_LIBRARY_PROGRESS.md).

Episode 10 (Risk Management in Stock Market) is complete:
- [Bangla Translation](02_Bangla_Translations/Episode_10_Bangla_Translation.md)
- [Technical Points Research](03_Technical_Points_Research/Episode_10_Technical_Points_Research.md)
- [Trading Strategy Research](04_Trading_Strategy_Research/Episode_10_Trading_Strategy_Research.md)

Raw Hindi source transcripts are preserved unchanged in ChatGPT Library. Research-derived rules remain candidates until validated with DSE data.

### Episode 16 — Sectoral Analysis
- [Complete Bangla Translation](02_Bangla_Translations/Episode_16_Bangla_Translation.md)
- [Technical Points Research](03_Technical_Points_Research/Episode_16_Technical_Points_Research.md)
- [Trading Strategy Research](04_Trading_Strategy_Research/Episode_16_Trading_Strategy_Research.md)
