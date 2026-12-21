/**
 * Lê o PLANEJAMENTO ANUAL (PDF em tabela: data/dia – tipo, "Aula 1: título. descrição",
 * habilidades da BNCC e páginas) e devolve as aulas, dia a dia.
 * Formatos muito diferentes caem na leitura por IA (ver ai.ts).
 */
import type { AnnualLesson, AnnualPlan } from "./types";
import type { PdfItem } from "./pdf-items";
import { cleanText, hasBrokenLigatures } from "./fix-text";

const DAY = /^(?:•\s*)?(\d{2})\/(\d{2})(?:\/(\d{2,4}))?\s*\(([^)]+)\)\s*[–-]\s*(.+)$/;
const AULA = /^Aula\s*(\d+)\s*:\s*/i;
// Fundamental (EF09MA01) e Ensino Médio (EM13MAT302, EM13LGG101…)
export const BNCC = /\b(?:E[FI]\d{2}[A-Z]{2}\d{2}[A-Z]?|EM\d{2}[A-Z]{3}\d{3})\b/g;
const SKIP_KIND = /feriado|recesso|f[ée]rias|antecipa|conselho|entrega de resultados|semana de avalia|prova final/i;

interface Line {
  page: number;
  y: number;
  x: number;
  items: PdfItem[];
  text: string;
}

function linesOf(items: PdfItem[]): Line[] {
  const sorted = [...items].sort((a, b) => a.page - b.page || b.y - a.y || a.x - b.x);
  const lines: Line[] = [];
  for (const it of sorted) {
    const last = lines[lines.length - 1];
    if (last && last.page === it.page && Math.abs(last.y - it.y) < Math.max(2, it.h * 0.35)) last.items.push(it);
    else lines.push({ page: it.page, y: it.y, x: it.x, items: [it], text: "" });
  }
  for (const l of lines) {
    l.items.sort((a, b) => a.x - b.x);
    l.x = l.items[0].x;
    let text = "";
    let end = -1;
    for (const it of l.items) {
      if (text && it.x - end > 1.2) text += " ";
      text += it.str;
      end = it.x + it.w;
    }
    l.text = text.replace(/\s+/g, " ").trim();
  }
  return lines;
}

const after = (items: PdfItem[], re: RegExp): string => {
  const i = items.findIndex((it) => re.test(it.str));
  if (i < 0) return "";
  const own = items[i].str.replace(re, "").trim();
  if (own) return own;
  const same = items
    .filter((it) => it.page === items[i].page && Math.abs(it.y - items[i].y) < 2 && it.x > items[i].x)
    .sort((a, b) => a.x - b.x)[0];
  return same && !/:$/.test(same.str.trim()) && !/^_+$/.test(same.str.trim()) ? same.str.trim() : "";
};

export function parseAnnualItems(raw: PdfItem[]): AnnualPlan {
  const broken = hasBrokenLigatures(raw.map((i) => i.str).join(" "));
  const items = raw.map((i) => ({ ...i, str: cleanText(i.str, broken) }));

  const allText = items.map((i) => i.str).join(" ");
  const yearMatch = allText.match(/IN[ÍI]CIO:\s*\d{2}\/\d{2}\/(\d{4})/i) ?? allText.match(/\b(20\d{2})\b/);
  const year = yearMatch ? Number(yearMatch[1]) : null;

  const plan: AnnualPlan = {
    year,
    serie: after(items, /^S[ÉE]RIE\s*\/\s*ANO:?/i),
    professor: after(items, /^PROFESSOR\(A\):?/i),
    disciplina: after(items, /^DISCIPLINA:?/i),
    turma: after(items, /^TURMA\(S\)?:?/i),
    lessons: [],
  };

  // bimestre de cada página (e de cada trecho, se mudar no meio da página)
  const bimMarks = items
    .filter((it) => /^\s*(\d)\s*º\s*BIMESTRE/i.test(it.str))
    .map((it) => ({ page: it.page, y: it.y, n: Number(it.str.match(/(\d)/)![1]) }));
  const bimAt = (page: number, y: number): number | null => {
    let best: number | null = null;
    for (const m of bimMarks) if (m.page < page || (m.page === page && m.y >= y)) best = m.n;
    return best;
  };

  const lines = linesOf(items);
  const dayLines = lines.filter((l) => DAY.test(l.text));
  if (!dayLines.length) return plan;
  const colX = Math.min(...dayLines.map((l) => l.x)) - 4;
  const sideHead = items.find((it) => /^Comp\.?\s*\/|Habilidades|BNCC\)?$/i.test(it.str.trim()) && it.x > colX + 60);
  const colEnd = sideHead ? sideHead.x - 4 : colX + 245;
  const isSide = (it: PdfItem) => it.x >= colEnd || /^Curr[íi]culo\b.*\(.*\)$/i.test(it.str.trim());

  // linhas da coluna de conteúdo (só os pedaços dentro da coluna)
  const contentLines = linesOf(items.filter((it) => it.x >= colX && !isSide(it)));
  const sideItems = items.filter((it) => it.x >= colX && isSide(it));

  type Draft = AnnualLesson & { page: number; y: number; skip: boolean; titleFont: string | null };
  const drafts: Draft[] = [];
  let cur: Draft | null = null;
  let aula: { titulo: string; descricao: string; inTitle: boolean } | null = null;
  let prev: Line | null = null;

  for (const l of contentLines) {
    const m = l.text.match(DAY);
    if (m) {
      const [, dd, mm, yy, , kindRaw] = m;
      const y4 = yy ? (yy.length === 2 ? 2000 + Number(yy) : Number(yy)) : (year ?? new Date().getFullYear());
      const kind = kindRaw.trim();
      cur = {
        date: `${y4}-${mm}-${dd}`,
        bimestre: bimAt(l.page, l.y),
        kind,
        aulas: [],
        bncc: [],
        ref: "",
        page: l.page,
        y: l.y,
        skip: SKIP_KIND.test(kind) && !/conte[úu]do|exerc[íi]cio|revis/i.test(kind),
        titleFont: null,
      };
      drafts.push(cur);
      aula = null;
      prev = l;
      continue;
    }
    if (!cur) continue;
    // mudou de página ou pulou muito espaço: acabou o texto do dia
    const far = !prev || prev.page !== l.page || prev.y - l.y > Math.max(l.items[0].h, 8) * 2.4;
    if (/^•/.test(l.text) || /^\(\d{2}\/\d{2}\)/.test(l.text)) continue; // eventos do calendário
    const am = l.text.match(AULA);
    if (am) {
      const head = l.items[0];
      cur.titleFont = head.font;
      aula = { titulo: "", descricao: "", inTitle: true };
      cur.aulas.push({ titulo: "", descricao: "" });
      // pedaços em negrito (mesma fonte do "Aula") = título; o resto = descrição
      for (const it of l.items) {
        const s = it.str;
        if (aula.inTitle && it.font === cur.titleFont) aula.titulo += (aula.titulo ? " " : "") + s;
        else {
          aula.inTitle = false;
          aula.descricao += (aula.descricao ? " " : "") + s;
        }
      }
    } else if (aula && !far) {
      for (const it of l.items) {
        if (aula.inTitle && it.font === cur.titleFont) aula.titulo += " " + it.str;
        else {
          aula.inTitle = false;
          aula.descricao += (aula.descricao ? " " : "") + it.str;
        }
      }
    } else continue;
    prev = l;
    const last = cur.aulas[cur.aulas.length - 1];
    last.titulo = aula.titulo.replace(AULA, "").replace(/\s+/g, " ").replace(/\s+([.,;:])/g, "$1").trim().replace(/\.$/, "");
    last.descricao = aula.descricao.replace(/\s+/g, " ").replace(/([a-zà-ÿ])- (?=[a-zà-ÿ])/g, "$1-").replace(/\s+([.,;:])/g, "$1").trim();
  }

  // BNCC e páginas (colunas da direita): vão para o dia cujo trecho contém a linha
  for (const it of sideItems) {
    const owners = drafts.filter((d) => d.page === it.page && d.y >= it.y - 1);
    const owner = owners[owners.length - 1];
    if (!owner) continue;
    const codes = it.str.match(BNCC);
    if (codes) for (const c of codes) if (!owner.bncc.includes(c)) owner.bncc.push(c);
    if (/^Curr[íi]culo/i.test(it.str.trim()) && !owner.bncc.includes(it.str.trim())) owner.bncc.push(it.str.trim());
    const ref = it.str.match(/(Cap\.?|Cap[íi]tulo|p[áa]g(?:inas?)?\.?|p\.)\s*[\d–\-, ]+/i);
    if (ref && !owner.ref.includes(ref[0].trim())) owner.ref = [owner.ref, ref[0].trim()].filter(Boolean).join("; ");
  }

  plan.lessons = drafts
    .filter((d) => !d.skip && d.aulas.length > 0)
    .map(({ date, bimestre, kind, aulas, bncc, ref }) => ({ date, bimestre, kind, aulas, bncc, ref }));
  return plan;
}
