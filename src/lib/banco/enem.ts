/**
 * BANCO DE QUESTÕES — ENEM: 1º dia (Linguagens e Ciências Humanas) e 2º dia
 * (Ciências da Natureza e Matemática), caderno amarelo/azul conforme o ano.
 *
 * Questões extraídas das provas oficiais com texto fiel e as figuras recortadas
 * no lugar exato de cada uma ([[img:...]]), gabarito oficial e classificação
 * área › disciplina › tópico › subtópico (uma questão pode ter mais de uma).
 */
import data from "@/data/banco/enem.json";
import pasData from "@/data/banco/pas1.json";
import pasTexts from "@/data/banco/pas1_textos.json";
import pas2Data from "@/data/banco/pas2.json";
import pas2Texts from "@/data/banco/pas2_textos.json";
import pas3Data from "@/data/banco/pas3.json";
import pas3Texts from "@/data/banco/pas3_textos.json";
import itaData from "@/data/banco/ita.json";
import itaTexts from "@/data/banco/ita_textos.json";
import imeData from "@/data/banco/ime.json";
import afaData from "@/data/banco/afa.json";
import afaTexts from "@/data/banco/afa_textos.json";
import unbData from "@/data/banco/unb.json";
import unbTexts from "@/data/banco/unb_textos.json";
import enemTexts from "@/data/banco/enem_textos.json";
import tax from "@/data/banco/taxonomia.json";
import { stripInline } from "@/lib/assessment/inline-images";
import { OPTION_LABELS } from "@/lib/assessment/question-form";

export interface BankQuestion {
  id: string;
  /** ano de aplicação */
  y: number;
  /** número da questão na prova */
  n: number;
  area: string;
  /** disciplina principal */
  d: string;
  /** [disciplina, tópico, subtópico] */
  tags: [string, string, string][];
  /** enunciado (parágrafos separados por \n, fórmulas e figuras marcadas) */
  st: string;
  /** alternativas A–E */
  op: string[];
  /** gabarito oficial (null = anulada) */
  ans: string | null;
  nul: boolean;
  /** questões 1–5 do 1º dia: língua estrangeira escolhida (i = inglês, e = espanhol) */
  lang?: "i" | "e";
  /** prova de origem: ausente = ENEM; "pas1"/"pas2"/"pas3" = PAS/UnB 1.ª/2.ª/3.ª etapa; "ita" = vestibular do ITA (1ª fase); "ime" = vestibular do IME (prova objetiva); "afa" = exame de admissão da AFA (CFOAV/CFOINT/CFOINF, versão A); "unb" = Vestibular UnB (Cebraspe) */
  src?: "pas1" | "pas2" | "pas3" | "ita" | "ime" | "afa" | "unb";
  /** Vestibular UnB: caderno (2 = Prova de Conhecimentos II, 3 = Prova de Conhecimentos III) */
  cad?: 2 | 3;
  /** texto da questão só para a busca (no ITA o enunciado é o recorte fiel da prova) */
  tx?: string;
  /** tipo do item (ausente = múltipla escolha A–E). PAS: certo/errado (A), numérico (B), 4 opções (C), discursivo (D) */
  type?: "multiple_choice" | "true_false" | "numeric" | "essay";
  /** texto-base compartilhado (id em enem_textos/pas1_textos/pas2_textos.json) */
  ctx?: string;
}

export interface TaxDiscipline {
  d: string;
  topics: { t: string; subs: string[] }[];
}

const LANG_ORDER = { i: 0, e: 1 } as const;
export const ENEM_QUESTIONS = (data as unknown as BankQuestion[])
  .slice()
  .sort((a, b) => b.y - a.y || a.n - b.n || (a.lang ? LANG_ORDER[a.lang] : 0) - (b.lang ? LANG_ORDER[b.lang] : 0));
export const TAXONOMY = tax as unknown as TaxDiscipline[];
export const ENEM_YEARS = [...new Set(ENEM_QUESTIONS.map((q) => q.y))].sort((a, b) => b - a);

/** PAS/UnB 1.ª etapa (subprogramas 2016–2025): itens com o texto-base ligado a cada um. */
export const PAS_QUESTIONS = (pasData as unknown as BankQuestion[]).slice().sort((a, b) => b.y - a.y || a.n - b.n);
/** PAS/UnB 2.ª etapa (provas de 2016–2025). */
export const PAS2_QUESTIONS = (pas2Data as unknown as BankQuestion[]).slice().sort((a, b) => b.y - a.y || a.n - b.n);
/** PAS/UnB 3.ª etapa (provas de 2018–2025). */
export const PAS3_QUESTIONS = (pas3Data as unknown as BankQuestion[]).slice().sort((a, b) => b.y - a.y || a.n - b.n);
/** ITA, 1ª fase (2019–2026): recortes fiéis da prova, com gabarito oficial. */
export const ITA_QUESTIONS = (itaData as unknown as BankQuestion[]).slice().sort((a, b) => b.y - a.y || a.n - b.n);
/** IME, prova objetiva (ano = ano do vestibular: 2026 = vestibular 2025/2026). */
export const IME_QUESTIONS = (imeData as unknown as BankQuestion[]).slice().sort((a, b) => b.y - a.y || a.n - b.n);
/** AFA, provas objetivas (ano = ano do exame: EA 2025 = prova aplicada em 2024), 4 alternativas. */
export const AFA_QUESTIONS = (afaData as unknown as BankQuestion[]).slice().sort((a, b) => b.y - a.y || a.n - b.n);
/** Vestibular UnB (2019, 2022–2025): Provas de Conhecimentos II e III, itens do Cebraspe; a língua estrangeira fica de fora. */
export const UNB_QUESTIONS = (unbData as unknown as BankQuestion[]).slice().sort((a, b) => b.y - a.y || (a.cad ?? 0) - (b.cad ?? 0) || a.n - b.n);
/** Concursos militares (ITA, IME e AFA). */
export const isMilitary = (q: BankQuestion) => q.src === "ita" || q.src === "ime" || q.src === "afa";
/** Item no formato Cebraspe (PAS de qualquer etapa ou Vestibular UnB): itens tipo A, B, C e D. */
export const isPas = (q: BankQuestion) => !!q.src && (q.src.startsWith("pas") || q.src === "unb");
const CTX_TEXTS = {
  ...(enemTexts as unknown as Record<string, string>),
  ...(pasTexts as unknown as Record<string, string>),
  ...(pas2Texts as unknown as Record<string, string>),
  ...(pas3Texts as unknown as Record<string, string>),
  ...(itaTexts as unknown as Record<string, string>),
  ...(afaTexts as unknown as Record<string, string>),
  ...(unbTexts as unknown as Record<string, string>),
};
/** Texto-base de uma questão (o mesmo para todas as questões ligadas a ele). */
export function contextText(q: BankQuestion): string {
  return q.ctx ? (CTX_TEXTS[q.ctx] ?? "") : "";
}
/** Questões que compartilham o texto-base desta (em ordem). */
const ctxMembers = new Map<string, BankQuestion[]>();
for (const q of [...ENEM_QUESTIONS, ...PAS_QUESTIONS, ...PAS2_QUESTIONS, ...PAS3_QUESTIONS, ...ITA_QUESTIONS, ...IME_QUESTIONS, ...AFA_QUESTIONS, ...UNB_QUESTIONS]) if (q.ctx) ctxMembers.set(q.ctx, [...(ctxMembers.get(q.ctx) ?? []), q]);
for (const l of ctxMembers.values()) l.sort((a, b) => a.n - b.n);
export function contextItems(q: BankQuestion): BankQuestion[] {
  return q.ctx ? (ctxMembers.get(q.ctx) ?? [q]) : [q];
}

/** Todo o banco: ENEM e PAS. */
export const BANK_QUESTIONS = [...ENEM_QUESTIONS, ...PAS_QUESTIONS, ...PAS2_QUESTIONS, ...PAS3_QUESTIONS, ...UNB_QUESTIONS, ...ITA_QUESTIONS, ...IME_QUESTIONS, ...AFA_QUESTIONS];
export const BANK_SOURCES = [
  { id: "enem", label: "ENEM" },
  { id: "pas1", label: "PAS 1 (UnB)" },
  { id: "pas2", label: "PAS 2 (UnB)" },
  { id: "pas3", label: "PAS 3 (UnB)" },
  { id: "unb", label: "Vestibular UnB" },
  { id: "ita", label: "ITA" },
  { id: "ime", label: "IME" },
  { id: "afa", label: "AFA" },
] as const;
export const BANK_YEARS = [...new Set(BANK_QUESTIONS.map((q) => q.y))].sort((a, b) => b - a);
const AREA_ORDER = ["Linguagens", "Ciências Humanas", "Ciências da Natureza", "Matemática"];
const areaRank = (a: string) => AREA_ORDER.findIndex((p) => a.startsWith(p));
export const ENEM_AREAS = [...new Set(BANK_QUESTIONS.map((q) => q.area))].sort((a, b) => areaRank(a) - areaRank(b));

export interface BankFilter {
  /** prova: "enem" ou "pas1" */
  fonte?: string | null;
  ano?: number | null;
  area?: string | null;
  d?: string | null;
  t?: string | null;
  s?: string | null;
  q?: string | null;
  /** esconder as anuladas */
  semAnuladas?: boolean;
  /** PAS e Vestibular UnB: tipo do item (A = certo ou errado, B = numérico, C = múltipla escolha, D = discursivo) */
  tipo?: string | null;
}

const fold = (s: string) =>
  s
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase();

const searchIndex = new Map<string, string>();
function searchable(q: BankQuestion) {
  let s = searchIndex.get(q.id);
  if (!s) {
    s = fold(stripInline([contextText(q), q.st, ...q.op, q.tx ?? ""].join(" "), " ").replace(/\\frac\{([^}]*)\}\{([^}]*)\}/g, "$1/$2").replace(/[_^]\{([^}]*)\}/g, "$1"));
    searchIndex.set(q.id, s);
  }
  return s;
}

/** Questões que passam no filtro (todas as palavras da busca precisam aparecer). */
/**
 * Busca pelo número e/ou ano: "2025 101", "101/2025", "questão 150 2019", "ENEM 2022 q95", "135".
 * Só vale quando a busca tem apenas números e essas palavras.
 */
export function parseLocator(q: string | null | undefined): { ano: number | null; num: number | null; lang?: "i" | "e" } | null {
  const t = fold(q ?? "").replace(/[^a-z0-9]+/g, " ").replace(/\bpas ?[123]\b/g, "pas").trim();
  if (!t || !/\d/.test(t)) return null;
  const toks = t.split(" ").filter((w) => !["enem", "pas", "pas1", "pas2", "pas3", "unb", "vestibular", "ita", "ime", "afa", "item", "itens", "questao", "questoes", "q", "n", "no", "num", "numero", "ano", "de", "do", "da"].includes(w));
  let ano: number | null = null;
  let num: number | null = null;
  let lang: "i" | "e" | undefined;
  for (const w of toks) {
    if (["ingles", "english"].includes(w)) {
      lang = "i";
      continue;
    }
    if (["espanhol", "espanol"].includes(w)) {
      lang = "e";
      continue;
    }
    const m = /^q?(\d+)([ie])?$/.exec(w);
    if (!m) return null;
    const v = Number(m[1]);
    if (m[2]) lang = m[2] as "i" | "e";
    if (m[1].length === 4 && v >= 2000 && ano === null) ano = v;
    else if (v >= 1 && v <= 180 && num === null) num = v;
    else return null;
  }
  if (ano === null && num === null) return null;
  return lang ? { ano, num, lang } : { ano, num };
}

/** Palavras que não ajudam a achar a questão ("questão dos times de futebol de 2025"). */
const STOP = new Set(
  (
    "a o e os as um uma uns umas de da do das dos em na no nas nos num numa por pela pelo pelas pelos para pra pro com sem sob sobre " +
    "que qual quais quem como onde quando se sua seu suas seus ao aos ate entre tem ter tinha mais menos muito muita " +
    "questao questoes enem prova provas exame ano anos dia fala falando falava trata tratando envolve envolvendo aborda abordando " +
    "tema assunto aquela aquele aquelas aqueles essa esse essas esses esta este isso aquilo tipo sobre mostra mostrando aparece " +
    "texto imagem figura grafico tabela me eu quero achar procuro buscar encontrar pas pas1 pas2 pas3 unb vestibular ita item itens"
  ).split(" "),
);

/** Forma básica de uma palavra: tira o plural ("times" → "time", "jogadores" → "jogador", "questoes" → "questao"). */
function stem(w: string) {
  if (w.length <= 3) return w;
  if (/oes$|aes$/.test(w)) return w.slice(0, -3) + "ao";
  if (/ais$/.test(w)) return w.slice(0, -2) + "l";
  if (/eis$/.test(w) && w.length > 5) return w.slice(0, -2) + "l";
  if (/[rz]es$/.test(w)) return w.slice(0, -2);
  if (/ns$/.test(w)) return w.slice(0, -2) + "m";
  if (/s$/.test(w) && !/ss$/.test(w)) return w.slice(0, -1);
  return w;
}

const tokenIndex = new Map<string, string[]>();
function tokens(q: BankQuestion) {
  let t = tokenIndex.get(q.id);
  if (!t) {
    const tagText = fold(q.tags.map(([d, tp, sb]) => `${d} ${tp} ${sb}`).join(" "));
    t = [...new Set((searchable(q) + " " + tagText).split(/[^a-z0-9]+/).filter(Boolean).map(stem))];
    tokenIndex.set(q.id, t);
  }
  return t;
}

/** Quantas vezes a palavra aparece (desempate entre questões com as mesmas palavras). */
function occurrences(q: BankQuestion, w: string) {
  let n = 0;
  for (const t of searchable(q).split(/[^a-z0-9]+/)) if (t && (w.length < 4 ? stem(t) === w : stem(t).startsWith(w))) n++;
  return n;
}

/** Uma palavra da busca aparece na questão (começo de palavra, sem acento, singular ou plural). */
function hasWord(q: BankQuestion, w: string) {
  const toks = tokens(q);
  return w.length < 4 ? toks.includes(w) : toks.some((t) => t.startsWith(w));
}

/** Busca em linguagem natural: ano (4 dígitos) vira filtro e o resto, palavras-chave. */
export function parseQuery(q: string | null | undefined): { ano: number | null; words: string[] } {
  let ano: number | null = null;
  const words: string[] = [];
  for (const raw of fold(q ?? "").split(/[^a-z0-9]+/)) {
    if (!raw) continue;
    if (/^(19|20)\d\d$/.test(raw) && ano === null) {
      ano = Number(raw);
      continue;
    }
    if (STOP.has(raw) || raw.length < 2) continue;
    words.push(stem(raw));
  }
  return { ano, words: [...new Set(words)] };
}

/**
 * Filtra o banco. Na busca por texto, primeiro valem as questões com todas as palavras;
 * se nenhuma tiver todas, aparecem as que têm mais palavras em comum (as melhores primeiro).
 */
export function filterBank(list: BankQuestion[], f: BankFilter): BankQuestion[] {
  const loc = parseLocator(f.q);
  const nq = loc ? { ano: null, words: [] as string[] } : parseQuery(f.q);
  // "pas 2025 31" / "enem 2025 101": a palavra da prova também vale como filtro
  const qf = fold(f.q ?? "");
  const fonte = f.fonte || (/\bita\b/.test(qf) ? "ita" : /\bime\b/.test(qf) ? "ime" : /\bafa\b/.test(qf) ? "afa" : /\bpas ?3\b/.test(qf) ? "pas3" : /\bpas ?2\b/.test(qf) ? "pas2" : /\bpas ?1\b/.test(qf) ? "pas1" : /\bpas\b/.test(qf) ? "pas" : /\b(unb|vestibular)\b/.test(qf) ? "unb" : /\benem\b/.test(qf) ? "enem" : null);
  const base = list.filter((q) => {
    if (fonte === "pas" ? !q.src?.startsWith("pas") : fonte && (q.src ?? "enem") !== fonte) return false;
    if (f.ano && q.y !== f.ano) return false;
    if (loc?.ano && q.y !== loc.ano) return false;
    if (nq.ano && q.y !== nq.ano) return false;
    if (loc?.num && q.n !== loc.num) return false;
    if (loc?.lang && q.lang !== loc.lang) return false;
    if (f.area && q.area !== f.area) return false;
    if (f.semAnuladas && q.nul) return false;
    if (f.tipo && (!isPas(q) || q.type !== TIPO_TYPE[f.tipo])) return false;
    if (f.d || f.t || f.s) {
      const ok = q.tags.some(([d, t, s]) => (!f.d || d === f.d) && (!f.t || t === f.t) && (!f.s || s === f.s));
      if (!ok) return false;
    }
    return true;
  });
  const words = nq.words;
  if (!words.length) return base;
  const match = base.map((q) => words.map((w) => hasWord(q, w)));
  const all = base.filter((_, i) => match[i].every(Boolean));
  if (all.length || words.length === 1) return all;
  // palavra rara pesa mais ("futebol" vale mais que "time")
  const weight = words.map((_, k) => Math.log((base.length + 1) / (1 + match.filter((m) => m[k]).length)));
  const need = Math.max(1, Math.ceil(words.length / 2));
  return base
    .map((q, i) => ({ q, i, hits: match[i].filter(Boolean).length, score: match[i].reduce((a, m, k) => a + (m ? weight[k] : 0), 0) }))
    .filter((x) => x.hits >= need)
    .map((x) => ({ ...x, occ: words.reduce((a, w, k) => a + (match[x.i][k] ? occurrences(x.q, w) * weight[k] : 0), 0) }))
    .sort((a, b) => b.hits - a.hits || b.score - a.score || b.occ - a.occ)
    .map((x) => x.q);
}

/**
 * Dica quando a busca tem ano e nenhuma questão daquele ano tem todas as palavras,
 * mas há em outro ano (ex.: "times de futebol de 2025" → está na prova de 2026).
 */
export function searchHint(list: BankQuestion[], f: BankFilter): { anos: number[]; total: number } | null {
  if (parseLocator(f.q)) return null;
  const nq = parseQuery(f.q);
  if (!nq.ano || !nq.words.length) return null;
  const inYear = list.filter((q) => q.y === nq.ano && nq.words.every((w) => hasWord(q, w)));
  if (inYear.length) return null;
  const others = list.filter((q) => q.y !== nq.ano && nq.words.every((w) => hasWord(q, w)));
  if (!others.length) return null;
  return { anos: [...new Set(others.map((q) => q.y))].sort((a, b) => b - a), total: others.length };
}

/** Quantas questões há em cada disciplina › tópico › subtópico (para os filtros). */
export function tagCounts(list: BankQuestion[]) {
  const counts = new Map<string, number>();
  for (const q of list) {
    const seen = new Set<string>();
    for (const [d, t, s] of q.tags) {
      for (const k of [d, `${d}|${t}`, `${d}|${t}|${s}`]) {
        if (seen.has(k)) continue;
        seen.add(k);
        counts.set(k, (counts.get(k) ?? 0) + 1);
      }
    }
  }
  return Object.fromEntries(counts);
}

export function sourceLabel(q: BankQuestion) {
  if (q.src === "ita") return `ITA ${q.y}`;
  if (q.src === "ime") return `IME ${q.y}`;
  if (q.src === "afa") return `AFA ${q.y}`;
  if (q.src === "pas3") return `PAS 3 – ${q.y}`;
  if (q.src === "unb") return `Vestibular UnB ${q.y} – Conhecimentos ${q.cad === 3 ? "III" : "II"}`;
  return q.src === "pas2" ? `PAS 2 – ${q.y}` : q.src === "pas1" ? `PAS 1 – ${q.y}` : `ENEM ${q.y}`;
}

/** letra do tipo (Cebraspe) → tipo do item no app */
const TIPO_TYPE: Record<string, string> = { A: "true_false", B: "numeric", C: "multiple_choice", D: "essay" };

const PAS_TYPE: Record<string, string> = { true_false: "tipo A", numeric: "tipo B", multiple_choice: "tipo C", essay: "tipo D" };

/** "Questão 1 (Inglês)", "Questão 46", "Item 31 (tipo A)"… */
export function numberLabel(q: BankQuestion) {
  if (isPas(q)) return `Item ${q.n} (${PAS_TYPE[q.type ?? "multiple_choice"]})`;
  return `Questão ${q.n}${q.lang === "i" ? " (Inglês)" : q.lang === "e" ? " (Espanhol)" : ""}`;
}

/** Gabarito em texto, para a lista do banco. */
export function answerLabel(q: BankQuestion) {
  if (q.nul && q.src === "ita") return "Questão anulada pelo ITA (no app, a questão entra marcada como anulada).";
  if (q.nul && q.src === "ime") return "Questão anulada pelo IME (no app, a questão entra marcada como anulada).";
  if (q.nul && q.src === "afa") return "Questão anulada pela AFA (no app, a questão entra marcada como anulada).";
  if (q.nul) return isPas(q) ? "Item anulado pelo Cebraspe (no app, entra marcado como anulado)." : "Questão anulada pelo INEP (no app, a questão entra marcada como anulada).";
  if (q.type === "essay") return "Item discursivo (tipo D): sem gabarito objetivo.";
  if (!q.ans) return "Gabarito oficial não disponível para esta prova.";
  if (q.type === "true_false") return `Resposta: ${q.ans === "C" ? "C (certo)" : "E (errado)"}`;
  return `Resposta: ${q.ans}`;
}

/** Total de questões por dia de prova (para os chips da página). */
export const ENEM_DAY_COUNTS = {
  d1: ENEM_QUESTIONS.filter((q) => q.n <= 90).length,
  d2: ENEM_QUESTIONS.filter((q) => q.n > 90).length,
};

/**
 * Linha de assessment_questions: o enunciado começa com a origem e o ano, ex.: (ENEM 2025).
 * No PAS, o texto-base vai junto do item, a não ser que ele já esteja em outra questão da prova:
 *  - ctxHeader: o texto vai inteiro, com o título "Texto para as questões 3 a 5";
 *  - ctxRef: o texto já está na questão indicada e não se repete ("use o texto da questão 3").
 */
export function bankQuestionRow(q: BankQuestion, opt: { ctxHeader?: string; ctxRef?: number } = {}) {
  const ctx = contextText(q);
  let tag = `(${sourceLabel(q)})`;
  let body = q.st;
  if (ctx && opt.ctxRef) {
    tag = `(${sourceLabel(q)} · use o texto da questão ${opt.ctxRef})`;
  } else if (ctx) {
    body = `${opt.ctxHeader ? `${opt.ctxHeader}\n` : ""}${ctx}\n${q.st}`;
  }
  const statement = body.startsWith("[[img:") || (ctx && !opt.ctxRef) ? `${tag}\n${body}` : `${tag} ${body}`;
  const type = q.type ?? "multiple_choice";
  const options = type === "multiple_choice" ? OPTION_LABELS.map((label, i) => ({ label, text: q.op[i] ?? "" })).filter((o) => o.text.trim()) : [];
  return {
    type,
    statement,
    options,
    correct_answers: q.ans && type !== "essay" ? [q.ans] : [],
    weight: 1,
    annulled: q.nul,
  };
}

/** Início do texto-base usado para reconhecer, numa prova, a questão que já o traz. */
function ctxFingerprint(ctx: string) {
  return ctx.replace(/\s+/g, " ").trim().slice(0, 120);
}

/**
 * Monta as linhas das questões escolhidas no banco, a partir da posição `start` da prova.
 * Itens do mesmo texto-base ficam juntos e o texto aparece uma vez só: na primeira questão
 * do grupo ("Texto para as questões 3 a 5"); as outras apontam para ela. Se a prova já tem
 * uma questão com esse texto (de um envio anterior), os itens novos apontam para ela.
 */
export function planBankRows(picked: BankQuestion[], start: number, existing: { position: number; statement: string }[] = []) {
  // agrupa mantendo a ordem: o grupo entra onde aparece o primeiro item dele
  const groups: BankQuestion[][] = [];
  const byCtx = new Map<string, BankQuestion[]>();
  for (const q of picked) {
    if (q.ctx && contextText(q)) {
      const g = byCtx.get(q.ctx);
      if (g) {
        g.push(q);
        continue;
      }
      const ng = [q];
      byCtx.set(q.ctx, ng);
      groups.push(ng);
    } else groups.push([q]);
  }
  for (const g of groups) g.sort((a, b) => a.n - b.n);
  const rows: ReturnType<typeof bankQuestionRow>[] = [];
  let pos = start;
  for (const g of groups) {
    const ctx = contextText(g[0]);
    if (!ctx) {
      rows.push(bankQuestionRow(g[0]));
      pos++;
      continue;
    }
    const fp = ctxFingerprint(ctx);
    const prev = existing.find((e) => e.statement.replace(/\s+/g, " ").includes(fp));
    if (prev) {
      for (const q of g) rows.push(bankQuestionRow(q, { ctxRef: prev.position }));
      pos += g.length;
      continue;
    }
    const first = pos;
    const last = pos + g.length - 1;
    const header = g.length > 1 ? `Texto para as questões ${first} a ${last}` : "";
    g.forEach((q, i) => rows.push(i === 0 ? bankQuestionRow(q, { ctxHeader: header }) : bankQuestionRow(q, { ctxRef: first })));
    pos += g.length;
  }
  return rows;
}

const squash = (s: string) => s.normalize("NFC").replace(/\[\[img:[^\]]*\]\]/g, "").replace(/[\s\-‐-―]/g, "");

/**
 * Enunciado completo para o modo game: cada questão aparece sozinha no telão e no celular,
 * então a que só aponta para o texto de outra ("use o texto da questão 3") volta a trazer
 * o texto-base inteiro, com as figuras.
 * `others` = enunciados da prova por posição (alternativa quando a questão não é achada no banco).
 */
export function standaloneStatement(statement: string, others: Map<number, string> = new Map()): string {
  const s = statement.replace(/^Texto para as questões? [\d ,ae]+$/m, "Texto-base");
  const m = s.match(/^\(([^()]*?) · use o texto da questão (\d+)\)\s*/);
  if (!m) return s;
  const [, label, ref] = m;
  const rest = s.slice(m[0].length);
  const key = squash(rest).slice(0, 160);
  const hit = key
    ? BANK_QUESTIONS.find((q) => q.ctx && sourceLabel(q) === label && squash(q.st).slice(0, 160) === key)
    : undefined;
  let ctx = hit ? contextText(hit) : "";
  if (!ctx) {
    // a questão de referência traz "(fonte)\nTexto para…\ntexto-base\nenunciado dela": usa o texto todo dela
    const refSt = others.get(Number(ref));
    if (refSt) ctx = refSt.replace(/^\([^()\n]*\)\s*\n?/, "").replace(/^Texto para as questões? [\d ,ae]+\n/m, "");
  }
  return ctx ? `(${label})\nTexto-base\n${ctx}\n${rest}` : `(${label}) ${rest}`;
}
