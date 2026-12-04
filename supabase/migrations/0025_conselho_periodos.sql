-- Conselho: período (de/até) do atestado médico e da gestante, por aluno e bimestre.
alter table student_observations add column if not exists periods jsonb not null default '{}'::jsonb;
