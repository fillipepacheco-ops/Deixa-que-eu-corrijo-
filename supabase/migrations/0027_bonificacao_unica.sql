-- 0027: bonificação única. Bonificar o perfil (Gestão) também tira a pessoa da mensalidade da escola,
-- inclusive antes de ela criar a conta (pelo e-mail).

-- sincroniza assinatura -> organizações (pelo usuário ou pelo e-mail)
create or replace function sync_member_free() returns trigger
language plpgsql security definer set search_path = public, auth as $$
declare v_email text;
begin
  if new.free is distinct from old.free then
    select lower(email) into v_email from auth.users where id = new.user_id;
    perform set_config('dqec.sync_free', 'on', true);
    update organization_members set free = new.free
     where user_id = new.user_id or (v_email is not null and lower(email) = v_email);
    perform set_config('dqec.sync_free', 'off', true);
  end if;
  return new;
end $$;
drop trigger if exists subscriptions_sync_member_free on subscriptions;
create trigger subscriptions_sync_member_free after update of free on subscriptions
  for each row execute function sync_member_free();

-- só o gestor (ou a sincronização acima) muda a bonificação; professor novo de quem já é bonificado entra bonificado
create or replace function protect_member_free() returns trigger
language plpgsql security definer set search_path = public, auth as $$
begin
  if is_app_admin() or coalesce(current_setting('dqec.sync_free', true), 'off') = 'on' then
    return new;
  end if;
  if tg_op = 'UPDATE' then
    new.free := old.free;
  else
    new.free := exists (select 1 from free_access_invites i where i.email = lower(new.email))
             or exists (select 1 from subscriptions s join auth.users u on u.id = s.user_id
                         where lower(u.email) = lower(new.email) and s.free);
  end if;
  return new;
end $$;

-- bonificar pelo e-mail: conta existente na hora; sem conta, fica reservado e já sai da mensalidade da escola
create or replace function admin_grant_free(p_email text) returns text
language plpgsql security definer set search_path = public, auth as $$
declare v_email text := lower(btrim(p_email)); v_user uuid;
begin
  if not is_app_admin() then raise exception 'Sem permissão.'; end if;
  if v_email !~ '^[^\s@]+@[^\s@]+\.[^\s@]+$' then raise exception 'E-mail inválido.'; end if;
  update organization_members set free = true where lower(email) = v_email;
  select id into v_user from auth.users where lower(email) = v_email limit 1;
  if v_user is not null and exists (select 1 from subscriptions where user_id = v_user) then
    perform admin_set_subscription(v_user, 'gratis', null);
    return 'conta';
  end if;
  insert into free_access_invites (email) values (v_email) on conflict (email) do nothing;
  return 'convite';
end $$;

-- quem já era bonificado continua bonificado nas escolas
select set_config('dqec.sync_free', 'on', false);
update organization_members m set free = true
  from subscriptions s join auth.users u on u.id = s.user_id
 where s.free and (m.user_id = s.user_id or lower(m.email) = lower(u.email));
update organization_members m set free = true from free_access_invites i where lower(m.email) = i.email;
select set_config('dqec.sync_free', 'off', false);
