-- Planejamento: o padrão passa a ser UMA ficha por período (ex.: quinzenal),
-- juntando os conteúdos de todas as aulas. Quem quiser, escolhe "uma por aula".
alter table plan_routines alter column group_mode set default 'periodo';
update plan_routines set group_mode = 'periodo' where group_mode = 'dia';
