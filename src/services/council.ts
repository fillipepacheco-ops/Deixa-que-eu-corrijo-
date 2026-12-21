"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";
import { FLAG_IDS, cleanPeriods, type FlagPeriods } from "@/lib/council/flags";

/** Registros do aluno no bimestre (marcações + período do atestado/gestante + observação). */
export async function saveCouncilRecord(studentId: string, period: string, flags: string[], note: string, periods?: FlagPeriods) {
  if (!/^\d{4}-[1-4]$/.test(period)) return { error: "Bimestre inválido." };
  const supabase = await createClient();
  const clean = [...new Set(flags.filter((f) => FLAG_IDS.has(f)))];
  const row = { student_id: studentId, period, flags: clean, note: note.trim().slice(0, 2000) || null };
  let { error } = await supabase.from("student_observations").upsert({ ...row, periods: cleanPeriods(clean, periods) }, { onConflict: "student_id,period" });
  // banco ainda sem a 0025: salva sem o período
  if (error && /periods/.test(error.message)) ({ error } = await supabase.from("student_observations").upsert(row, { onConflict: "student_id,period" }));
  if (error) return { error: error.message };
  revalidatePath("/conselho");
  return { ok: true };
}

/** Neurodivergência do aluno (vazio = não). */
export async function saveNeuro(studentId: string, neuro: string) {
  const supabase = await createClient();
  const value = neuro.trim().slice(0, 200) || null;
  const { error } = await supabase.from("students").update({ neuro: value }).eq("id", studentId);
  if (error) {
    if (/neuro/.test(error.message)) return { error: "Rode a atualização 0022 no Supabase para guardar a neurodivergência." };
    return { error: error.message };
  }
  revalidatePath("/conselho");
  return { ok: true };
}

/** Situação final do aluno no bimestre: "aprovado", "retido" ou vazio (ainda em recuperação). */
export async function saveSituacao(studentIds: string[], period: string, situacao: "aprovado" | "retido" | null) {
  if (!/^\d{4}-[1-4]$/.test(period)) return { error: "Bimestre inválido." };
  if (situacao !== null && situacao !== "aprovado" && situacao !== "retido") return { error: "Situação inválida." };
  const ids = [...new Set(studentIds)].slice(0, 200);
  if (!ids.length) return { ok: true };
  const supabase = await createClient();
  const situacao_at = situacao ? new Date().toISOString() : null;
  // quem já tem registro no bimestre: só muda a situação (não mexe nas marcações/observação)
  const { data: existing, error: e1 } = await supabase.from("student_observations").select("student_id").eq("period", period).in("student_id", ids);
  if (e1) return { error: e1.message };
  const have = new Set((existing ?? []).map((r) => r.student_id as string));
  const toUpdate = ids.filter((id) => have.has(id));
  const toInsert = ids.filter((id) => !have.has(id));
  if (toUpdate.length) {
    const { error } = await supabase.from("student_observations").update({ situacao, situacao_at }).eq("period", period).in("student_id", toUpdate);
    if (error) return { error: /situacao/.test(error.message) ? "O banco ainda está sendo atualizado. Tente de novo em 1 minuto." : error.message };
  }
  if (toInsert.length && situacao) {
    const { error } = await supabase.from("student_observations").insert(toInsert.map((student_id) => ({ student_id, period, situacao, situacao_at })));
    if (error) return { error: /situacao/.test(error.message) ? "O banco ainda está sendo atualizado. Tente de novo em 1 minuto." : error.message };
  }
  revalidatePath("/conselho");
  return { ok: true };
}
