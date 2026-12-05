-- 0028: editar o nome da organização (direção, coordenação ou o gestor). Apagar: direção ou gestor (política da 0022).
create or replace function rename_org(p_org uuid, p_name text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not (owns_org(p_org) or is_app_admin()) then raise exception 'Sem permissão.'; end if;
  if btrim(coalesce(p_name, '')) = '' then raise exception 'Informe o nome da escola.'; end if;
  update organizations set name = left(btrim(p_name), 120) where id = p_org;
end $$;
