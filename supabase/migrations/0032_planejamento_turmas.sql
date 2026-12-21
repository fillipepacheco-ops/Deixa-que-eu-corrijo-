-- Planejamento por turma: cada planejamento anual (e cada ficha) pode ser de uma turma.
alter table plan_routines add column if not exists class_id uuid references classes(id) on delete set null;
alter table plan_docs add column if not exists class_id uuid references classes(id) on delete set null;
create index if not exists plan_routines_class on plan_routines (class_id);
create index if not exists plan_docs_class on plan_docs (class_id);
