-- Karry-No-Key accounts: run this in Supabase → SQL Editor → New query → Run.
-- Safe to run more than once: it only adds what's missing.

create table if not exists public.profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  display_name text,
  created_at timestamptz not null default now()
);
alter table public.profiles add column if not exists display_name text;

create table if not exists public.songs (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users (id) on delete cascade,
  title text not null,
  artist text not null,
  spotify_url text,
  source text not null default 'web',          -- 'web' or 'watch'
  created_at timestamptz not null default now()
);
alter table public.songs add column if not exists spotify_url text;
alter table public.songs add column if not exists source text not null default 'web';
create index if not exists songs_user_time on public.songs (user_id, created_at desc);

create table if not exists public.points (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users (id) on delete cascade,
  amount integer not null,
  reason text,                                   -- e.g. song_web, song_watch, game_intro_fast
  created_at timestamptz not null default now()
);
alter table public.points add column if not exists reason text;
create index if not exists points_user_time on public.points (user_id, created_at desc);

create table if not exists public.watch_links (
  watch text primary key,                        -- one row per watch
  user_id uuid not null references auth.users (id) on delete cascade,
  created_at timestamptz not null default now()
);

-- Row Level Security: everyone can only ever READ their own rows. Nobody can write from the
-- browser; all writes go through the Karry-No-Key server with the secret key.
alter table public.profiles    enable row level security;
alter table public.songs       enable row level security;
alter table public.points      enable row level security;
alter table public.watch_links enable row level security;

drop policy if exists "read own profile" on public.profiles;
create policy "read own profile" on public.profiles for select using (auth.uid() = id);
drop policy if exists "read own songs" on public.songs;
create policy "read own songs" on public.songs for select using (auth.uid() = user_id);
drop policy if exists "read own points" on public.points;
create policy "read own points" on public.points for select using (auth.uid() = user_id);
drop policy if exists "read own watch link" on public.watch_links;
create policy "read own watch link" on public.watch_links for select using (auth.uid() = user_id);
