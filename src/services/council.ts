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
