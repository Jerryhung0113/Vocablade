-- Vocablade cloud saves (Supabase project "vocablade", Tokyo). Already applied on 2026-12-02.
-- One row per player (guest or Google). Row level security: each player can only read and write their own row.
create table if not exists public.saves (
  user_id uuid primary key references auth.users(id) on delete cascade,
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now(),
  constraint saves_size check (pg_column_size(data) < 200000)
);
alter table public.saves enable row level security;
revoke all on public.saves from anon;
grant select, insert, update on public.saves to authenticated;
create policy "own save: read" on public.saves for select to authenticated
  using ((select auth.uid()) = user_id);
create policy "own save: create" on public.saves for insert to authenticated
  with check ((select auth.uid()) = user_id);
create policy "own save: update" on public.saves for update to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

-- Test version (beta/) uses its own table with the same rules, so testing never touches real saves.
create table if not exists public.saves_beta (like public.saves including all);
alter table public.saves_beta add constraint saves_beta_user_fk foreign key (user_id) references auth.users(id) on delete cascade;
alter table public.saves_beta enable row level security;
revoke all on public.saves_beta from anon;
grant select, insert, update on public.saves_beta to authenticated;
create policy "own save: read" on public.saves_beta for select to authenticated
  using ((select auth.uid()) = user_id);
create policy "own save: create" on public.saves_beta for insert to authenticated
  with check ((select auth.uid()) = user_id);
create policy "own save: update" on public.saves_beta for update to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

-- Player names (for the leaderboard). Shared by the test and live versions. Applied 2026-12-02.
create table if not exists public.profiles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  name text not null,
  updated_at timestamptz not null default now(),
  constraint profiles_name_len check (char_length(name) between 1 and 12),
  constraint profiles_name_clean check (name = btrim(name) and name !~ '[<>&"[:cntrl:]]')
);
create unique index if not exists profiles_name_unique on public.profiles (lower(name));
alter table public.profiles enable row level security;
revoke all on public.profiles from anon;
grant select, insert, update on public.profiles to authenticated;
create policy "names: everyone can read" on public.profiles for select to authenticated using (true);
create policy "names: set own" on public.profiles for insert to authenticated
  with check ((select auth.uid()) = user_id);
create policy "names: change own" on public.profiles for update to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

-- Daily player count. One row per player per day (Taiwan date) and version. Shared by the test and live versions. Applied 2026-12-03.
-- No foreign key on purpose: when idle guests are purged, the day's count stays.
create table if not exists public.plays (
  day date not null,
  user_id uuid not null default auth.uid(),
  env text not null default 'game' check (env in ('game','beta')),
  runs int not null default 1 check (runs between 0 and 100000),
  updated_at timestamptz not null default now(),
  primary key (day, user_id, env)
);
alter table public.plays enable row level security;
grant select, insert, update on public.plays to authenticated;
create policy plays_own_select on public.plays for select to authenticated using (auth.uid() = user_id);
create policy plays_own_insert on public.plays for insert to authenticated
  with check (auth.uid() = user_id and day between (now() at time zone 'Asia/Taipei')::date - 1 and (now() at time zone 'Asia/Taipei')::date + 1);
create policy plays_own_update on public.plays for update to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
-- Totals per day. security_invoker: a player asking through the game only ever sees their own rows; the dashboard sees everything.
create or replace view public.plays_daily with (security_invoker = true) as
  select day, env, count(*) as players, sum(runs) as runs from public.plays group by day, env order by day desc, env;
grant select on public.plays_daily to authenticated;

-- Admin dashboard (admin/index.html). Applied 2026-12-03.
-- "admins" lists who may read the report; nobody can read or change this table through the game. Add a row here (in the SQL editor) to give someone access.
create table if not exists public.admins (user_id uuid primary key);
alter table public.admins enable row level security;
revoke all on public.admins from anon, authenticated;
-- First admin: the Google-bound account named 米寶爸比.
-- insert into public.admins (user_id) select u.id from auth.users u join public.profiles p on p.user_id = u.id where not u.is_anonymous and p.name = '米寶爸比' on conflict do nothing;
-- admin_report(): one row of JSON with every account's record summary and the daily player counts. Raises 'not allowed' for anyone not in admins.
create or replace function public.admin_report() returns jsonb language plpgsql stable security definer set search_path = public as $fn$
begin
  if auth.uid() is null or not exists (select 1 from public.admins a where a.user_id = auth.uid()) then raise exception 'not allowed'; end if;
  return jsonb_build_object('at', now(),
   'users', (select coalesce(jsonb_agg(x order by x.last desc nulls last), '[]'::jsonb) from (
      select left(u.id::text, 8) as id, p.name, u.is_anonymous as guest, u.created_at as created, s.updated_at as last,
        (s.data->>'best')::numeric as best, (s.data->>'bestFloor')::numeric as floor, (s.data->>'endF')::numeric as endf,
        (s.data->>'runs')::numeric as runs, (s.data->>'wins')::numeric as wins, (s.data->>'correct')::numeric as correct, (s.data->>'bossKills')::numeric as bosses,
        -- 成語詩詞 pack: its own records live under data->'z' (added 2026-12-03). 'correct' and 'runs' above are totals of both packs.
        (s.data->'z'->>'best')::numeric as zbest, (s.data->'z'->>'bestFloor')::numeric as zfloor, (s.data->'z'->>'endF')::numeric as zendf,
        (s.data->'z'->>'wins')::numeric as zwins, (s.data->'z'->>'correct')::numeric as zcorrect,
        coalesce((s.data->>'gemE')::numeric, 0) - coalesce((s.data->>'gemS')::numeric, 0) as gems,
        (select count(*) from jsonb_object_keys(case when jsonb_typeof(s.data->'seenM')='object' then s.data->'seenM' else '{}'::jsonb end)) as mons,
        (select count(*) from jsonb_object_keys(case when jsonb_typeof(s.data->'seenR')='object' then s.data->'seenR' else '{}'::jsonb end)) as items,
        (select count(*) from jsonb_object_keys(case when jsonb_typeof(s.data->'wrong')='object' then s.data->'wrong' else '{}'::jsonb end)) as wrong,
        jsonb_typeof(s.data->'run')='object' as inrun
      from auth.users u left join public.profiles p on p.user_id = u.id left join public.saves s on s.user_id = u.id) x),
   'daily', (select coalesce(jsonb_agg(d order by d.day desc), '[]'::jsonb) from (select day, env, count(*) as players, sum(runs) as runs from public.plays where day > current_date - 60 group by day, env) d));
end $fn$;
revoke all on function public.admin_report() from public, anon;
grant execute on function public.admin_report() to authenticated;
