-- Run once in the Supabase SQL Editor.
create table public.admin_users (user_id uuid primary key references auth.users on delete cascade);
alter table public.admin_users enable row level security;

create function public.is_admin() returns boolean language sql stable security definer set search_path = ''
as $$ select exists (select 1 from public.admin_users where user_id = auth.uid()) $$;

create function public.touch() returns trigger language plpgsql as
$$ begin new.updated_at = now(); return new; end $$;

create table public.profile (
  singleton boolean not null unique default true check (singleton),
  full_name text not null, designation text not null, photo_path text, introduction text,
  github_url text check (github_url ~ '^https?://'), linkedin_url text check (linkedin_url ~ '^https?://'),
  contact_email text);
create table public.about_information (
  singleton boolean not null unique default true check (singleton),
  photo_path text, about_me text, education text, technical_skills text,
  areas_of_interest text, career_objectives text);
create table public.projects (
  name text not null check (length(trim(name)) > 0), image_path text not null,
  description text not null, project_url text not null check (project_url ~ '^https?://'));
create table public.publications (
  title text not null, description text not null, doi text not null unique check (doi ~ '^10\.\d{4,9}/\S+$'));
create table public.internships (
  organisation text not null, role text not null, duration text not null, description text not null,
  certificate_url text check (certificate_url ~ '^https?://'));
create table public.achievements (body text not null check (length(trim(body)) > 0));
create table public.messages (
  name text not null check (length(name) between 1 and 100),
  email text not null check (length(email) <= 254 and email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  subject text not null check (length(subject) between 1 and 200),
  body text not null check (length(body) between 1 and 5000),
  status text not null default 'new' check (status in ('new','read','replied')),
  notification_status text not null default 'pending' check (notification_status in ('pending','sent','failed')));
create table public.message_replies (
  body text not null, sent_at timestamptz,
  delivery_status text not null check (delivery_status in ('sent','failed')));

do $$ declare t text; begin
  foreach t in array array['profile','about_information','projects','publications','internships','achievements','messages','message_replies'] loop
    execute format('alter table public.%I add id uuid primary key default gen_random_uuid(),
      add created_at timestamptz not null default now(), add updated_at timestamptz not null default now()', t);
    execute format('create trigger touch before update on public.%I for each row execute function public.touch()', t);
    execute format('alter table public.%I enable row level security', t);
    execute format('revoke all on public.%I from anon, authenticated', t);
    execute format('grant select, insert, update, delete on public.%I to authenticated', t);
    execute format('create policy admin_all on public.%I to authenticated using (public.is_admin()) with check (public.is_admin())', t);
  end loop;
  foreach t in array array['profile','about_information','projects','publications','internships','achievements'] loop
    execute format('grant select on public.%I to anon', t);
    execute format('create policy public_read on public.%I for select using (true)', t);
  end loop;
end $$;

alter table public.message_replies add message_id uuid not null references public.messages on delete cascade;
create index on public.message_replies (message_id);
create index on public.messages (status, created_at desc);

grant insert (name, email, subject, body) on public.messages to anon;
create policy visitor_send on public.messages for insert to anon with check (status = 'new');

create function public.limit_messages() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if (select count(*) from public.messages where created_at > now() - interval '1 hour' and lower(email) = lower(new.email)) >= 5
     or (select count(*) from public.messages where created_at > now() - interval '1 hour') >= 30 then
    raise exception 'Too many messages. Please try again later.';
  end if;
  return new;
end $$;
create trigger limit_messages before insert on public.messages for each row execute function public.limit_messages();

insert into public.profile (full_name, designation) values ('Vakdevi Vallabhaneni', 'AI Engineer');
insert into public.about_information default values;

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
select b, b, true, 2097152, array['image/jpeg','image/png','image/webp'] from unnest(array['profile','projects']) b;
create policy admin_images on storage.objects to authenticated
  using (bucket_id in ('profile','projects') and public.is_admin())
  with check (bucket_id in ('profile','projects') and public.is_admin());
