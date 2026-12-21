/**
 * BNCC completa (todas as disciplinas, Fundamental e Médio) e a ligação
 * conteúdo → habilidades, sem IA: compara as palavras do tema/conteúdos com o texto
 * oficial das habilidades e dos objetos de conhecimento da disciplina e do ano da turma.
 * Só no servidor (o arquivo tem ~480 KB).
 */
import data from "@/data/bncc/bncc.json";

type Row = [code: string, text: string, comp: string, anos: string, ocs: string];
const H = (data as unknown as { h: Row[] }).h;
const CE = (data as unknown as { ce: Record<string, string[]> }).ce;
const COMP_AREA = (data as unknown as { compArea: Record<string, string> }).compArea;
const BY_CODE = new Map(H.map((r) => [r[0], r]));

const STOP = new Set(
  "para pelo pela pelos pelas como sobre entre ainda mesmo cada outro outra outros outras dessa desse deste desta isso esta este essas esses estas estes suas seus sua seu nossa nosso quando onde qual quais seja sejam pode podem entre apos antes durante tambem muito muitas muitos mais menos aula aulas exercicio exercicios lista listas correcao comentada plantao duvidas revisao avaliacao bimestral parte resolucao resolver problemas problema situacoes situacao contexto contextos diversos diferentes envolvendo envolvam utilizando utilizar incluindo inclusive analise analisar identificar reconhecer compreender apresentacao apresentados apresentadas apresentar diagnostico diagnostica introducao conteudo conteudos estudo nocoes nocao basico basica geral gerais retomada atividade atividades".split(
    " ",
  ),
);

// palavras com sentidos diferentes entre disciplinas/assuntos: não bastam sozinhas para ligar uma habilidade
const WEAK = new Set(["lingua", "dado", "lei", "leis", "modelo", "proces", "forma", "estrut", "elemen", "conjun", "relaca", "sistem", "regist", "texto", "tecnol", "concei"]);

const norm = (s: string) =>
  s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
const stems = (s: string): string[] =>
  norm(s)
    .split(/[^a-z0-9]+/)
    .filter((w) => w.length >= 4 && !STOP.has(w))
    // singular/plural e variações: "funções" = "função", "conjuntos" = "conjunto"
    .map((w) => (w === "leis" ? "lei" : w))
    .map((w) => w.replace(/(oes|aes)$/, "ao").replace(/ais$/, "al").replace(/eis$/, "el").replace(/is$/, "il").replace(/s$/, ""))
    .map((w) => w.slice(0, 6));

// disciplina (como o professor escreve) → componentes do Fundamental e área do Médio
const SUBJECTS: [RegExp, string[], string][] = [
  [/matem/, ["ef-comp-ma"], "em-area-mat"],
  [/portugu|l[ií]ngua materna|reda[cç]|literatura|gram[aá]tica/, ["ef-comp-lp"], "em-comp-lp"],
  [/ingl|espanh|l[ií]ngua estrangeira/, ["ef-comp-li"], "em-area-lgg"],
  [/arte|m[uú]sica|teatro|dan[cç]a/, ["ef-comp-ar"], "em-area-lgg"],
  [/educa[cç][aã]o f[ií]sica/, ["ef-comp-ef"], "em-area-lgg"],
  [/ci[eê]ncias|biolog|f[ií]sica|qu[ií]mica/, ["ef-comp-ci"], "em-area-cnt"],
  [/hist[oó]ria/, ["ef-comp-hi"], "em-area-chs"],
  [/geograf/, ["ef-comp-ge"], "em-area-chs"],
  [/filosof|sociolog/, ["ef-comp-hi", "ef-comp-ge"], "em-area-chs"],
  [/religi/, ["ef-comp-er"], "em-area-chs"],
];

function subjectOf(disciplina: string): { ef: string[]; em: string } | null {
  const n = norm(disciplina);
  for (const [re, ef, em] of SUBJECTS) if (re.test(n)) return { ef, em };
  return null;
}

/** Ano da turma: { ano: 1..9 } ou "EM"; null = não deu para saber. */
function stageOf(serie: string): { ef?: number; em?: boolean } {
  const n = norm(serie);
  const num = Number(n.match(/(\d)\s*[ºo°a]?/)?.[1] ?? NaN);
  if (/medio|\bem\b|serie/.test(n)) return { em: true };
  if (num >= 4 && num <= 9) return { ef: num };
  if (num >= 1 && num <= 3) return { ef: num, em: true }; // 1º ano: Fundamental ou Médio (decide pelo conteúdo)
  return {};
}

interface Cand {
  row: Row;
  stems: Set<string>;
  oc: Set<string>;
}
const cache = new Map<string, Cand[]>();
function candidates(key: string, filter: (r: Row) => boolean): Cand[] {
  let c = cache.get(key);
  if (!c) {
    c = H.filter(filter).map((row) => ({ row, stems: new Set(stems(row[1])), oc: new Set(stems(row[4])) }));
    cache.set(key, c);
  }
  return c;
}

function rank(cands: Cand[], text: string, tema = "") {
  const q = [...new Set(stems(text))];
  // cada assunto do tema ("A; B; C"): a habilidade precisa ter as palavras principais de pelo menos um
  const segs = tema
    .split(/\s*(?:;|\s\/\s|\be outros\b)\s*/)
    .map((t) => [...new Set(stems(t))])
    .filter((x) => x.length);
  const core = new Set(segs.flat());
  if (!q.length || !cands.length) return [];
  const df = new Map<string, number>();
  for (const c of cands) for (const s of new Set([...c.stems, ...c.oc])) df.set(s, (df.get(s) ?? 0) + 1);
  const idf = (s: string) => Math.log(1 + cands.length / (df.get(s) ?? cands.length));
  return cands
    .map((c) => {
      // o texto da habilidade precisa ter as palavras; o objeto de conhecimento só reforça
      let inText = 0;
      let inOc = 0;
      for (const s of q) {
        const w = core.has(s) ? 1.5 : 1;
        if (c.stems.has(s)) inText += idf(s) * w;
        else if (c.oc.has(s)) inOc += idf(s) * w;
      }
      const anchored =
        segs.length === 0 ||
        segs.some((seg) => {
          const hits = seg.filter((x) => c.stems.has(x));
          // duas palavras do assunto, ou uma palavra rara (que quase só essa habilidade tem)
          return hits.length >= Math.min(2, seg.length) || hits.some((x) => idf(x) >= 2.5 && !WEAK.has(x));
        });
      const score = inText > 0 && anchored ? inText + inOc * 0.5 : 0;
      return { code: c.row[0], text: c.row[1], score };
    })
    .filter((x) => x.score > 0)
    .sort((a, b) => b.score - a.score);
}

/** Texto oficial de um código (ex.: EM13MAT302), ou null. */
export function bnccText(code: string): string | null {
  return BY_CODE.get(code)?.[1] ?? null;
}

/**
 * Habilidades mais próximas do conteúdo, para a disciplina e o ano da turma.
 * Devolve no formato "(CÓDIGO) texto oficial".
 */
export function suggestHabilidades(opts: { text: string; tema?: string; disciplina: string; serie: string; max?: number }): string[] {
  const subj = subjectOf(opts.disciplina);
  if (!subj) return [];
  const st = stageOf(opts.serie);
  const pools: Cand[][] = [];
  if (st.ef) {
    const near = (r: Row) => subj.ef.includes(r[2]) && r[3] !== "EM" && r[3].split(",").some((a) => Math.abs(Number(a) - st.ef!) <= 0);
    pools.push(candidates(`ef:${subj.ef.join()}:${st.ef}`, near));
  }
  if (st.em) pools.push(candidates(`em:${subj.em}`, (r) => r[3] === "EM" && (r[2] === subj.em || COMP_AREA[r[2]] === subj.em)));
  // 1º a 3º ano ambíguo e conteúdo de revisão (conjuntos, números…): os anos finais do Fundamental também servem
  const finals = st.ef && st.ef <= 3 && st.em ? candidates(`ef69:${subj.ef.join()}`, (r) => subj.ef.includes(r[2]) && r[3] !== "EM" && r[3].split(",").some((a) => Number(a) >= 6)) : null;
  if (!st.ef && !st.em) pools.push(candidates(`any:${subj.ef.join()}:${subj.em}`, (r) => subj.ef.includes(r[2]) || r[2] === subj.em));

  // escolhe o grupo (Fundamental x Médio) em que o conteúdo combina melhor
  let best: ReturnType<typeof rank> = [];
  for (const [i, p] of pools.entries()) {
    const r = rank(p, opts.text, opts.tema);
    // 1º a 3º ano sem indicação: o Médio leva vantagem (quem usa ficha quinzenal costuma ser dos anos finais/Médio)
    const bonus = st.ef && st.ef <= 3 && st.em && i === pools.length - 1 ? 1.5 : 1;
    if ((r[0]?.score ?? 0) * bonus > (best[0]?.score ?? 0)) best = r;
  }
  if (finals && (best[0]?.score ?? 0) < 5) {
    const r = rank(finals, opts.text, opts.tema);
    if ((r[0]?.score ?? 0) >= 6 && (r[0]?.score ?? 0) > (best[0]?.score ?? 0)) best = r;
  }
  if (process.env.BNCC_DEBUG) console.log(best.slice(0, 4).map((x) => x.code + ":" + x.score.toFixed(1)).join(" "));
  // só sugere quando a ligação é clara (melhor deixar em branco do que errar)
  const thr = st.ef && st.ef <= 3 && st.em ? 4 : 3.2;
  if (!best.length || best[0].score < thr) return [];
  const top = best[0].score;
  return best
    .filter((x) => x.score >= top * 0.7)
    .slice(0, opts.max ?? 3)
    .map((x) => `(${x.code}) ${x.text}`);
}

/** Competências específicas oficiais da disciplina (curtas), mais ligadas ao conteúdo. */
export function suggestCompetencias(opts: { text: string; disciplina: string; serie: string; em: boolean; max?: number }): string[] {
  const subj = subjectOf(opts.disciplina);
  if (!subj) return [];
  const keys = opts.em ? [subj.em, COMP_AREA[subj.em]].filter(Boolean) : [...subj.ef, ...subj.ef.map((c) => COMP_AREA[c])];
  const list = keys.map((k) => ({ k, items: CE[k] })).find((x) => x.items?.length);
  if (!list) return [];
  const q = new Set(stems(opts.text));
  const scored = list.items.map((t, i) => ({ i, t, s: stems(t).filter((x) => q.has(x)).length }));
  scored.sort((a, b) => b.s - a.s || a.i - b.i);
  const short = (t: string) => {
    const first = t.split(/[;:.]/)[0].trim();
    const clause = t.split(/[,;:.]/)[0].trim();
    const base = clause.length >= 40 ? clause : first;
    return base.length > 72 ? base.slice(0, base.lastIndexOf(" ", 70)).replace(/[,\s]+$/, "") + "…" : base + ".";
  };
  return scored
    .slice(0, opts.max ?? 3)
    .sort((a, b) => a.i - b.i)
    .map((x) => `CE${x.i + 1} – ${short(x.t)}`);
}
