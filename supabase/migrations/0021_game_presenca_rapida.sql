-- =====================================================================
-- MODO GAME — bloqueio por ausência mais rápido
-- O tempo sem sinal passa a vir do app (padrão 1,5 s), para ajustar sem
-- mexer no banco de novo. Rode depois da 0020. Pode rodar mais de uma vez.
-- =====================================================================
drop function if exists lock_absent_players(uuid);

create or replace function lock_absent_players(p_game uuid, p_ms integer default 1500)
returns integer language plpgsql security definer set search_path = public as $$
declare g games; n integer;
begin
  select * into g from games where id = p_game and owner_id = auth.uid();
  if g.id is null then raise exception 'Sem permissão.'; end if;
  if g.status not in ('question', 'reveal')
     or coalesce(g.question_started_at, g.created_at) < now() - interval '40 minutes' then
    return 0;
  end if;
  update game_players set locked = true, violations = violations + 1
   where game_id = p_game and not locked and last_seen is not null
     and last_seen < now() - make_interval(secs => greatest(p_ms, 800) / 1000.0);
  get diagnostics n = row_count;
  return n;
end $$;
grant execute on function lock_absent_players(uuid, integer) to authenticated;
