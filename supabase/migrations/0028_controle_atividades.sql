-- =====================================================================
-- CONTROLE DE ATIVIDADES (substitui a lista impressa de "+" e "−")
-- O professor cria um controle por turma e bimestre (ex.: "Caderno", 2 pontos),
-- lança as atividades e marca quem entregou. Nota = pontos × entregues ÷ atividades.
-- Usa as tabelas activities / activity_deliveries que já existiam (vazias).
-- Pode rodar mais de uma vez.
-- =====================================================================

create table if not exists activity_controls (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  class_id uuid not null references classes(id) on delete cascade,
  period text not null check (period ~ '^\d{4}-[1-4]$'), -- "2026-4" = 4º bimestre de 2026
  title text not null,
  points numeric(6,2) not null check (points >= 0 and points <= 1000),
  created_at timestamptz not null default now()
);
create index if not exists activity_controls_class_idx on activity_controls(class_id, period);

alter table activities add column if not exists control_id uuid references activity_controls(id) on delete cascade;
alter table activities add column if not exists position int not null default 0;
create index if not exists activities_control_idx on activities(control_id);

alter table activity_controls enable row level security;
drop policy if exists "somente o dono" on activity_controls;
create policy "somente o dono" on activity_controls
  for all using (owner_id = auth.uid()) with check (owner_id = auth.uid());

-- (activities e activity_deliveries já têm RLS "somente o dono")
alter table activities enable row level security;
alter table activity_deliveries enable row level security;

grant select, insert, update, delete on activity_controls, activities, activity_deliveries to authenticated;

-- Sem assinatura em dia, nada de ler/gravar (igual às outras tabelas do professor).
do $$
declare t text;
begin
  if exists (select 1 from pg_proc where proname = 'has_active_plan') then
    foreach t in array array['activity_controls','activities','activity_deliveries'] loop
      execute format('drop policy if exists "assinatura em dia" on %I', t);
      execute format('create policy "assinatura em dia" on %I as restrictive for all to authenticated
                      using (has_active_plan()) with check (has_active_plan())', t);
    end loop;
  end if;
end $$;
