-- Persistent chart drawings, isolated by share and timeframe.
-- Run once in Supabase Dashboard -> SQL Editor.
create table if not exists public.chart_drawings (
    symbol text not null,
    timeframe text not null,
    drawing_json jsonb not null default '[]'::jsonb,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    constraint chart_drawings_symbol_timeframe_pk primary key (symbol, timeframe),
    constraint chart_drawings_json_array check (jsonb_typeof(drawing_json) = 'array')
);

create index if not exists chart_drawings_updated_at_idx
    on public.chart_drawings (updated_at desc);

create or replace function public.set_chart_drawings_updated_at()
returns trigger language plpgsql as $$
begin
    new.updated_at = now();
    return new;
end;
$$;

drop trigger if exists chart_drawings_updated_at on public.chart_drawings;
create trigger chart_drawings_updated_at
before update on public.chart_drawings
for each row execute function public.set_chart_drawings_updated_at();

-- Access is through the server-side Supabase key configured in Streamlit secrets.
-- Do not expose the service-role key in browser code.
alter table public.chart_drawings enable row level security;
