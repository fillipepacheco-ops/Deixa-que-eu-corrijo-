"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";
import { loadAccess } from "./access";
import { canUseApp } from "@/lib/billing/plans";
import { BANK_QUESTIONS, planBankRows } from "@/lib/banco/enem";
import type { FormState } from "./classes";

/**
 * Copia as questões marcadas do Banco de Questões para o fim de uma avaliação.
 * Só para quem tem assinatura em dia (o professor convidado da Prova Multi não acessa o banco).
 */
export async function addBankQuestions(_: FormState, formData: FormData): Promise<FormState & { assessmentId?: string; added?: number }> {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) return { error: "Entre na sua conta para usar o banco de questões." };
  const access = await loadAccess(supabase, user.id);
  if (!access.isAdmin && !canUseApp(access.state)) return { error: "O banco de questões é exclusivo para assinantes." };

  const assessmentId = String(formData.get("assessment_id") ?? "");
  const ids = [...new Set(formData.getAll("ids").map(String))];
  if (!assessmentId) return { error: "Escolha a avaliação que vai receber as questões." };
  if (!ids.length) return { error: "Marque pelo menos uma questão." };

  // a avaliação precisa ser do professor (o RLS só devolve as dele)
  const { data: assessment } = await supabase.from("assessments").select("id, title").eq("id", assessmentId).maybeSingle();
  if (!assessment) return { error: "Avaliação não encontrada." };

  const byId = new Map(BANK_QUESTIONS.map((q) => [q.id, q]));
  const picked = ids.map((id) => byId.get(id)).filter((q): q is NonNullable<typeof q> => !!q);
  if (!picked.length) return { error: "Questões não encontradas no banco." };

  // questões que a prova já tem: posição final e textos-base já presentes (para não repetir)
  const { data: existing } = await supabase.from("assessment_questions").select("position, statement").eq("assessment_id", assessmentId);
  const start = Math.max(0, ...(existing ?? []).map((e) => e.position)) + 1;
  const rows = planBankRows(picked, start, existing ?? []).map((r, i) => ({ assessment_id: assessmentId, position: start + i, ...r }));
  const { error } = await supabase.from("assessment_questions").insert(rows);
  if (error) return { error: `Não foi possível adicionar as questões. (${error.message})` };

  revalidatePath(`/avaliacoes/${assessmentId}`);
  const n = picked.length;
  return {
    ok: true,
    assessmentId,
    added: n,
    message: `${n} ${n === 1 ? "questão adicionada" : "questões adicionadas"} em “${assessment.title}”.`,
  };
}
