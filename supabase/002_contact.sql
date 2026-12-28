-- Run once, after schema.sql.
grant insert (id) on public.messages to anon;

create function public.mark_notification(message_id uuid, ok boolean) returns void
language sql security definer set search_path = '' as $$
  update public.messages set notification_status = case when ok then 'sent' else 'failed' end
  where id = message_id and notification_status = 'pending' and created_at > now() - interval '5 minutes'
$$;
