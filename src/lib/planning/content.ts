/**
 * Monta o conteúdo de um planejamento a partir das aulas do anual e dos dados fixos
 * do professor. As partes pedagógicas (objetivos, fixação, critérios, tarefa...)
 * saem de regras simples; a IA (ai.ts) pode reescrevê-las melhor por cima.
 */
import type { AnnualLesson, PlanContent } from "./types";
import { emptyContent } from "./types";
import { COMPETENCIAS_CURTAS, COMPETENCIAS_EM_CURTAS, habilidadeText } from "./bncc";

export interface SetupDefaults {
  escola: string;
  professor: string;
  serie: string;
  turma: string;
  disciplina: string;
  livro: string;
  minutosAula: number;
  aulasPorDia: Record<string, number>; // "4" (quinta) → 2; vazio = conta as "Aula N:" do anual
}

export const DEFAULTS: SetupDefaults = {
  escola: "",
  professor: "",
  serie: "",
  turma: "",
  disciplina: "",
  livro: "",
  minutosAula: 50,
  aulasPorDia: {},
};

export const fmtDate = (iso: string) => {
  const [y, m, d] = iso.split("-");
  return `${d}/${m}/${y}`;
};
const lowerFirst = (s: string) => (s && !/^[A-Z]{2,}/.test(s) ? s[0].toLowerCase() + s.slice(1) : s);

/** "Exercícios: Números reais: irracionais" → "números reais: irracionais" */
export function topicOf(titulo: string): string {
  const m = titulo.match(/^(Exerc[íi]cios(?: e corre[çc][ãa]o)?|Corre[çc][ãa]o comentada|Plant[ãa]o de d[úu]vidas[^:]*|Revis[ãa]o[^:]*)\s*:\s*(.+)$/i);
  return lowerFirst((m ? m[2] : titulo).trim());
}

type Kind = "conteudo" | "exercicios" | "revisao";
export function kindOf(lessons: AnnualLesson[]): Kind {
  const k = lessons.map((l) => l.kind + " " + l.aulas.map((a) => a.titulo).join(" ")).join(" ");
  if (/conte[úu]do/i.test(lessons[0]?.kind ?? "")) return "conteudo";
  if (/revis/i.test(k) && !/exerc/i.test(lessons[0]?.kind ?? "")) return "revisao";
  return "exercicios";
}

function unique<T>(xs: T[]): T[] {
  return [...new Set(xs)];
}

/** Turma do Ensino Médio? (códigos EM13…, "série", "médio" ou 1º–3º ano sem códigos do Fundamental) */
export function isEM(lessons: AnnualLesson[], serie: string): boolean {
  const codes = lessons.flatMap((l) => l.bncc);
  if (codes.some((c) => /^EM\d/.test(c))) return true;
  if (codes.some((c) => /^E[FI]\d/.test(c))) return false;
  return /m[ée]dio|\bEM\b|s[ée]rie/i.test(serie) || /^\s*[123]\s*[º°o]?\s*ano/i.test(serie);
}

function competenciasEM(text: string, kind: Kind): string[] {
  const t = text.toLowerCase();
  const picks = new Set<number>([2]); // CE3
  if (/gr[áa]fico|tabela|representa|plano cartesiano|diagrama/.test(t)) picks.add(3);
  if (kind === "conteudo") picks.add(4);
  else picks.add(0);
  if (/financ|juros|pesquisa|social|ambient/.test(t)) picks.add(1);
  return [...picks].sort((a, b) => a - b).slice(0, 3).map((i) => COMPETENCIAS_EM_CURTAS[i]);
}

function competencias(text: string, kind: Kind, em = false): string[] {
  if (em) return competenciasEM(text, kind);
  const t = text.toLowerCase();
  const picks = new Set<number>([2]); // CE3
  if (kind === "conteudo") picks.add(1); // CE2
  else picks.add(5); // CE6
  if (/financ|juros|porcent|consumo|imposto|pesquisa|gr[áa]fico|m[íi]dia|social/.test(t)) picks.add(3); // CE4
  if (/planilha|calculadora|software|tecnolog|digital/.test(t)) picks.add(4); // CE5
  if (kind !== "conteudo" && /grupo|coletiv|corre[çc][ãa]o/.test(t)) picks.add(7); // CE8
  return [...picks].sort((a, b) => a - b).slice(0, 3).map((i) => COMPETENCIAS_CURTAS[i]);
}

/** Planejamento de UM dia (ou de vários dias juntos, se lessons tiver mais de um). */
export function buildContent(lessons: AnnualLesson[], d: SetupDefaults, opts: { periodLabel?: string } = {}): PlanContent {
  const c = emptyContent();
  if (!lessons.length) return c;
  if (lessons.length > 1) return buildPeriod(lessons, d, opts.periodLabel);
  const first = lessons[0];
  const aulas = lessons.flatMap((l) => l.aulas);
  const kind = kindOf(lessons);
  const titulos = unique(aulas.map((a) => a.titulo).filter(Boolean));
  const topics = unique(titulos.map(topicOf));
  const topic = topics.join("; ");
  const refs = unique(lessons.map((l) => l.ref).filter(Boolean));
  const allText = aulas.map((a) => `${a.titulo} ${a.descricao}`).join(" ");

  c.escola = d.escola;
  c.professor = d.professor;
  c.serie = d.serie;
  c.turma = d.turma;
  c.disciplina = d.disciplina;
  c.livro = d.livro;
  c.bimestre = first.bimestre ? `${first.bimestre}º Bimestre` : "";
  c.data = opts.periodLabel ?? fmtDate(first.date);

  const nAulas = lessons.reduce((s, l) => {
    const wd = String(new Date(l.date + "T12:00:00").getDay());
    return s + (d.aulasPorDia[wd] || l.aulas.length || 1);
  }, 0);
  c.tempo = `${nAulas} ${nAulas === 1 ? "aula" : "aulas"} (${nAulas * (d.minutosAula || 50)} min)`;
  c.paginas = refs.join("; ");

  c.tema = titulos.join(" / ");
  c.objeto = aulas.map((a) => a.descricao).filter(Boolean).join(" ");
  c.habilidades = unique(lessons.flatMap((l) => l.bncc)).map(habilidadeText);
  c.competencias = competencias(allText, kind, isEM(lessons, d.serie));

  if (kind === "conteudo") {
    c.objetivos = [
      ...topics.slice(0, 2).map((t) => `Compreender ${t}.`),
      `Aplicar os conceitos estudados na resolução de situações-problema.`,
    ].slice(0, 3);
    c.recursos = ["Livro didático", "Quadro", "Datashow / Projetor", "Slides / Apresentações"];
    if (/planilha|calculadora|computador/i.test(allText)) c.recursos.push("Notebook / Computador");
    c.avaliacao = ["Observação", "Oralidade", "Exercícios", "Registro no caderno"];
    c.fixacao = `Resolução de exercícios do livro${refs.length ? ` (${refs.join("; ")})` : ""} sobre ${topic}, com correção no quadro e registro no caderno.`;
    c.criterios = [
      "Participação e atenção durante a explicação",
      `Compreensão de ${topics[0] ?? "conteúdo"}`,
      "Resolução correta das atividades propostas",
      "Organização do registro no caderno",
    ];
    c.tarefa = `Exercícios do livro${refs.length ? ` (${refs.join("; ")})` : ""} sobre ${topic}.`;
  } else if (kind === "exercicios") {
    c.objetivos = [
      `Resolver exercícios sobre ${topic}.`,
      "Identificar e corrigir os erros mais comuns, com a correção comentada.",
      "Consolidar o conteúdo e tirar dúvidas antes da avaliação.",
    ];
    c.recursos = ["Livro didático", "Quadro", "Folhas impressas"];
    c.avaliacao = ["Atividade individual", "Exercícios", "Correção coletiva", "Observação"];
    c.fixacao = `Lista de exercícios resolvida em sala com acompanhamento individual, seguida de correção comentada no quadro.`;
    c.criterios = [
      "Empenho na resolução da lista",
      "Uso correto dos procedimentos",
      "Participação na correção coletiva",
      "Registro das correções no caderno",
    ];
    c.tarefa = `Concluir os exercícios da lista sobre ${topic} que não foram terminados em sala.`;
  } else {
    c.objetivos = [
      `Retomar os principais conceitos: ${topic}.`,
      "Resolver questões-modelo da avaliação bimestral.",
      "Identificar e esclarecer as dúvidas que ainda restam.",
    ];
    c.recursos = ["Quadro", "Folhas impressas", "Livro didático"];
    c.avaliacao = ["Exercícios", "Correção coletiva", "Oralidade", "Observação"];
    c.fixacao = "Revisão dirigida com questões-modelo e simulado comentado, com correção coletiva.";
    c.criterios = ["Participação na revisão", "Domínio dos conteúdos do bimestre", "Resolução das questões-modelo", "Autonomia para tirar dúvidas"];
    c.tarefa = "Estudar para a avaliação revisando o caderno e as listas do bimestre.";
  }
  c.mensagem = `Olá, famílias! Hoje, em ${d.disciplina || "aula"}, trabalhamos ${topic}. Tarefa de casa: ${lowerFirst(c.tarefa)}`;
  return c;
}

/**
 * UMA ficha para o período todo (ex.: quinzena): junta os conteúdos das aulas,
 * cita os dias de exercícios/revisão e soma o tempo.
 */
function buildPeriod(lessons: AnnualLesson[], d: SetupDefaults, label?: string): PlanContent {
  const c = emptyContent();
  const first = lessons[0];
  const last = lessons[lessons.length - 1];
  const isContent = (l: AnnualLesson) => /conte[úu]do/i.test(l.kind);
  const contentAulas = lessons.filter(isContent).flatMap((l) => l.aulas);
  const otherAulas = lessons.filter((l) => !isContent(l)).flatMap((l) => l.aulas);
  const allAulas = lessons.flatMap((l) => l.aulas);
  const topics = unique((contentAulas.length ? contentAulas : allAulas).map((a) => a.titulo).filter(Boolean)).map((t) => topicOf(t));
  const practiceTopics = unique(otherAulas.map((a) => topicOf(a.titulo)).filter(Boolean));
  const refs = unique(lessons.map((l) => l.ref).filter(Boolean));
  const allText = allAulas.map((a) => `${a.titulo} ${a.descricao}`).join(" ");
  const hasExerc = lessons.some((l) => /exerc|corre/i.test(l.kind));
  const hasRev = lessons.some((l) => /revis/i.test(l.kind));

  c.escola = d.escola;
  c.professor = d.professor;
  c.serie = d.serie;
  c.turma = d.turma;
  c.disciplina = d.disciplina;
  c.livro = d.livro;
  const bims = unique(lessons.map((l) => l.bimestre).filter((b): b is number => Boolean(b)));
  c.bimestre = bims.map((b) => `${b}º`).join(" e ") + (bims.length ? " Bimestre" : "");
  c.data = label ?? `${fmtDate(first.date).slice(0, 5)} a ${fmtDate(last.date)}`;
  const nAulas = lessons.reduce((s, l) => {
    const wd = String(new Date(l.date + "T12:00:00").getDay());
    return s + (d.aulasPorDia[wd] || l.aulas.length || 1);
  }, 0);
  c.tempo = `${nAulas} aulas (${nAulas * (d.minutosAula || 50)} min) em ${lessons.length} dias`;
  c.paginas = refs.join("; ");

  const cap = (t: string) => (t ? t[0].toUpperCase() + t.slice(1) : t);
  const joined = topics.map(cap).join("; ");
  c.tema = joined.length <= 115 || topics.length < 3 ? joined : `${cap(topics[0])}; ${topics[1]} e outros`;
  // objeto: os conteúdos do período (títulos), sem as descrições longas
  const parts = topics.map(cap);
  if (hasExerc) parts.push(`Exercícios com correção comentada e plantão de dúvidas${practiceTopics.length ? ` (${practiceTopics.join("; ")})` : ""}`);
  if (hasRev) parts.push("Revisão para a avaliação");
  c.objeto = parts.join("; ") + ".";
  const codes = unique(lessons.flatMap((l) => l.bncc));
  // muitas habilidades: versão curta de cada uma, para caber no quadro
  c.habilidades = codes.map((k) => (codes.length > 2 ? habilidadeText(k, 95) : habilidadeText(k)));
  const em = isEM(lessons, d.serie);
  c.competencias = competencias(allText, hasExerc ? "exercicios" : "conteudo", em).slice(0, 3);
  if (!em && contentAulas.length && hasExerc && !c.competencias.some((x) => x.startsWith("CE2"))) c.competencias.unshift(COMPETENCIAS_CURTAS[1]);
  c.competencias = c.competencias.slice(0, 3);

  const main = topics.slice(0, 2);
  c.objetivos = [
    ...main.map((t) => `Compreender ${lowerFirst(t)}.`),
    hasExerc ? "Aplicar os conteúdos em exercícios e situações-problema." : "Aplicar os conceitos na resolução de problemas.",
  ].slice(0, 3);
  const rec = new Set(["Livro didático", "Quadro", "Datashow / Projetor"]);
  if (hasExerc || hasRev) rec.add("Folhas impressas");
  if (contentAulas.length) rec.add("Slides / Apresentações");
  if (/planilha|calculadora|computador/i.test(allText)) rec.add("Notebook / Computador");
  c.recursos = [...rec];
  const av = new Set(["Observação", "Exercícios", "Registro no caderno"]);
  if (hasExerc) ["Atividade individual", "Correção coletiva"].forEach((x) => av.add(x));
  if (contentAulas.length) av.add("Oralidade");
  c.avaliacao = [...av];
  c.fixacao = `Exercícios do livro${refs.length ? ` (${refs.join("; ")})` : ""} e listas em sala, com correção comentada no quadro e plantão de dúvidas.`;
  c.criterios = ["Participação nas aulas", "Compreensão dos conteúdos", "Resolução correta dos exercícios", "Registro organizado no caderno"];
  c.tarefa = `Exercícios do livro${refs.length ? ` (${refs.join("; ")})` : ""} sobre os conteúdos do período.`;
  c.mensagem = `Olá, famílias! Neste período, em ${d.disciplina || "aula"}, trabalhamos: ${topics.map(lowerFirst).join("; ")}. As tarefas são exercícios do livro${refs.length ? ` (${refs.join("; ")})` : ""}.`;
  return c;
}

/** Agrupa as aulas do período: um planejamento por dia (padrão) ou um só para o período todo. */
export function lessonsBetween(all: AnnualLesson[], from: string, to: string): AnnualLesson[] {
  return all.filter((l) => l.date >= from && l.date <= to).sort((a, b) => a.date.localeCompare(b.date));
}
