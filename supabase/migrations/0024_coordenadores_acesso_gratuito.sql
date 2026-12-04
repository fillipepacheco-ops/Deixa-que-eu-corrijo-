-- 0024: coordenadores na Organização e acesso gratuito dado pelo gestor.

-- ---------- 1) Coordenadores ----------
alter table organization_members add column if not exists role text not null default 'professor';
alter table organization_members drop constraint if exists organization_members_role_check;
alter table organization_members add constraint organization_members_role_check check (role in ('professor', 'coordenador'));

-- quem administra a organização: a direção que criou ou um coordenador já ligado à conta
create or replace function owns_org(p_org uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from organizations where id = p_org and owner_id = auth.uid())
      or exists (select 1 from organization_members m
                  where m.org_id = p_org and m.user_id = auth.uid() and m.role = 'coordenador')
$$;

-- ---------- 2) Acesso gratuito ----------
alter table subscriptions add column if not exists free boolean not null default false;

-- e-mails liberados antes de a pessoa criar a conta
create table if not exists free_access_invites (
  email text primary key,
  created_at timestamptz not null default now()
);
alter table free_access_invites enable row level security;
drop policy if exists "gestor convites gratuitos" on free_access_invites;
create policy "gestor convites gratuitos" on free_access_invites for all using (is_app_admin()) with check (is_app_admin());
grant select, insert, delete on free_access_invites to authenticated;
revoke all on free_access_invites from anon;

create or replace function admin_set_subscription(p_user uuid, p_action text, p_plan text default null)
returns void language plpgsql security definer set search_path = public as $$
declare s subscriptions; c subscription_changes;
begin
  if not is_app_admin() then raise exception 'Sem permissão.'; end if;
  select * into s from subscriptions where user_id = p_user;
  if s.user_id is null then raise exception 'Assinatura não encontrada.'; end if;

  if p_action = 'desfazer' then
    select * into c from subscription_changes where user_id = p_user and not undone order by at desc, id desc limit 1;
    if c.id is not null then
      update subscriptions set
        status = c.before->>'status',
        paid_until = (c.before->>'paid_until')::date,
        plan = c.before->>'plan',
        free = coalesce((c.before->>'free')::boolean, false),
        updated_at = now()
       where user_id = p_user;
      update subscription_changes set undone = true where id = c.id;
    elsif s.paid_until is not null then
      update subscriptions set paid_until = paid_until - 30, updated_at = now() where user_id = p_user;
    end if;
    return;
  end if;

  insert into subscription_changes (user_id, action, before)
  values (p_user, p_action, jsonb_build_object('status', s.status, 'paid_until', s.paid_until, 'plan', s.plan, 'free', s.free));

  if p_action = 'pagou' then
    update subscriptions set status = 'active', free = false,
      paid_until = greatest(coalesce(paid_until, current_date), current_date) + 30,
      plan = coalesce(p_plan, plan), updated_at = now()
     where user_id = p_user;
  elsif p_action = 'suspender' then
    update subscriptions set status = 'suspended', updated_at = now() where user_id = p_user;
  elsif p_action = 'reativar' then
    update subscriptions set status = 'active',
      paid_until = case when free then null else greatest(coalesce(paid_until, current_date), current_date) end,
      updated_at = now() where user_id = p_user;
  elsif p_action = 'plano' and p_plan in ('professor', 'direcao') then
    update subscriptions set plan = p_plan, updated_at = now() where user_id = p_user;
  elsif p_action = 'gratis' then
    -- acesso completo, sem vencimento e sem cobrança
    update subscriptions set status = 'active', free = true, paid_until = null, updated_at = now() where user_id = p_user;
  elsif p_action = 'tirar_gratis' then
    -- volta a ser assinante comum, vencendo hoje (14 dias de tolerância até bloquear)
    update subscriptions set free = false, paid_until = current_date, updated_at = now() where user_id = p_user;
  else
    raise exception 'Ação inválida.';
  end if;
end $$;

create or replace function admin_set_paid_until(p_user uuid, p_date date)
returns void language plpgsql security definer set search_path = public as $$
declare s subscriptions;
begin
  if not is_app_admin() then raise exception 'Sem permissão.'; end if;
  if p_date is null or p_date < current_date - 365 or p_date > current_date + 800 then raise exception 'Data inválida.'; end if;
  select * into s from subscriptions where user_id = p_user;
  if s.user_id is null then raise exception 'Assinatura não encontrada.'; end if;
  insert into subscription_changes (user_id, action, before)
  values (p_user, 'data', jsonb_build_object('status', s.status, 'paid_until', s.paid_until, 'plan', s.plan, 'free', s.free));
  update subscriptions set paid_until = p_date, free = false,
         status = case when s.status = 'pending' then 'active' else s.status end,
         updated_at = now()
   where user_id = p_user;
end $$;

-- gestor: libera pelo e-mail. Conta existente ganha na hora; senão, ganha ao criar a conta.
create or replace function admin_grant_free(p_email text) returns text
language plpgsql security definer set search_path = public, auth as $$
declare v_email text := lower(btrim(p_email)); v_user uuid;
begin
  if not is_app_admin() then raise exception 'Sem permissão.'; end if;
  if v_email !~ '^[^\s@]+@[^\s@]+\.[^\s@]+$' then raise exception 'E-mail inválido.'; end if;
  select id into v_user from auth.users where lower(email) = v_email limit 1;
  if v_user is not null and exists (select 1 from subscriptions where user_id = v_user) then
    perform admin_set_subscription(v_user, 'gratis', null);
    return 'conta';
  end if;
  insert into free_access_invites (email) values (v_email) on conflict (email) do nothing;
  return 'convite';
end $$;

-- ao entrar: liga a conta à organização e resgata o acesso gratuito (e-mail confirmado)
create or replace function claim_org_invites() returns int
language plpgsql security definer set search_path = public, auth as $$
declare v_email text; v_ok boolean; n int;
begin
  if auth.uid() is null then return 0; end if;
  select email, email_confirmed_at is not null into v_email, v_ok from auth.users where id = auth.uid();
  if v_ok then
    update organization_members set user_id = auth.uid() where user_id is null and lower(email) = lower(v_email);
    if exists (select 1 from free_access_invites where email = lower(v_email)) then
      update subscriptions set status = 'active', free = true, paid_until = null, updated_at = now() where user_id = auth.uid();
      delete from free_access_invites where email = lower(v_email);
    end if;
  end if;
  select count(*) into n from organization_members where user_id = auth.uid();
  return n;
end $$;

revoke execute on function admin_grant_free(text) from public, anon;
grant execute on function admin_grant_free(text) to authenticated;

-- ---------- 3) Conta na lixeira não acessa nada (a 0022 tinha perdido essa regra) ----------
create or replace function has_active_plan(p_user uuid default auth.uid()) returns boolean
language sql stable security definer set search_path = public as $$
  select (p_user = auth.uid() or exists (select 1 from app_admins where user_id = auth.uid()))
     and (exists (select 1 from app_admins where user_id = p_user)
          or (not exists (select 1 from subscriptions d where d.user_id = p_user and d.deleted_at is not null)
              and (exists (select 1 from subscriptions s
                            where s.user_id = p_user and s.status = 'active'
                              and (s.paid_until is null or s.paid_until + 14 >= current_date))
                   or exists (select 1 from organizations o
                               where o.status = 'active' and (o.paid_until is null or o.paid_until + 14 >= current_date)
                                 and (o.owner_id = p_user
                                      or exists (select 1 from organization_members m where m.org_id = o.id and m.user_id = p_user))))))
$$;
