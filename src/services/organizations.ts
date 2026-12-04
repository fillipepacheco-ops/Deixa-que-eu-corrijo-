"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";

type State = { error?: string; ok?: boolean; message?: string };

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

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
 * Cadastra professores: um por linha, "Nome; e-mail" (ou "Nome, e-mail" / "Nome <e-mail>").
 * Quem já está na lista só tem o nome atualizado.
 */
export async function addOrgTeachers(orgId: string, _: State, formData: FormData): Promise<State> {
  const raw = String(formData.get("list") ?? "");
  const single = { name: String(formData.get("full_name") ?? "").trim(), email: String(formData.get("email") ?? "").trim() };
  const lines = raw.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  const parsed: { full_name: string; email: string }[] = [];
  const bad: string[] = [];
  if (single.name || single.email) lines.unshift(`${single.name}; ${single.email}`);
  for (const l of lines) {
    const m = /([^\s<>;,]+@[^\s<>;,]+\.[^\s<>;,]+)/.exec(l);
    const email = m?.[1].toLowerCase() ?? "";
    const name = l.replace(m?.[0] ?? "", "").replace(/[<>;,\t]+/g, " ").replace(/\s+/g, " ").trim();
    if (!EMAIL.test(email) || !name) bad.push(l);
    else parsed.push({ full_name: name.slice(0, 120), email });
  }
  if (!parsed.length) return { error: bad.length ? `Não entendi: ${bad.slice(0, 3).join(" | ")}. Use "Nome; e-mail".` : "Informe o nome e o e-mail do professor." };
  const supabase = await createClient();
  const { error } = await supabase
    .from("organization_members")
    .upsert(parsed.map((p) => ({ ...p, org_id: orgId })), { onConflict: "org_id,email" });
  if (error) return { error: error.message };
  revalidatePath("/organizacao");
  return {
    ok: true,
    message: `${parsed.length} ${parsed.length === 1 ? "professor cadastrado" : "professores cadastrados"}.${bad.length ? ` Ficaram de fora: ${bad.join(" | ")}` : ""}`,
  };
}

export async function removeOrgTeacher(memberId: string) {
  const supabase = await createClient();
  await supabase.from("organization_members").delete().eq("id", memberId);
  revalidatePath("/organizacao");
}

export async function renameOrganization(orgId: string, formData: FormData) {
  const supabase = await createClient();
  await supabase.rpc("rename_org", { p_org: orgId, p_name: String(formData.get("name") ?? "") });
  revalidatePath("/organizacao");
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
