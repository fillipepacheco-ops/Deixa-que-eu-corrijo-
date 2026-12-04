"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { isPlan } from "@/lib/billing/plans";

/** O professor troca o plano escolhido (só enquanto não está pago). */
export async function choosePlan(plan: string) {
  if (!isPlan(plan)) return;
  const supabase = await createClient();
  await supabase.rpc("choose_plan", { p_plan: plan });
  revalidatePath("/assinatura");
  redirect("/assinatura");
}

const ACTIONS = ["pagou", "suspender", "reativar", "plano", "desfazer", "gratis", "tirar_gratis"] as const;

/** Aba Gestão: confirmar pagamento, suspender, reativar, trocar plano. O banco confere se é o gestor. */
export async function adminSubscription(userId: string, action: string, plan?: string) {
  if (!(ACTIONS as readonly string[]).includes(action)) return;
  const supabase = await createClient();
  const { error } = await supabase.rpc("admin_set_subscription", {
    p_user: userId,
    p_action: action,
    p_plan: plan && isPlan(plan) ? plan : null,
  });
  if (error) throw new Error(error.message);
  revalidatePath("/gestao");
}

/** Aba Gestão: mudar a data de vencimento à mão. */
export async function adminSetPaidUntil(userId: string, formData: FormData) {
  const date = String(formData.get("paid_until") ?? "");
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) return;
  const supabase = await createClient();
  const { error } = await supabase.rpc("admin_set_paid_until", { p_user: userId, p_date: date });
  if (error) throw new Error(error.message);
  revalidatePath("/gestao");
}

export async function adminChangePlan(userId: string, formData: FormData) {
  await adminSubscription(userId, "plano", String(formData.get("plan") ?? ""));
}

/** Aba Gestão: tirar da lixeira (volta tudo como estava). */
export async function adminRestoreUser(userId: string) {
  const supabase = await createClient();
  const { error } = await supabase.rpc("admin_restore_user", { p_user: userId });
  if (error) throw new Error(error.message);
  revalidatePath("/gestao");
}

/** Aba Gestão: apagar de vez quem já está na lixeira. */
export async function adminPurgeUser(userId: string) {
  const supabase = await createClient();
  const { error } = await supabase.rpc("admin_purge_user", { p_user: userId });
  if (error) throw new Error(error.message);
  revalidatePath("/gestao");
}

/** Aba Gestão: manda a conta para a lixeira (apagada de vez só depois de 30 dias). */
export async function adminDeleteUser(userId: string) {
  const supabase = await createClient();
  const { error } = await supabase.rpc("admin_delete_user", { p_user: userId });
  if (error) throw new Error(error.message);
  revalidatePath("/gestao");
}

/** Aba Gestão: anotar/corrigir o WhatsApp do assinante. */
export async function adminSetPhone(userId: string, formData: FormData) {
  const phone = String(formData.get("phone") ?? "").replace(/[^\d+()\s-]/g, "").trim().slice(0, 30);
  const supabase = await createClient();
  const { error } = await supabase.from("subscriptions").update({ phone: phone || null }).eq("user_id", userId);
  if (error) throw new Error(error.message);
  revalidatePath("/gestao");
}

/** O próprio professor informa o WhatsApp (página da assinatura). */
export async function saveMyPhone(formData: FormData) {
  const phone = String(formData.get("phone") ?? "").replace(/[^\d+()\s-]/g, "").trim().slice(0, 30);
  const supabase = await createClient();
  await supabase.rpc("set_my_phone", { p_phone: phone });
  revalidatePath("/assinatura");
}

/** Aba Gestão: acesso gratuito pelo e-mail (conta existente na hora; senão, quando a pessoa criar a conta). */
export async function adminGrantFree(_: { error?: string; ok?: boolean; message?: string }, formData: FormData) {
  const email = String(formData.get("email") ?? "").trim().toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return { error: "Informe um e-mail válido." };
  const supabase = await createClient();
  const { data, error } = await supabase.rpc("admin_grant_free", { p_email: email });
  if (error) return { error: error.message };
  revalidatePath("/gestao");
  return {
    ok: true,
    message:
      data === "conta"
        ? `Pronto: ${email} está bonificado (acesso completo grátis e fora da mensalidade da escola).`
        : `${email} ainda não tem conta. A bonificação fica reservada: libera sozinha quando criar a conta com este e-mail, e se estiver numa escola já sai da mensalidade.`,
  };
}

export async function adminRemoveFreeInvite(email: string) {
  const supabase = await createClient();
  await supabase.from("free_access_invites").delete().eq("email", email);
  await supabase.from("organization_members").update({ free: false }).ilike("email", email);
  revalidatePath("/gestao");
}
