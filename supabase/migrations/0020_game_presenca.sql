-- =====================================================================
-- MODO GAME — presença do celular do aluno
-- O celular avisa "estou aqui" a cada segundo. Quando o aluno vai para a
-- troca de apps, tela dividida, outro app ou apaga a tela, o sistema
-- congela a página e os avisos param: o telão percebe em ~4 s e bloqueia,
-- mesmo antes de o aluno voltar. Pode rodar mais de uma vez.
-- =====================================================================
alter table game_players add column if not exists last_seen timestamptz;

-- celular do aluno: "estou na tela do jogo"
create or replace function game_ping(p_player uuid, p_secret uuid)
returns void language sql security definer set search_path = public as $$
  update game_players set last_seen = now() where id = p_player and secret = p_secret;
$$;
grant execute on function game_ping(uuid, uuid) to anon, authenticated;

-- telão (professor dono do jogo): bloqueia quem parou de dar sinal durante a questão
create or replace function lock_absent_players(p_game uuid)
returns integer language plpgsql security definer set search_path = public as $$
declare
  g games;
  n integer;
begin
  select * into g from games where id = p_game and owner_id = auth.uid();
  if g.id is null then raise exception 'Sem permissão.'; end if;
  if g.status not in ('question', 'reveal')
     or coalesce(g.question_started_at, g.created_at) < now() - interval '40 minutes' then
    return 0;
  end if;
  update game_players
     set locked = true, violations = violations + 1
   where game_id = p_game
     and not locked
     and last_seen is not null
     and last_seen < now() - interval '4 seconds';
  get diagnostics n = row_count;
  return n;
end $$;
grant execute on function lock_absent_players(uuid) to authenticated;

-- a mesma saída avisada pelo celular ao voltar não conta duas vezes
create or replace function report_violation(p_player uuid, p_secret uuid)
returns json language plpgsql security definer set search_path = public as $$
declare
  p game_players;
  g games;
begin
  select * into p from game_players where id = p_player and secret = p_secret;
  if p.id is null then raise exception 'Jogador não encontrado.'; end if;
  select * into g from games where id = p.game_id;
  if g.status not in ('question', 'reveal')
     or coalesce(g.question_started_at, g.created_at) < now() - interval '40 minutes' then
    return json_build_object('locked', false);
  end if;
  update game_players
     set violations = violations + case when locked then 0 else 1 end, locked = true
   where id = p.id;
  return json_build_object('locked', true);
end $$;
grant execute on function report_violation(uuid, uuid) to anon, authenticated;
