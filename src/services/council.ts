"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";
import { FLAG_IDS } from "@/lib/council/flags";

/** Registros do aluno no bimestre (marcações + observação). */
export async function saveCouncilRecord(studentId: string, period: string, flags: string[], note: string) {
  if (!/^\d{4}-[1-4]$/.test(period)) return { error: "Bimestre inválido." };
  const supabase = await createClient();
  const clean = [...new Set(flags.filter((f) => FLAG_IDS.has(f)))];
  const { error } = await supabase
    .from("student_observations")
    .upsert({ student_id: studentId, period, flags: clean, note: note.trim().slice(0, 2000) || null }, { onConflict: "student_id,period" });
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
