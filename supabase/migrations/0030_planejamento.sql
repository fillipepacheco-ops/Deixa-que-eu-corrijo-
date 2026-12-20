-- =====================================================================
-- PLANEJAMENTO: modelos das escolas, rotinas automáticas (anual + envio
-- de 15 em 15 dias) e os planejamentos gerados. Pode rodar mais de uma vez.
-- =====================================================================

create table if not exists plan_templates (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  school_id uuid references schools(id) on delete set null,
  name text not null,
  pdf_base64 text not null,          -- o modelo da escola (PDF), intacto
  info jsonb not null,               -- onde escrever cada campo (detectado no upload)
  created_at timestamptz not null default now()
);

create table if not exists plan_routines (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  template_id uuid not null references plan_templates(id) on delete cascade,
  name text not null,
  annual_name text,
  defaults jsonb not null default '{}'::jsonb,   -- escola, professor, turma, livro...
  lessons jsonb not null default '[]'::jsonb,    -- aulas do planejamento anual
  group_mode text not null default 'dia' check (group_mode in ('dia', 'periodo')),
  first_send date not null,
  interval_days int not null default 15 check (interval_days between 1 and 120),
  next_send date not null,
  emails text not null default '',
  whatsapp text not null default '',
  auto_send boolean not null default true,
  use_ai boolean not null default true,
  active boolean not null default true,
  last_error text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists plan_docs (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  template_id uuid not null references plan_templates(id) on delete cascade,
  routine_id uuid references plan_routines(id) on delete cascade,
  title text not null default 'Planejamento',
  period_from date,
  period_to date,
  contents jsonb not null default '[]'::jsonb,   -- um item por planejamento (dia)
  status text not null default 'rascunho' check (status in ('rascunho', 'enviado', 'erro')),
  sent_at timestamptz,
  sent_to text,
  error text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists plan_docs_routine_period on plan_docs (routine_id, period_from) where routine_id is not null;
create index if not exists plan_routines_due on plan_routines (next_send) where active and auto_send;

drop trigger if exists trg_plan_routines_updated on plan_routines;
create trigger trg_plan_routines_updated before update on plan_routines for each row execute function set_updated_at();
drop trigger if exists trg_plan_docs_updated on plan_docs;
create trigger trg_plan_docs_updated before update on plan_docs for each row execute function set_updated_at();

do $$
declare t text;
begin
  foreach t in array array['plan_templates', 'plan_routines', 'plan_docs'] loop
    execute format('alter table %I enable row level security', t);
    execute format('drop policy if exists "somente o dono" on %I', t);
    execute format('create policy "somente o dono" on %I for all using (owner_id = auth.uid()) with check (owner_id = auth.uid())', t);
    execute format('grant select, insert, update, delete on %I to authenticated', t);
  end loop;
end $$;

-- ---------- Envio automático (Vercel Cron) ------------------------------
-- O cron não tem a sessão de nenhum professor: ele se identifica com uma chave
-- guardada aqui (ninguém lê esta tabela pela API) e só enxerga o necessário.
create table if not exists plan_cron_keys (key text primary key);
alter table plan_cron_keys enable row level security;
revoke all on plan_cron_keys from anon, authenticated;

create or replace function plan_cron_due(p_key text, p_today date)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare out jsonb;
begin
  if p_key is null or not exists (select 1 from plan_cron_keys where key = p_key) then
    raise exception 'chave inválida';
  end if;
  select coalesce(jsonb_agg(jsonb_build_object(
           'routine', to_jsonb(r) - 'lessons' || jsonb_build_object('lessons', r.lessons),
           'template', jsonb_build_object('pdf_base64', t.pdf_base64, 'info', t.info, 'name', t.name),
           'owner_email', u.email,
           'doc', (select to_jsonb(d) from plan_docs d where d.routine_id = r.id and d.period_from = r.next_send)
         )), '[]'::jsonb)
    into out
    from plan_routines r
    join plan_templates t on t.id = r.template_id
    join auth.users u on u.id = r.owner_id
   where r.active and r.auto_send and r.next_send <= p_today;
  return out;
end $$;

create or replace function plan_cron_done(
  p_key text, p_routine uuid, p_from date, p_to date, p_title text,
  p_contents jsonb, p_ok boolean, p_sent_to text, p_error text
) returns void
language plpgsql
security definer
set search_path = public
as $$
declare r plan_routines;
begin
  if p_key is null or not exists (select 1 from plan_cron_keys where key = p_key) then
    raise exception 'chave inválida';
  end if;
  select * into r from plan_routines where id = p_routine;
  if not found then return; end if;

  insert into plan_docs (owner_id, template_id, routine_id, title, period_from, period_to, contents, status, sent_at, sent_to, error)
  values (r.owner_id, r.template_id, r.id, p_title, p_from, p_to, p_contents,
          case when p_ok then 'enviado' else 'erro' end,
          case when p_ok then now() end, p_sent_to, p_error)
  on conflict (routine_id, period_from) where routine_id is not null do update
     set contents = case when plan_docs.status = 'rascunho' and jsonb_array_length(plan_docs.contents) > 0 then plan_docs.contents else excluded.contents end,
         status = excluded.status, sent_at = excluded.sent_at, sent_to = excluded.sent_to, error = excluded.error, title = excluded.title;

  if p_ok then
    update plan_routines
       set next_send = next_send + interval_days * ((greatest(current_date - next_send, 0) / interval_days) + 1),
           last_error = null
     where id = r.id;
  else
    update plan_routines set last_error = p_error where id = r.id;
  end if;
end $$;

revoke all on function plan_cron_due(text, date) from public;
revoke all on function plan_cron_done(text, uuid, date, date, text, jsonb, boolean, text, text) from public;
grant execute on function plan_cron_due(text, date) to anon, authenticated;
grant execute on function plan_cron_done(text, uuid, date, date, text, jsonb, boolean, text, text) to anon, authenticated;
