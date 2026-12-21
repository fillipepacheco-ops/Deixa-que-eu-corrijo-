"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";
import type { AnnualLesson, PlanContent, TemplateInfo } from "@/lib/planning/types";
import { buildContent, type SetupDefaults } from "@/lib/planning/content";
import { docTitle, periodOf } from "@/lib/planning/schedule";
import { annualWithAI, improveWithAI } from "@/lib/planning/ai";
import { alignOptions, generateContents, missingTable, templateShape, withDefaults, type RoutineRow } from "./planning-data";

const ISO = /^\d{4}-\d{2}-\d{2}$/;
const done = () => revalidatePath("/planejamento", "layout");
const dbError = (msg: string) =>
  missingTable(msg) ? "A aba Planejamento ainda está sendo ativada no banco de dados. Tente de novo em alguns minutos." : msg;

// ---------- Modelos ----------------------------------------------------

export async function createTemplate(input: { name: string; schoolId: string | null; pdfBase64: string; info: TemplateInfo }) {
  const name = input.name.trim().slice(0, 80) || "Modelo de planejamento";
  if (!input.pdfBase64 || input.pdfBase64.length > 6_000_000) return { error: "Arquivo grande demais (máx. 4 MB)." };
  if (!input.info?.fields?.length) return { error: "Não encontrei campos para preencher neste modelo." };
  const supabase = await createClient();
  const { data, error } = await supabase
    .from("plan_templates")
    .insert({ name, school_id: input.schoolId || null, pdf_base64: input.pdfBase64, info: input.info })
    .select("id")
    .single();
  if (error) return { error: dbError(error.message) };
  done();
  return { ok: true, id: data.id as string };
}

export async function deleteTemplate(id: string) {
  const supabase = await createClient();
  const { error } = await supabase.from("plan_templates").delete().eq("id", id);
  if (error) return { error: dbError(error.message) };
  done();
  return { ok: true };
}

// ---------- Planejamento anual em formato livre (IA) ---------------------

export async function readAnnualWithAI(text: string, year: number) {
  if (text.trim().length < 200) return { error: "O arquivo quase não tem texto. Se for uma imagem escaneada, envie o arquivo original." };
  const lessons = await annualWithAI(text, year);
  if (!lessons?.length) return { error: "Não consegui entender este planejamento anual. Tente o arquivo em PDF com as datas das aulas." };
  return { ok: true, lessons };
}

// ---------- Planejamento anual (dividido em períodos) ----------------------

export interface RoutineInput {
  templateId: string;
  classId: string | null;
  name: string;
  annualName: string;
  defaults: SetupDefaults;
  lessons: AnnualLesson[];
  groupMode: "dia" | "periodo";
  firstSend: string;
  intervalDays: number;
  useAi: boolean;
}

function validRoutine(r: Partial<RoutineInput>): string | null {
  if (r.firstSend !== undefined && !ISO.test(r.firstSend)) return "Escolha a data de início do primeiro período.";
  if (r.intervalDays !== undefined && !(r.intervalDays >= 1 && r.intervalDays <= 120)) return "Cada período deve ter entre 1 e 120 dias.";
  return null;
}

export async function createRoutine(input: RoutineInput) {
  const err = validRoutine(input);
  if (err) return { error: err };
  if (!input.lessons?.length) return { error: "O planejamento anual não tem aulas." };
  const supabase = await createClient();
  const { data, error } = await supabase
    .from("plan_routines")
    .insert({
      template_id: input.templateId,
      class_id: input.classId || null,
      name: input.name.trim().slice(0, 80) || "Planejamento quinzenal",
      annual_name: input.annualName.slice(0, 120),
      defaults: withDefaults(input.defaults),
      lessons: input.lessons,
      group_mode: input.groupMode,
      first_send: input.firstSend,
      interval_days: input.intervalDays,
      use_ai: input.useAi,
    })
    .select("id")
    .single();
  if (error) return { error: dbError(error.message) };
  done();
  return { ok: true, id: data.id as string };
}

export async function updateRoutine(id: string, patch: Partial<RoutineInput>) {
  const err = validRoutine(patch);
  if (err) return { error: err };
  const row: Record<string, unknown> = {};
  if (patch.name !== undefined) row.name = patch.name.trim().slice(0, 80);
  if (patch.defaults) row.defaults = withDefaults(patch.defaults);
  if (patch.lessons) row.lessons = patch.lessons;
  if (patch.annualName !== undefined) row.annual_name = patch.annualName;
  if (patch.groupMode) row.group_mode = patch.groupMode;
  if (patch.intervalDays !== undefined) row.interval_days = patch.intervalDays;
  if (patch.firstSend !== undefined) row.first_send = patch.firstSend;
  if (patch.useAi !== undefined) row.use_ai = patch.useAi;
  if (patch.templateId) row.template_id = patch.templateId;
  if (patch.classId !== undefined) row.class_id = patch.classId || null;
  const supabase = await createClient();
  const { error } = await supabase.from("plan_routines").update(row).eq("id", id);
  if (error) return { error: dbError(error.message) };
  done();
  return { ok: true };
}

export async function deleteRoutine(id: string) {
  const supabase = await createClient();
  const { error } = await supabase.from("plan_routines").delete().eq("id", id);
  if (error) return { error: dbError(error.message) };
  done();
  return { ok: true };
}

/** Abre (ou monta) o planejamento de um período do anual. */
export async function openPeriod(routineId: string, from: string, force = false) {
  if (!ISO.test(from)) return { error: "Data inválida." };
  const supabase = await createClient();
  const { data: existing } = await supabase.from("plan_docs").select("id, contents").eq("routine_id", routineId).eq("period_from", from).maybeSingle();
  const { data: r } = await supabase.from("plan_routines").select("*").eq("id", routineId).maybeSingle();
  if (!r) return { error: "Rotina não encontrada." };
  const routine = r as RoutineRow;
  // já montado no formato atual (uma ficha por período, ou uma por aula)? abre como está
  const n = ((existing?.contents ?? []) as unknown[]).length;
  if (existing && !force && (routine.group_mode === "dia" || n === 1)) return { ok: true, id: existing.id as string };
  const { data: tpl } = await supabase.from("plan_templates").select("info").eq("id", routine.template_id).maybeSingle();
  if (!tpl) return { error: "Modelo não encontrado." };
  const p = periodOf(from, routine.interval_days);
  const { contents } = await generateContents(routine.lessons, p.from, p.to, withDefaults(routine.defaults), routine.group_mode, tpl.info as TemplateInfo, routine.use_ai);
  if (!contents.length) return { error: "Não há aulas no planejamento anual para este período." };
  if (existing) {
    const { error } = await supabase.from("plan_docs").update({ contents, title: docTitle(p.from, p.to) }).eq("id", existing.id);
    if (error) return { error: dbError(error.message) };
    done();
    return { ok: true, id: existing.id as string };
  }
  const { data, error } = await supabase
    .from("plan_docs")
    .insert({ template_id: routine.template_id, routine_id: routine.id, class_id: (r as { class_id?: string | null }).class_id ?? null, title: docTitle(p.from, p.to), period_from: p.from, period_to: p.to, contents })
    .select("id")
    .single();
  if (error) return { error: dbError(error.message) };
  done();
  return { ok: true, id: data.id as string };
}

// ---------- Planejamento avulso ------------------------------------------

export async function createSingleDoc(input: {
  templateId: string;
  classId: string | null;
  date: string;
  tema: string;
  objeto: string;
  habilidades: string;
  bimestre: string;
  defaults: SetupDefaults;
}) {
  if (!ISO.test(input.date)) return { error: "Escolha a data da aula." };
  if (!input.tema.trim() && !input.objeto.trim()) return { error: "Escreva pelo menos o tema ou os conteúdos da aula." };
  const supabase = await createClient();
  const { data: tpl } = await supabase.from("plan_templates").select("info").eq("id", input.templateId).maybeSingle();
  if (!tpl) return { error: "Escolha o modelo da escola." };
  const codes = input.habilidades.match(/\b(?:E[FI]\d{2}[A-Z]{2}\d{2}[A-Z]?|EM\d{2}[A-Z]{3}\d{3})\b/g) ?? [];
  const lesson: AnnualLesson = {
    date: input.date,
    bimestre: Number(input.bimestre) || null,
    kind: "Conteúdo",
    aulas: [{ titulo: input.tema.trim(), descricao: input.objeto.trim() }],
    bncc: codes,
    ref: "",
  };
  const d = withDefaults(input.defaults);
  const shape = templateShape(tpl.info as TemplateInfo);
  let content = alignOptions([buildContent([lesson], d)], shape)[0];
  if (!codes.length && input.habilidades.trim()) content.habilidades = [input.habilidades.trim()];
  const better = await improveWithAI([{ lessons: [lesson], draft: content }], shape, shape.limits, true);
  if (better) content = better[0];
  const { data, error } = await supabase
    .from("plan_docs")
    .insert({ template_id: input.templateId, class_id: input.classId || null, title: `Planejamento ${content.data}`, period_from: input.date, period_to: input.date, contents: [content] })
    .select("id")
    .single();
  if (error) return { error: dbError(error.message) };
  done();
  return { ok: true, id: data.id as string, ai: Boolean(better) };
}

// ---------- Edição e envio -----------------------------------------------

export async function saveDoc(id: string, contents: PlanContent[]) {
  if (!Array.isArray(contents) || contents.length > 40) return { error: "Conteúdo inválido." };
  const supabase = await createClient();
  const { error } = await supabase.from("plan_docs").update({ contents }).eq("id", id);
  if (error) return { error: dbError(error.message) };
  done();
  return { ok: true };
}

/** Refaz os textos pedagógicos de um planejamento com a IA. */
export async function improveDoc(id: string) {
  const supabase = await createClient();
  const { data: doc } = await supabase.from("plan_docs").select("contents, template_id").eq("id", id).maybeSingle();
  if (!doc) return { error: "Planejamento não encontrado." };
  const { data: tpl } = await supabase.from("plan_templates").select("info").eq("id", doc.template_id).maybeSingle();
  if (!tpl) return { error: "Modelo não encontrado." };
  const shape = templateShape(tpl.info as TemplateInfo);
  const contents = doc.contents as PlanContent[];
  const fake = (c: PlanContent): AnnualLesson => ({ date: "", bimestre: null, kind: "Conteúdo", aulas: [{ titulo: c.tema, descricao: c.objeto }], bncc: [], ref: c.paginas });
  const better = await improveWithAI(contents.map((c) => ({ lessons: [fake(c)], draft: c })), shape, shape.limits, true);
  if (!better) return { error: "A IA não respondeu agora. Tente de novo em instantes." };
  const { error } = await supabase.from("plan_docs").update({ contents: better }).eq("id", id);
  if (error) return { error: dbError(error.message) };
  done();
  return { ok: true, contents: better };
}

export async function deleteDoc(id: string) {
  const supabase = await createClient();
  const { error } = await supabase.from("plan_docs").delete().eq("id", id);
  if (error) return { error: dbError(error.message) };
  done();
  return { ok: true };
}
