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


-- Per-symbol source revision. Any INSERT/UPDATE/DELETE on daily_candles
-- increments one revision per affected symbol. The app checks this small
-- revision row, not the full candle table, to detect any historical edit.
create table if not exists public.daily_candles_cache_revision (
    symbol text primary key,
    revision bigint not null default 1,
    updated_at timestamptz not null default now()
);

-- Seed a revision row for every symbol already in the permanent archive.
insert into public.daily_candles_cache_revision (symbol, revision)
select distinct upper(symbol), 1
from public.daily_candles
where symbol is not null
on conflict (symbol) do nothing;

create or replace function public.bump_daily_candles_cache_revision()
returns trigger language plpgsql as $$
begin
    if TG_OP = 'DELETE' then
        insert into public.daily_candles_cache_revision (symbol, revision, updated_at)
        select distinct upper(symbol), 1, now()
        from old_rows
        where symbol is not null
        on conflict (symbol) do update
            set revision = public.daily_candles_cache_revision.revision + 1,
                updated_at = now();
    else
        insert into public.daily_candles_cache_revision (symbol, revision, updated_at)
        select distinct upper(symbol), 1, now()
        from new_rows
        where symbol is not null
        on conflict (symbol) do update
            set revision = public.daily_candles_cache_revision.revision + 1,
                updated_at = now();
    end if;
    return null;
end;
$$;

drop trigger if exists daily_candles_cache_revision_insert on public.daily_candles;
create trigger daily_candles_cache_revision_insert
after insert on public.daily_candles
referencing new table as new_rows
for each statement execute function public.bump_daily_candles_cache_revision();

drop trigger if exists daily_candles_cache_revision_update on public.daily_candles;
create trigger daily_candles_cache_revision_update
after update on public.daily_candles
referencing new table as new_rows
for each statement execute function public.bump_daily_candles_cache_revision();

drop trigger if exists daily_candles_cache_revision_delete on public.daily_candles;
create trigger daily_candles_cache_revision_delete
after delete on public.daily_candles
referencing old table as old_rows
for each statement execute function public.bump_daily_candles_cache_revision();

alter table public.daily_candles_cache_revision enable row level security;
