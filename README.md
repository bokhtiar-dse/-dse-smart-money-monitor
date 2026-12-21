# DSE Smart Money Monitor

## Hybrid storage architecture
- GitHub: all application source code.
- Backblaze B2: compressed monthly Daily OHLCV archive for all DSE symbols.
- Supabase: fast copy for up to 20 selected priority symbols.
- Streamlit: dashboard and SMC analysis.

Backblaze B2 is the long-term archive source of truth. Supabase is a rebuildable fast copy.
The storage layer currently supports Daily OHLCV only, not intraday candles.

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
