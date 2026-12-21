create table if not exists public.priority_symbols (
 symbol text primary key, created_at timestamptz not null default now()
);
create table if not exists public.daily_candles (
 symbol text not null, trade_date date not null,
 open double precision not null, high double precision not null,
 low double precision not null, close double precision not null,
 volume double precision not null default 0,
 updated_at timestamptz not null default now(),
 primary key(symbol,trade_date)
);
create index if not exists daily_candles_symbol_date_idx on public.daily_candles(symbol,trade_date);
