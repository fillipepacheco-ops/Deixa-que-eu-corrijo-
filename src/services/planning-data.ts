/** Leitura e montagem dos planejamentos (servidor). */
import type { SupabaseClient } from "@supabase/supabase-js";
import type { AnnualLesson, PlanContent, TemplateInfo } from "@/lib/planning/types";
import { fillTemplate, sameOption } from "@/lib/planning/fill";
import { readPdfItems } from "@/lib/planning/pdf-items";
import { detectTemplate } from "@/lib/planning/template";
import { DEFAULTS, type SetupDefaults } from "@/lib/planning/content";
import { contentsFor } from "@/lib/planning/schedule";
import { improveWithAI } from "@/lib/planning/ai";
import { bnccText, suggestCompetencias, suggestHabilidades } from "@/lib/planning/bncc-match";
import { isEM } from "@/lib/planning/content";
import { loadExamFonts } from "./assessment-data";
import { classIdsOfCurrent } from "./school-context";

export interface TemplateRow {
  id: string;
  name: string;
  school_id: string | null;
  info: TemplateInfo;
}

export interface RoutineRow {
  id: string;
  class_id: string | null;
  template_id: string;
  name: string;
  annual_name: string | null;
  defaults: SetupDefaults;
  lessons: AnnualLesson[];
  group_mode: "dia" | "periodo";
  first_send: string;
  interval_days: number;
  use_ai: boolean;
}

export interface DocRow {
  id: string;
  template_id: string;
  routine_id: string | null;
  title: string;
  period_from: string | null;
  period_to: string | null;
  contents: PlanContent[];
  updated_at: string;
}

export const b64ToBytes = (b64: string) => Uint8Array.from(Buffer.from(b64, "base64"));

/** A tabela ainda não existe (atualização do banco pendente)? */
export const missingTable = (msg?: string | null) => Boolean(msg && /plan_(templates|routines|docs)|does not exist|schema cache/i.test(msg));

export function withDefaults(d: Partial<SetupDefaults> | null | undefined): SetupDefaults {
  return { ...DEFAULTS, ...(d ?? {}), aulasPorDia: { ...(d?.aulasPorDia ?? {}) } };
}

/** Caixinhas e tamanhos do modelo (para a IA só escolher o que existe). */
export function templateShape(info: TemplateInfo) {
  const recursos = info.fields.filter((f) => f.type === "check" && f.key === "recursos").map((f) => (f.type === "check" ? f.label : ""));
  const avaliacao = info.fields.filter((f) => f.type === "check" && f.key === "avaliacao").map((f) => (f.type === "check" ? f.label : ""));
  const count = (k: string, dflt: number) => {
    const f = info.fields.find((x) => x.type === "lines" && x.key === k);
    return f && f.type === "lines" ? Math.max(1, f.lines.length) : dflt;
  };
  return {
    recursos: recursos.length ? recursos : ["Livro didático", "Quadro", "Datashow / Projetor", "Folhas impressas", "Notebook / Computador", "Vídeos"],
    avaliacao: avaliacao.length ? avaliacao : ["Observação", "Atividade individual", "Atividade em grupo", "Correção coletiva", "Exercícios", "Oralidade"],
    limits: { objetivos: count("objetivos", 3), criterios: count("criterios", 4), competencias: Math.min(3, count("competencias", 2)) },
  };
}

/** Usa exatamente os nomes das caixinhas do modelo ("Datashow" → "Datashow / Projetor"). */
export function alignOptions(contents: PlanContent[], shape: { recursos: string[]; avaliacao: string[] }): PlanContent[] {
  const align = (vals: string[], opts: string[]) => {
    const out: string[] = [];
    for (const v of vals) {
      const hit = opts.find((o) => sameOption(o, v));
      if (hit && !out.includes(hit)) out.push(hit);
    }
    return out;
  };
  return contents.map((c) => ({ ...c, recursos: align(c.recursos, shape.recursos), avaliacao: align(c.avaliacao, shape.avaliacao) }));
}

/**
 * Completa com a BNCC oficial (todas as disciplinas, sem IA):
 * - código sem texto → texto oficial; sem habilidades → as mais ligadas ao conteúdo;
 * - competências específicas da disciplina da turma (as de Matemática já vêm prontas).
 */
export function enrichBncc(contents: PlanContent[], lessons: AnnualLesson[] = []): PlanContent[] {
  return contents.map((c) => {
    const text = `${c.tema}. ${c.objeto}`;
    let habilidades = c.habilidades
      .map((h) => {
        // código (com ou sem texto) → texto oficial do MEC
        const code = h.trim().match(/^\(?([A-Z]{2}\d{2}[A-Z]{2,3}\d{2,3}[A-Z]?)\)?/)?.[1];
        const t = code ? bnccText(code) : null;
        if (!t) return h;
        return /…$/.test(h) && h.length < t.length ? h : `(${code}) ${t}`;
      })
      .filter(Boolean);
    if (!habilidades.length) habilidades = suggestHabilidades({ text, tema: c.tema, disciplina: c.disciplina, serie: c.serie });
    let competencias = c.competencias;
    if (!/matem/i.test(c.disciplina)) {
      const sug = suggestCompetencias({ text, disciplina: c.disciplina, serie: c.serie, em: isEM(lessons, c.serie) });
      if (sug.length) competencias = sug;
    }
    return { ...c, habilidades, competencias };
  });
}

/** Conteúdo de um envio: regras e, se der, a IA melhora as partes pedagógicas. */
export async function generateContents(
  lessons: AnnualLesson[],
  from: string,
  to: string,
  defaults: SetupDefaults,
  mode: "dia" | "periodo",
  info: TemplateInfo,
  useAi: boolean,
): Promise<{ contents: PlanContent[]; ai: boolean }> {
  const shape = templateShape(info);
  const inPeriod = lessons.filter((l) => l.date >= from && l.date <= to);
  const drafts = enrichBncc(alignOptions(contentsFor(lessons, from, to, defaults, mode), shape), inPeriod);
  if (!useAi || !drafts.length) return { contents: drafts, ai: false };
  const inRange = lessons.filter((l) => l.date >= from && l.date <= to).sort((a, b) => a.date.localeCompare(b.date));
  const items = mode === "periodo" ? [{ lessons: inRange, draft: drafts[0] }] : drafts.map((d, i) => ({ lessons: [inRange[i]], draft: d }));
  const better = await improveWithAI(items, shape, shape.limits);
  return better ? { contents: better, ai: true } : { contents: drafts, ai: false };
}

export async function loadTemplatePdf(supabase: SupabaseClient, id: string) {
  const { data } = await supabase.from("plan_templates").select("id, name, info, pdf_base64").eq("id", id).maybeSingle();
  if (!data) return null;
  return { id: data.id as string, name: data.name as string, info: data.info as TemplateInfo, pdf: b64ToBytes(data.pdf_base64 as string) };
}

/**
 * Relê o modelo com a versão atual do leitor (melhorias valem também para modelos
 * já enviados), mantendo a cor de fundo medida no envio. Se falhar, usa o que foi salvo.
 */
async function freshInfo(pdf: Uint8Array, saved: TemplateInfo): Promise<TemplateInfo> {
  try {
    // no servidor o pdf.js usa um "worker" na mesma thread: carrega junto (senão o empacotador não o inclui)
    const g = globalThis as { pdfjsWorker?: unknown };
    if (!g.pdfjsWorker) g.pdfjsWorker = await import("pdfjs-dist/legacy/build/pdf.worker.mjs");
    const pdfjs = await import("pdfjs-dist/legacy/build/pdf.mjs");
    const { items, pages } = await readPdfItems(pdfjs, pdf);
    const info = detectTemplate(items, pages);
    if (info.fields.length < Math.max(3, saved.fields.length * 0.6)) return saved;
    for (const f of info.fields) {
      if (f.type !== "lines") continue;
      const old = saved.fields.find((o) => o.type === "lines" && o.key === f.key && o.page === f.page);
      if (old && old.type === "lines" && old.bg) f.bg = old.bg;
    }
    return info;
  } catch (e) {
    console.error("planejamento: releitura do modelo falhou", e);
    return saved;
  }
}

export async function renderPlanPdf(pdf: Uint8Array, info: TemplateInfo, contents: PlanContent[]) {
  const [fonts, current] = await Promise.all([loadExamFonts(), freshInfo(pdf, info)]);
  return fillTemplate(pdf, current, contents, fonts?.regular ?? null);
}

export async function buildDocPdf(supabase: SupabaseClient, docId: string, item?: number) {
  const { data: doc } = await supabase.from("plan_docs").select("id, title, template_id, contents").eq("id", docId).maybeSingle();
  if (!doc) return null;
  const tpl = await loadTemplatePdf(supabase, doc.template_id as string);
  if (!tpl) return null;
  let contents = (doc.contents ?? []) as PlanContent[];
  let title = doc.title as string;
  // um planejamento só (um arquivo por aula)
  if (item !== undefined && contents[item]) {
    contents = [contents[item]];
    title = `Planejamento ${contents[0].data || title}`;
  }
  const bytes = await renderPlanPdf(tpl.pdf, tpl.info, contents);
  return { bytes, title };
}

/** Turmas (da escola escolhida no topo, se houver) para separar os planejamentos. */
export async function loadPlanClasses(supabase: SupabaseClient) {
  const only = await classIdsOfCurrent(supabase);
  const { data } = await supabase.from("classes").select("id, name").order("name");
  return ((data ?? []) as { id: string; name: string }[]).filter((c) => !only || only.includes(c.id));
}
