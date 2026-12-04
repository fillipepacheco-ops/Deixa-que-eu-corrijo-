-- 0026: o gestor bonifica professores/coordenadores de uma organização (grátis, fora da mensalidade da escola).
alter table organization_members add column if not exists free boolean not null default false;

-- só o gestor muda a bonificação (a direção e a coordenação não conseguem se bonificar)
create or replace function protect_member_free() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if not is_app_admin() then
    new.free := case when tg_op = 'UPDATE' then old.free else false end;
  end if;
  return new;
end $$;
drop trigger if exists organization_members_protect_free on organization_members;
create trigger organization_members_protect_free before insert or update on organization_members
  for each row execute function protect_member_free();

-- bonificado tem acesso mesmo se a escola ainda não pagou
create or replace function org_paid_until(p_user uuid default auth.uid()) returns date
language sql stable security definer set search_path = public as $$
  select case
    when not (p_user = auth.uid() or exists (select 1 from app_admins where user_id = auth.uid())) then null
    when exists (select 1 from organization_members m where m.user_id = p_user and m.free) then current_date + 3650
    else (select max(coalesce(o.paid_until, current_date + 3650))
            from organizations o
           where o.status = 'active'
             and (o.paid_until is null or o.paid_until + 14 >= current_date)
             and (o.owner_id = p_user or exists (select 1 from organization_members m where m.org_id = o.id and m.user_id = p_user)))
  end
$$;

create or replace function has_active_plan(p_user uuid default auth.uid()) returns boolean
language sql stable security definer set search_path = public as $$
  select (p_user = auth.uid() or exists (select 1 from app_admins where user_id = auth.uid()))
     and (exists (select 1 from app_admins where user_id = p_user)
          or (not exists (select 1 from subscriptions d where d.user_id = p_user and d.deleted_at is not null)
              and (exists (select 1 from subscriptions s
                            where s.user_id = p_user and s.status = 'active'
                              and (s.paid_until is null or s.paid_until + 14 >= current_date))
                   or exists (select 1 from organization_members f where f.user_id = p_user and f.free)
                   or exists (select 1 from organizations o
                               where o.status = 'active' and (o.paid_until is null or o.paid_until + 14 >= current_date)
                                 and (o.owner_id = p_user
                                      or exists (select 1 from organization_members m where m.org_id = o.id and m.user_id = p_user))))))
$$;
