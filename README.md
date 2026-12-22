# DSE Smart Money Monitor

## Hybrid storage architecture
- GitHub: all application source code.
- Backblaze B2: compressed monthly Daily OHLCV archive for all DSE symbols.
- Supabase: fast copy for up to 20 selected priority symbols.
- Streamlit: dashboard and SMC analysis.

Backblaze B2 is the long-term archive source of truth. Supabase is a rebuildable fast copy.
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
5. Select up to 20 Priority Shares and save them in the app.
6. Load each symbol individually. Existing data is loaded from Supabase/B2. Only the latest 400 daily candles are checked for updates. A full StockNow history download happens only when no archive exists for that symbol.

## Important
- Initial history population is per symbol; do not bulk download all 400 symbols in one run.
- Free quotas are not lifetime guarantees. This code does not enable paid billing automatically.
- Never commit actual API keys or service-role credentials to GitHub.
- If cloud credentials are absent, the app reports that cloud storage is not configured.
