-- Conselho final: situação do aluno no bimestre (aprovado na recuperação / retido).
-- Vazio = ainda em recuperação (aguardando). Pode rodar mais de uma vez.
alter table student_observations add column if not exists situacao text;
alter table student_observations add column if not exists situacao_at timestamptz;
do $$ begin
  alter table student_observations add constraint student_observations_situacao_chk
    check (situacao is null or situacao in ('aprovado', 'retido'));
exception when duplicate_object then null; end $$;
