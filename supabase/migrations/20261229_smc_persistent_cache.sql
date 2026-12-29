-- Persistent compressed cache for reusable DSE analysis outputs.
-- Run once in Supabase Dashboard -> SQL Editor.
-- The app stores only the latest data-version per result type/symbol/timeframe/settings.
-- Historical candles remain the source of truth in public.daily_candles.

create table if not exists public.smc_persistent_cache (
    cache_key text primary key,
    cache_type text not null,
    symbol text not null default '*',
    timeframe text not null default 'ALL',
    data_hash text not null,
    settings_hash text not null default 'v1',
    payload_gzip_b64 text not null,
    payload_bytes bigint not null default 0 check (payload_bytes >= 0),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create index if not exists smc_persistent_cache_lookup_idx
    on public.smc_persistent_cache (cache_type, symbol, timeframe, updated_at desc);

create index if not exists smc_persistent_cache_updated_at_idx
    on public.smc_persistent_cache (updated_at desc);

create or replace function public.set_smc_persistent_cache_updated_at()
returns trigger language plpgsql as $$
begin
    new.updated_at = now();
    return new;
end;
$$;

drop trigger if exists smc_persistent_cache_updated_at on public.smc_persistent_cache;
create trigger smc_persistent_cache_updated_at
before update on public.smc_persistent_cache
for each row execute function public.set_smc_persistent_cache_updated_at();

-- The Python app accesses this table server-side using SUPABASE_KEY.
-- Keep it private; use the service-role key in Streamlit secrets as with the
-- existing server-side storage functions. No browser/iframe key exposure.
alter table public.smc_persistent_cache enable row level security;
