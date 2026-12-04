-- =====================================================================
-- 1) GESTÃO: WhatsApp do assinante e último acesso (online agora?)
-- 2) CONSELHO DE CLASSE: neurodivergência do aluno + registros do bimestre
-- 3) ORGANIZAÇÃO (plano escola): a direção cadastra os professores e a
--    escola paga por professor cadastrado.
-- Pode rodar mais de uma vez.
-- =====================================================================

-- ---------- 1) Gestão ----------
alter table subscriptions add column if not exists phone text;
alter table subscriptions add column if not exists last_seen_at timestamptz;
-- começa com o último login de cada um
update subscriptions s set last_seen_at = u.last_sign_in_at
  from auth.users u where u.id = s.user_id and s.last_seen_at is null;

-- "estou usando o app agora" (chamado pelo app a cada 1 minuto enquanto a tela está aberta)
create or replace function touch_presence() returns void
language sql security definer set search_path = public as $$
  update subscriptions set last_seen_at = now()
   where user_id = auth.uid() and (last_seen_at is null or last_seen_at < now() - interval '20 seconds');
$$;

-- o próprio professor informa o WhatsApp
create or replace function set_my_phone(p_phone text) returns void
language sql security definer set search_path = public as $$
  update subscriptions set phone = nullif(left(btrim(p_phone), 30), '') where user_id = auth.uid();
$$;

-- conta nova: já guarda o WhatsApp informado no cadastro
create or replace function handle_new_subscription() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.subscriptions (user_id, email, full_name, plan, phone)
  values (new.id, new.email, coalesce(new.raw_user_meta_data->>'full_name', ''),
          case when new.raw_user_meta_data->>'plan' = 'direcao' then 'direcao' else 'professor' end,
          nullif(left(btrim(coalesce(new.raw_user_meta_data->>'phone', '')), 30), ''))
  on conflict (user_id) do nothing;
  return new;
end $$;

-- ---------- 2) Conselho de Classe ----------
-- neurodivergência informada pelo professor (ex.: "TEA", "TDAH, dislexia"); vazio = não
alter table students add column if not exists neuro text;
-- student_observations (já existe): flags e observação por aluno e bimestre ("2026-1" ... "2026-4")

-- ---------- 3) Organização ----------
create table if not exists organizations (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  name text not null,
  seat_cents int not null default 990 check (seat_cents >= 0),
  status text not null default 'pending' check (status in ('pending', 'active', 'suspended')),
  paid_until date,
  created_at timestamptz not null default now()
);
create index if not exists organizations_owner_idx on organizations(owner_id);

create table if not exists organization_members (
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references organizations(id) on delete cascade,
  full_name text not null,
  email text not null,
  user_id uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now(),
  unique (org_id, email)
);
create index if not exists organization_members_user_idx on organization_members(user_id);

create or replace function owns_org(p_org uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from organizations where id = p_org and owner_id = auth.uid())
$$;

alter table organizations enable row level security;
drop policy if exists "ver organização" on organizations;
create policy "ver organização" on organizations for select using (
  owner_id = auth.uid() or is_app_admin()
  or exists (select 1 from organization_members m where m.org_id = organizations.id and m.user_id = auth.uid())
);
-- a direção cria (aguardando pagamento, preço padrão); status, vencimento e preço só o gestor muda
drop policy if exists "criar organização" on organizations;
create policy "criar organização" on organizations for insert
  with check (owner_id = auth.uid() and status = 'pending' and paid_until is null and seat_cents = 990);
drop policy if exists "gestor altera organização" on organizations;
create policy "gestor altera organização" on organizations for update using (is_app_admin()) with check (is_app_admin());
drop policy if exists "apagar organização" on organizations;
create policy "apagar organização" on organizations for delete using (owner_id = auth.uid() or is_app_admin());
grant select, insert, update, delete on organizations to authenticated;
revoke all on organizations from anon;

alter table organization_members enable row level security;
drop policy if exists "ver professores da organização" on organization_members;
create policy "ver professores da organização" on organization_members for select
  using (owns_org(org_id) or is_app_admin() or user_id = auth.uid());
drop policy if exists "direção cadastra professores" on organization_members;
create policy "direção cadastra professores" on organization_members for all
  using (owns_org(org_id) or is_app_admin()) with check (owns_org(org_id) or is_app_admin());
grant select, insert, update, delete on organization_members to authenticated;
revoke all on organization_members from anon;

-- a direção troca o nome da organização
create or replace function rename_org(p_org uuid, p_name text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not owns_org(p_org) then raise exception 'Sem permissão.'; end if;
  update organizations set name = left(btrim(p_name), 120) where id = p_org and btrim(p_name) <> '';
end $$;

-- professor cadastrado pela direção: liga a conta pelo e-mail (confirmado)
create or replace function claim_org_invites() returns int
language plpgsql security definer set search_path = public, auth as $$
declare v_email text; v_ok boolean; n int;
begin
  if auth.uid() is null then return 0; end if;
  select email, email_confirmed_at is not null into v_email, v_ok from auth.users where id = auth.uid();
  if v_ok then
    update organization_members set user_id = auth.uid() where user_id is null and lower(email) = lower(v_email);
  end if;
  select count(*) into n from organization_members where user_id = auth.uid();
  return n;
end $$;

-- organização em dia (pago + 14 dias de tolerância) que cobre esta conta (professor cadastrado ou a própria direção)
create or replace function org_paid_until(p_user uuid default auth.uid()) returns date
language sql stable security definer set search_path = public as $$
  select max(coalesce(o.paid_until, current_date + 3650))
    from organizations o
   where o.status = 'active'
     and (o.paid_until is null or o.paid_until + 14 >= current_date)
     and (p_user = auth.uid() or exists (select 1 from app_admins where user_id = auth.uid()))
     and (o.owner_id = p_user or exists (select 1 from organization_members m where m.org_id = o.id and m.user_id = p_user))
$$;

-- acesso liberado: assinatura própria em dia OU organização em dia
create or replace function has_active_plan(p_user uuid default auth.uid()) returns boolean
language sql stable security definer set search_path = public as $$
  select (p_user = auth.uid() or exists (select 1 from app_admins where user_id = auth.uid()))
     and (exists (select 1 from app_admins where user_id = p_user)
          or exists (select 1 from subscriptions s
                      where s.user_id = p_user and s.status = 'active'
                        and (s.paid_until is null or s.paid_until + 14 >= current_date))
          or exists (select 1 from organizations o
                      where o.status = 'active' and (o.paid_until is null or o.paid_until + 14 >= current_date)
                        and (o.owner_id = p_user
                             or exists (select 1 from organization_members m where m.org_id = o.id and m.user_id = p_user))))
$$;

-- gestor: confirma pagamento da organização (+30 dias), suspende, reativa ou muda o preço por professor
create or replace function admin_set_org(p_org uuid, p_action text, p_cents int default null) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_app_admin() then raise exception 'Só o gestor.'; end if;
  if p_action = 'pagou' then
    update organizations set status = 'active',
      paid_until = greatest(coalesce(paid_until, current_date), current_date) + 30 where id = p_org;
  elsif p_action = 'suspender' then
    update organizations set status = 'suspended' where id = p_org;
  elsif p_action = 'reativar' then
    update organizations set status = 'active' where id = p_org;
  elsif p_action = 'preco' and p_cents is not null and p_cents >= 0 then
    update organizations set seat_cents = p_cents where id = p_org;
  else
    raise exception 'Ação inválida.';
  end if;
end $$;

-- só quem está logado usa estas funções
revoke execute on function touch_presence(), set_my_phone(text), owns_org(uuid), rename_org(uuid, text),
  claim_org_invites(), org_paid_until(uuid), admin_set_org(uuid, text, int) from public, anon;
grant execute on function touch_presence(), set_my_phone(text), owns_org(uuid), rename_org(uuid, text),
  claim_org_invites(), org_paid_until(uuid), admin_set_org(uuid, text, int), has_active_plan(uuid) to authenticated;
