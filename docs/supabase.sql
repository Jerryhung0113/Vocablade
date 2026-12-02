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
