import type { SupabaseClient } from "@supabase/supabase-js";
import { accessState, todayISO, type AccessState, type Subscription } from "@/lib/billing/plans";

export interface Access {
  isAdmin: boolean;
  sub: Subscription | null;
  state: AccessState;
  /** Banco ainda sem a migração 0010: não bloqueia ninguém. */
  missing: boolean;
}

/** Situação da assinatura de quem está logado. */
export async function loadAccess(supabase: SupabaseClient, userId: string): Promise<Access> {
  const [subRes, adminRes] = await Promise.all([
    supabase.from("subscriptions").select("*").eq("user_id", userId).maybeSingle(),
    supabase.rpc("is_app_admin"),
  ]);
  if (subRes.error && /subscriptions|schema cache|does not exist/i.test(subRes.error.message)) {
    return { isAdmin: false, sub: null, state: "em_dia", missing: true };
  }
  const sub = (subRes.data as Subscription | null) ?? null;
  const today = todayISO();
  let state = accessState(sub, today);
  // professor cadastrado por uma organização (escola) em dia: a escola paga
  if (state !== "em_dia" && state !== "vencendo") {
    const { data: orgUntil, error } = await supabase.rpc("org_paid_until");
    if (!error && orgUntil) {
      const viaOrg = accessState({ status: "active", paid_until: orgUntil as string }, today);
      if (viaOrg !== "bloqueado") state = viaOrg;
    }
  }
  return { isAdmin: adminRes.data === true, sub, state, missing: false };
}
