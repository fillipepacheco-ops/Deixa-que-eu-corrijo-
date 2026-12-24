-- 0034: teste grátis de 14 dias, sem cartão, para toda conta NOVA.
-- A conta continua "pending" (sem pagamento) e usa o app até trial_until.
-- Contas que já existem não mudam. Pode rodar mais de uma vez.
alter table subscriptions add column if not exists trial_until date;

-- ninguém cria a própria assinatura já com teste, bonificação ou vencimento
drop policy if exists "escolher plano" on subscriptions;
create policy "escolher plano" on subscriptions for insert
  with check (user_id = auth.uid() and status = 'pending' and paid_until is null and trial_until is null and not free);

create or replace function handle_new_subscription() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.subscriptions (user_id, email, full_name, plan, phone, trial_until)
  values (new.id, new.email, coalesce(new.raw_user_meta_data->>'full_name', ''),
          case when new.raw_user_meta_data->>'plan' = 'direcao' then 'direcao' else 'professor' end,
          nullif(left(btrim(coalesce(new.raw_user_meta_data->>'phone', '')), 30), ''),
          (now() at time zone 'America/Sao_Paulo')::date + 14)
  on conflict (user_id) do nothing;
  return new;
end $$;

-- igual à versão da 0026, mais o teste grátis
create or replace function has_active_plan(p_user uuid default auth.uid()) returns boolean
language sql stable security definer set search_path = public as $$
  select (p_user = auth.uid() or exists (select 1 from app_admins where user_id = auth.uid()))
     and (exists (select 1 from app_admins where user_id = p_user)
          or (not exists (select 1 from subscriptions d where d.user_id = p_user and d.deleted_at is not null)
              and (exists (select 1 from subscriptions s
                            where s.user_id = p_user
                              and ((s.status = 'active' and (s.paid_until is null or s.paid_until + 14 >= current_date))
                                   or (s.status = 'pending' and s.trial_until >= (now() at time zone 'America/Sao_Paulo')::date)))
                   or exists (select 1 from organization_members f where f.user_id = p_user and f.free)
                   or exists (select 1 from organizations o
                               where o.status = 'active' and (o.paid_until is null or o.paid_until + 14 >= current_date)
                                 and (o.owner_id = p_user
                                      or exists (select 1 from organization_members m where m.org_id = o.id and m.user_id = p_user))))))
$$;

-- igual à versão da 0013, mais o teste grátis do plano Direção
create or replace function has_direcao_plan(p_user uuid default auth.uid()) returns boolean
language sql stable security definer set search_path = public as $$
  select (p_user = auth.uid() or exists (select 1 from app_admins where user_id = auth.uid()))
     and (exists (select 1 from app_admins where user_id = p_user)
          or exists (select 1 from subscriptions s
                      where s.user_id = p_user and s.plan = 'direcao'
                        and ((s.status = 'active' and (s.paid_until is null or s.paid_until + 14 >= current_date))
                             or (s.status = 'pending' and s.deleted_at is null
                                 and s.trial_until >= (now() at time zone 'America/Sao_Paulo')::date))))
$$;
