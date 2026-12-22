-- Run this migration once in Supabase SQL Editor.
-- Existing daily_candles and priority_symbols tables are preserved.

create table if not exists public.share_universe (
    symbol text primary key,
    status text not null default 'active'
        check (status in ('active', 'suspended', 'excluded', 'delisted')),
    first_seen_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    note text
);

create index if not exists share_universe_status_symbol_idx
    on public.share_universe(status, symbol);

-- Keep updated_at current whenever a registry row changes.
create or replace function public.set_share_universe_updated_at()
returns trigger
language plpgsql
as $$
begin
    new.updated_at = now();
    return new;
end;
$$;

drop trigger if exists share_universe_updated_at on public.share_universe;
create trigger share_universe_updated_at
before update on public.share_universe
for each row execute function public.set_share_universe_updated_at();

-- This view reports physical size of the OHLCV table, including indexes and TOAST.
create or replace view public.daily_candles_storage_stats as
select
    (select count(*) from public.daily_candles) as total_rows,
    (select count(distinct symbol) from public.daily_candles) as total_symbols,
    pg_total_relation_size('public.daily_candles'::regclass)::bigint as total_bytes,
    pg_size_pretty(pg_total_relation_size('public.daily_candles'::regclass)) as total_size_pretty,
    case
        when (select count(*) from public.daily_candles) = 0 then 0
        else round(
            pg_total_relation_size('public.daily_candles'::regclass)::numeric
            / (select count(*) from public.daily_candles), 2
        )
    end as average_bytes_per_candle;

-- Compact per-symbol coverage index for resumable batch sync selection.
create or replace view public.daily_candles_symbol_stats as
select
    symbol,
    count(*)::bigint as candle_count,
    min(trade_date) as first_trade_date,
    max(trade_date) as last_trade_date
from public.daily_candles
group by symbol;

grant select on public.daily_candles_symbol_stats to service_role;

-- Do not enable public access to this view or table. The app uses its
-- server-side Supabase service-role key stored only in Streamlit Secrets.

-- The Streamlit server uses the service-role key. Grant only that server role
-- access to the new registry and metrics view.
grant select, insert, update, delete on public.share_universe to service_role;
grant select on public.daily_candles_storage_stats to service_role;


-- Per-symbol history completeness diagnostics. A gap over 3 calendar days
-- may contain a missing Bangladesh trading session; holidays must be reviewed.
create or replace view public.daily_candles_completeness_stats as
with ordered as (
    select
        symbol,
        trade_date,
        lag(trade_date) over (partition by symbol order by trade_date) as previous_trade_date
    from public.daily_candles
),
gaps as (
    select
        symbol,
        count(*) filter (
            where previous_trade_date is not null
              and trade_date - previous_trade_date > 3
        )::bigint as possible_gap_count,
        coalesce(max(trade_date - previous_trade_date), 0)::integer as max_calendar_gap_days
    from ordered
    group by symbol
)
select
    s.symbol,
    s.candle_count,
    s.first_trade_date,
    s.last_trade_date,
    coalesce(g.possible_gap_count, 0)::bigint as possible_gap_count,
    coalesce(g.max_calendar_gap_days, 0)::integer as max_calendar_gap_days
from public.daily_candles_symbol_stats s
left join gaps g on g.symbol = s.symbol;

grant select on public.daily_candles_completeness_stats to service_role;
