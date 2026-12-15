-- 0029: registra cada pagamento confirmado das escolas (para o Painel de vendas da aba Gestão).
-- Valor = professores pagantes (não bonificados) × preço por professor, na hora da confirmação.
-- Pode rodar mais de uma vez.

create table if not exists organization_payments (
  id bigint generated always as identity primary key,
  org_id uuid not null references organizations(id) on delete cascade,
  seats int not null default 0,
  cents int not null default 0,
  at timestamptz not null default now(),
  by_user uuid default auth.uid()
);
create index if not exists organization_payments_at_idx on organization_payments(at desc);
alter table organization_payments enable row level security;
drop policy if exists "gestor vê pagamentos das escolas" on organization_payments;
create policy "gestor vê pagamentos das escolas" on organization_payments for select using (is_app_admin());
grant select on organization_payments to authenticated;
revoke all on organization_payments from anon;

create or replace function admin_set_org(p_org uuid, p_action text, p_cents int default null) returns void
language plpgsql security definer set search_path = public as $$
declare n int; price int;
begin
  if not is_app_admin() then raise exception 'Só o gestor.'; end if;
  if p_action = 'pagou' then
    select count(*) into n from organization_members where org_id = p_org and not free;
    select seat_cents into price from organizations where id = p_org;
    insert into organization_payments (org_id, seats, cents) values (p_org, n, n * coalesce(price, 0));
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

revoke execute on function admin_set_org(uuid, text, int) from public, anon;
grant execute on function admin_set_org(uuid, text, int) to authenticated;
