"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";
import { EMAIL, parseTeacherLine, type OrgRole } from "@/lib/org/teachers";

type State = { error?: string; ok?: boolean; message?: string };

/** A direção cria a organização (escola) que vai pagar pelos professores. */
export async function createOrganization(_: State, formData: FormData): Promise<State> {
  const name = String(formData.get("name") ?? "").trim().slice(0, 120);
  if (!name) return { error: "Informe o nome da escola/organização." };
  const supabase = await createClient();
  const { error } = await supabase.from("organizations").insert({ name });
  if (error) {
    if (/organizations|schema cache|does not exist/i.test(error.message)) return { error: "Rode a atualização 0022 no Supabase para liberar a Organização." };
    return { error: error.message };
  }
  revalidatePath("/organizacao");
  return { ok: true };
}

/**
 * Cadastra professores: nome completo, e-mail e WhatsApp (todos obrigatórios).
 * Vários de uma vez: um por linha, "Nome; e-mail; WhatsApp". Quem já está na lista é atualizado.
 */
export async function addOrgTeachers(orgId: string, _: State, formData: FormData): Promise<State> {
  const raw = String(formData.get("list") ?? "");
  const single = {
    name: String(formData.get("full_name") ?? "").trim(),
    email: String(formData.get("email") ?? "").trim(),
    phone: String(formData.get("phone") ?? "").trim(),
  };
  const lines = raw.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  if (single.name || single.email || single.phone) {
    if (!single.name) return { error: "Informe o nome completo do professor." };
    if (!EMAIL.test(single.email)) return { error: "Informe um e-mail válido." };
    if (single.phone.replace(/\D/g, "").length < 10) return { error: "Informe o WhatsApp com DDD." };
    lines.unshift(`${single.name}; ${single.email}; ${single.phone}${formData.get("role") === "coordenador" ? "; coordenador" : ""}`);
  }
  const parsed: { full_name: string; email: string; phone: string; role: OrgRole }[] = [];
  const bad: string[] = [];
  for (const l of lines) {
    const t = parseTeacherLine(l);
    if (t) parsed.push(t);
    else bad.push(l);
  }
  if (!parsed.length)
    return { error: bad.length ? `Não entendi: ${bad.slice(0, 3).join(" | ")}. Use "Nome; e-mail; WhatsApp".` : "Informe nome completo, e-mail e WhatsApp do professor." };
  const supabase = await createClient();
  const { error } = await supabase
    .from("organization_members")
    .upsert(parsed.map((p) => ({ ...p, org_id: orgId })), { onConflict: "org_id,email" });
  if (error) {
    if (/role/i.test(error.message)) return { error: "Rode a atualização 0024 no Supabase para cadastrar coordenadores." };
    if (/phone/i.test(error.message)) return { error: "Rode a atualização 0023 no Supabase para salvar o WhatsApp." };
    return { error: error.message };
  }
  revalidatePath("/organizacao");
  return {
    ok: true,
    message: `${parsed.length} ${parsed.length === 1 ? "pessoa cadastrada" : "pessoas cadastradas"}.${bad.length ? ` Ficaram de fora (falta nome, e-mail ou WhatsApp): ${bad.join(" | ")}` : ""}`,
  };
}

export async function removeOrgTeacher(memberId: string) {
  const supabase = await createClient();
  await supabase.from("organization_members").delete().eq("id", memberId);
  revalidatePath("/organizacao");
}

/** Promove a coordenador (administra a organização junto com a direção) ou volta a professor. */
export async function setOrgRole(memberId: string, role: OrgRole) {
  if (role !== "professor" && role !== "coordenador") return;
  const supabase = await createClient();
  const { error } = await supabase.from("organization_members").update({ role }).eq("id", memberId);
  if (error) throw new Error(error.message);
  revalidatePath("/organizacao");
}

export async function renameOrganization(orgId: string, _: State, formData: FormData): Promise<State> {
  const name = String(formData.get("name") ?? "").trim();
  if (!name) return { error: "Informe o nome da escola." };
  const supabase = await createClient();
  const { error } = await supabase.rpc("rename_org", { p_org: orgId, p_name: name });
  if (error) return { error: error.message };
  revalidatePath("/organizacao");
  revalidatePath("/gestao");
  return { ok: true, message: "Nome salvo." };
}

/** Apaga a organização e a lista de professores dela (só a direção que criou ou o gestor). */
export async function deleteOrganization(orgId: string) {
  const supabase = await createClient();
  const { data, error } = await supabase.from("organizations").delete().eq("id", orgId).select("id");
  if (error) throw new Error(error.message);
  if (!data?.length) throw new Error("Só a direção que criou a organização pode apagá-la.");
  revalidatePath("/organizacao");
  revalidatePath("/gestao");
}

/** Aba Gestão: confirmar pagamento (+30 dias), suspender, reativar ou mudar o preço por professor. */
export async function adminOrg(orgId: string, action: "pagou" | "suspender" | "reativar") {
  const supabase = await createClient();
  const { error } = await supabase.rpc("admin_set_org", { p_org: orgId, p_action: action, p_cents: null });
  if (error) throw new Error(error.message);
  revalidatePath("/gestao");
}

export async function adminOrgPrice(orgId: string, formData: FormData) {
  const v = Number(String(formData.get("price") ?? "").replace(/[^\d,.-]/g, "").replace(",", "."));
  if (!Number.isFinite(v) || v < 0) return;
  const supabase = await createClient();
  const { error } = await supabase.rpc("admin_set_org", { p_org: orgId, p_action: "preco", p_cents: Math.round(v * 100) });
  if (error) throw new Error(error.message);
  revalidatePath("/gestao");
}

/**
 * Aba Gestão: bonificar pela lista da escola. É a mesma bonificação do perfil:
 * com conta, vale no perfil (e em todas as escolas dela); sem conta, fica reservada pelo e-mail.
 */
export async function adminOrgMemberFree(memberId: string, free: boolean) {
  const supabase = await createClient();
  const { data: m } = await supabase.from("organization_members").select("user_id, email").eq("id", memberId).maybeSingle();
  if (!m) return;
  let error = null as { message: string } | null;
  if (m.user_id) {
    ({ error } = await supabase.rpc("admin_set_subscription", { p_user: m.user_id, p_action: free ? "gratis" : "tirar_gratis", p_plan: null }));
  } else if (free) {
    ({ error } = await supabase.rpc("admin_grant_free", { p_email: m.email }));
  } else {
    await supabase.from("free_access_invites").delete().eq("email", String(m.email).toLowerCase());
    ({ error } = await supabase.from("organization_members").update({ free: false }).eq("email", m.email));
  }
  if (error) throw new Error(error.message);
  revalidatePath("/gestao");
  revalidatePath("/organizacao");
}
