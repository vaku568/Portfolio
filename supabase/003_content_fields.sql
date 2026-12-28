-- Run once, after schema.sql and 002_contact.sql. Keeps existing records.
begin;
alter table public.projects rename column project_url to github_url;
alter table public.projects
  add technologies text,
  add live_demo_url text check (live_demo_url ~ '^https?://'),
  add status text not null default 'Completed' check (status in ('Completed','In progress','Planned'));
alter table public.publications add publication_date date;
alter table public.internships add logo_path text;
alter table public.achievements add title text, add achieved_on date;
alter table public.achievements alter body drop not null;
update public.achievements set title = body, body = null;
alter table public.achievements alter title set not null;

do $$ declare t text; begin
  foreach t in array array['projects','publications','internships','achievements'] loop
    execute format('alter table public.%I add published boolean not null default true', t);
    execute format('drop policy public_read on public.%I', t);
    execute format('create policy public_read on public.%I for select to anon, authenticated using (published)', t);
  end loop;
end $$;
commit;
