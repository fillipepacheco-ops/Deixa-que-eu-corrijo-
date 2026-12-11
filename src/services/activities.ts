"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";

const PERIOD = /^\d{4}-[1-4]$/;
const done = () => {
  revalidatePath("/atividades");
  revalidatePath("/conselho");
};
const friendly = (m: string) =>
  /activity_controls|control_id|schema cache/.test(m) ? "Rode a atualização 0028_controle_atividades.sql no Supabase para usar o Controle de Atividades." : m;

export async function createControl(classId: string, period: string, title: string, points: number) {
  if (!PERIOD.test(period)) return { error: "Bimestre inválido." };
  const t = title.trim().slice(0, 80);
  if (!t) return { error: "Dê um nome ao controle (ex.: Caderno)." };
  if (!(points > 0) || points > 1000) return { error: "Informe quantos pontos o controle vale." };
  const supabase = await createClient();
  const { data, error } = await supabase.from("activity_controls").insert({ class_id: classId, period, title: t, points }).select("id").single();
  if (error) return { error: friendly(error.message) };
  done();
  return { ok: true, id: data.id as string };
}

export async function updateControl(id: string, title: string, points: number) {
  const t = title.trim().slice(0, 80);
  if (!t || !(points > 0) || points > 1000) return { error: "Nome e pontos são obrigatórios." };
  const supabase = await createClient();
  const { error } = await supabase.from("activity_controls").update({ title: t, points }).eq("id", id);
  if (error) return { error: friendly(error.message) };
  done();
  return { ok: true };
}

export async function deleteControl(id: string) {
  const supabase = await createClient();
  const { error } = await supabase.from("activity_controls").delete().eq("id", id);
  if (error) return { error: friendly(error.message) };
  done();
  return { ok: true };
}

export async function addActivity(controlId: string, title: string, dueDate: string | null) {
  const supabase = await createClient();
  const { data: ctrl } = await supabase.from("activity_controls").select("class_id, period").eq("id", controlId).maybeSingle();
  if (!ctrl) return { error: "Controle não encontrado." };
  const { count } = await supabase.from("activities").select("id", { count: "exact", head: true }).eq("control_id", controlId);
  const n = (count ?? 0) + 1;
  const { data, error } = await supabase
    .from("activities")
    .insert({
      control_id: controlId,
      class_id: ctrl.class_id,
      period: ctrl.period,
      title: title.trim().slice(0, 80) || `Atividade ${n}`,
      due_date: dueDate || null,
      position: n,
    })
    .select("id, title, due_date, position")
    .single();
  if (error) return { error: friendly(error.message) };
  done();
  return { ok: true, activity: data as { id: string; title: string; due_date: string | null; position: number } };
}

export async function renameActivity(id: string, title: string, dueDate: string | null) {
  const supabase = await createClient();
  const { error } = await supabase.from("activities").update({ title: title.trim().slice(0, 80) || "Atividade", due_date: dueDate || null }).eq("id", id);
  if (error) return { error: friendly(error.message) };
  done();
  return { ok: true };
}

export async function deleteActivity(id: string) {
  const supabase = await createClient();
  const { error } = await supabase.from("activities").delete().eq("id", id);
  if (error) return { error: friendly(error.message) };
  done();
  return { ok: true };
}

/** Marca entregou (true), não entregou (false) ou limpa (null). Aceita vários alunos de uma vez. */
export async function setDeliveries(activityId: string, items: { studentId: string; delivered: boolean | null }[]) {
  const supabase = await createClient();
  const clear = items.filter((i) => i.delivered === null).map((i) => i.studentId);
  const put = items.filter((i) => i.delivered !== null).map((i) => ({ activity_id: activityId, student_id: i.studentId, delivered: i.delivered as boolean }));
  if (put.length) {
    const { error } = await supabase.from("activity_deliveries").upsert(put, { onConflict: "activity_id,student_id" });
    if (error) return { error: friendly(error.message) };
  }
  if (clear.length) {
    const { error } = await supabase.from("activity_deliveries").delete().eq("activity_id", activityId).in("student_id", clear);
    if (error) return { error: friendly(error.message) };
  }
  revalidatePath("/conselho");
  return { ok: true };
}
