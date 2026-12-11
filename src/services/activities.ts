"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";
import { CONTROL_KIND, ctrlPeriod, type ControlParams } from "./activities-data";

const PERIOD = /^\d{4}-[1-4]$/;
const done = () => {
  revalidatePath("/atividades");
  revalidatePath("/conselho");
};

async function loadControl(supabase: Awaited<ReturnType<typeof createClient>>, id: string) {
  const { data } = await supabase.from("reports").select("id, params").eq("id", id).eq("kind", CONTROL_KIND).maybeSingle();
  return data as { id: string; params: ControlParams } | null;
}

export async function createControl(classId: string, period: string, title: string, points: number) {
  if (!PERIOD.test(period)) return { error: "Bimestre inválido." };
  const t = title.trim().slice(0, 80);
  if (!t) return { error: "Dê um nome ao controle (ex.: Caderno)." };
  if (!(points > 0) || points > 1000) return { error: "Informe quantos pontos o controle vale." };
  const supabase = await createClient();
  const { data: turma } = await supabase.from("classes").select("id").eq("id", classId).maybeSingle();
  if (!turma) return { error: "Turma não encontrada." };
  const params: ControlParams = { class_id: classId, period, title: t, points };
  const { data, error } = await supabase.from("reports").insert({ kind: CONTROL_KIND, params }).select("id").single();
  if (error) return { error: error.message };
  done();
  return { ok: true, id: data.id as string };
}

export async function updateControl(id: string, title: string, points: number) {
  const t = title.trim().slice(0, 80);
  if (!t || !(points > 0) || points > 1000) return { error: "Nome e pontos são obrigatórios." };
  const supabase = await createClient();
  const ctrl = await loadControl(supabase, id);
  if (!ctrl) return { error: "Controle não encontrado." };
  const { error } = await supabase.from("reports").update({ params: { ...ctrl.params, title: t, points } }).eq("id", id);
  if (error) return { error: error.message };
  done();
  return { ok: true };
}

export async function deleteControl(id: string) {
  const supabase = await createClient();
  // as marcações saem junto com as atividades (on delete cascade)
  const { error: e1 } = await supabase.from("activities").delete().eq("period", ctrlPeriod(id));
  if (e1) return { error: e1.message };
  const { error } = await supabase.from("reports").delete().eq("id", id).eq("kind", CONTROL_KIND);
  if (error) return { error: error.message };
  done();
  return { ok: true };
}

export async function addActivity(controlId: string, title: string, dueDate: string | null) {
  const supabase = await createClient();
  const ctrl = await loadControl(supabase, controlId);
  if (!ctrl) return { error: "Controle não encontrado." };
  const { count } = await supabase.from("activities").select("id", { count: "exact", head: true }).eq("period", ctrlPeriod(controlId));
  const n = (count ?? 0) + 1;
  const { data, error } = await supabase
    .from("activities")
    .insert({ class_id: ctrl.params.class_id, period: ctrlPeriod(controlId), title: title.trim().slice(0, 80) || `Atividade ${n}`, due_date: dueDate || null })
    .select("id, title, due_date")
    .single();
  if (error) return { error: error.message };
  done();
  return { ok: true, activity: { ...(data as { id: string; title: string; due_date: string | null }), position: n } };
}

export async function renameActivity(id: string, title: string, dueDate: string | null) {
  const supabase = await createClient();
  const { error } = await supabase.from("activities").update({ title: title.trim().slice(0, 80) || "Atividade", due_date: dueDate || null }).eq("id", id);
  if (error) return { error: error.message };
  done();
  return { ok: true };
}

export async function deleteActivity(id: string) {
  const supabase = await createClient();
  const { error } = await supabase.from("activities").delete().eq("id", id);
  if (error) return { error: error.message };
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
    if (error) return { error: error.message };
  }
  if (clear.length) {
    const { error } = await supabase.from("activity_deliveries").delete().eq("activity_id", activityId).in("student_id", clear);
    if (error) return { error: error.message };
  }
  revalidatePath("/conselho");
  return { ok: true };
}
