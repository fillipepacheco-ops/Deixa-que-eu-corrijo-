/**
 * Monta o conteúdo de um planejamento a partir das aulas do anual e dos dados fixos
 * do professor. As partes pedagógicas (objetivos, fixação, critérios, tarefa...)
 * saem de regras simples; a IA (ai.ts) pode reescrevê-las melhor por cima.
 */
import type { AnnualLesson, PlanContent } from "./types";
import { emptyContent } from "./types";
import { COMPETENCIAS_CURTAS, habilidadeText } from "./bncc";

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

function competencias(text: string, kind: Kind): string[] {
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
  c.competencias = competencias(allText, kind);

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

/** Agrupa as aulas do período: um planejamento por dia (padrão) ou um só para o período todo. */
export function lessonsBetween(all: AnnualLesson[], from: string, to: string): AnnualLesson[] {
  return all.filter((l) => l.date >= from && l.date <= to).sort((a, b) => a.date.localeCompare(b.date));
}
