/** Datas de envio (de N em N dias) e o período que cada envio cobre. */
import type { AnnualLesson, PlanContent } from "./types";
import { buildContent, fmtDate, lessonsBetween, type SetupDefaults } from "./content";
import { repairWords } from "./fix-text";

export function addDays(iso: string, n: number): string {
  const d = new Date(iso + "T12:00:00Z");
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

export const todayBR = () => new Date().toLocaleDateString("sv-SE", { timeZone: "America/Sao_Paulo" });

/** Um envio no dia `from` cobre as aulas de `from` até a véspera do próximo envio. */
export function periodOf(from: string, intervalDays: number) {
  return { from, to: addDays(from, intervalDays - 1) };
}

export function upcoming(nextSend: string, intervalDays: number, count: number) {
  return Array.from({ length: count }, (_, i) => periodOf(addDays(nextSend, i * intervalDays), intervalDays));
}

export const periodLabel = (from: string, to: string) => `${fmtDate(from).slice(0, 5)} a ${fmtDate(to)}`;

export function docTitle(from: string, to: string) {
  return `Planejamento ${periodLabel(from, to)}`;
}

/** Conteúdos de um envio: um planejamento por dia de aula, ou um só para o período. */
export function contentsFor(
  lessons: AnnualLesson[],
  from: string,
  to: string,
  defaults: SetupDefaults,
  mode: "dia" | "periodo",
): PlanContent[] {
  // conserta palavras com ligadura quebrada (anuais já enviados também)
  const ls = lessonsBetween(lessons, from, to).map((l) => ({
    ...l,
    aulas: l.aulas.map((a) => ({ titulo: repairWords(a.titulo), descricao: repairWords(a.descricao) })),
  }));
  defaults = Object.fromEntries(Object.entries(defaults).map(([k, v]) => [k, typeof v === "string" ? repairWords(v) : v])) as SetupDefaults;
  if (!ls.length) return [];
  if (mode === "periodo") {
    const label = ls.length > 1 ? `${fmtDate(ls[0].date).slice(0, 5)} a ${fmtDate(ls[ls.length - 1].date)}` : fmtDate(ls[0].date);
    return [buildContent(ls, defaults, { periodLabel: label })];
  }
  return ls.map((l) => buildContent([l], defaults));
}

/** Nome de arquivo seguro: "Planejamento_26-07_a_09-08-2027.pdf". */
export const fileNameFor = (title: string) =>
  title
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/\//g, "-")
    .replace(/[^\w\s-]/g, " ")
    .trim()
    .replace(/\s+/g, "_") + ".pdf";
