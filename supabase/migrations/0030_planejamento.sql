-- =====================================================================
-- PLANEJAMENTO: modelos das escolas, planejamentos anuais (divididos em
-- períodos de N dias) e os planejamentos montados. Pode rodar mais de uma vez.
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
  first_send date not null,                      -- início do primeiro período
  interval_days int not null default 15 check (interval_days between 1 and 120),
  use_ai boolean not null default true,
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
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists plan_docs_routine_period on plan_docs (routine_id, period_from) where routine_id is not null;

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
