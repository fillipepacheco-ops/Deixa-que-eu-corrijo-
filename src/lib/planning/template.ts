/**
 * Lê o MODELO de planejamento da escola (PDF) e encontra onde escrever cada
 * informação: "Professor(a): ____", linhas "______" debaixo de um título,
 * caixinhas "[ ] Livro didático", "[ ] ______" (objetivos)...
 * Nada é desenhado aqui: só as posições. O preenchimento fica em fill.ts.
 */
import type { PdfItem, PdfPageSize } from "./pdf-items";
import type { PlanKey, TemplateField, TemplateInfo } from "./types";
import { cleanText, hasBrokenLigatures } from "./fix-text";

export const norm = (s: string) =>
  s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/\s+/g, " ")
    .trim();

type Key = PlanKey | "ignore";

/** Rótulo/título → informação do planejamento. A ordem importa. */
const RULES: [RegExp, Key][] = [
  [/coordena|parecer|reflex|registro fotograf|^foto\b|deu certo|ajustad|observacoes importantes|assinatura|^visto\b|itens avaliados/, "ignore"],
  [/professor/, "professor"],
  [/ano\s*\/\s*serie|^serie|^ano( escolar)?$|^ano\/turma/, "serie"],
  [/^turma/, "turma"],
  [/disciplina|componente curricular/, "disciplina"],
  [/bimestre|trimestre|etapa letiva/, "bimestre"],
  [/^escola$|^unidade escolar/, "escola"],
  [/^data\b|^dia\b|^periodo\b/, "data"],
  [/tempo previsto|duracao|carga horaria|n.? de aulas/, "tempo"],
  [/livro|material didatico/, "livro"],
  [/pagina/, "paginas"],
  [/^tema|titulo da aula|^assunto/, "tema"],
  [/fixacao|consolidacao/, "fixacao"],
  [/objeto|conteudo/, "objeto"],
  [/competencia/, "competencias"],
  [/habilidade/, "habilidades"],
  [/objetivo/, "objetivos"],
  [/recurso/, "recursos"],
  [/criterio/, "criterios"],
  [/avaliacao|instrumento/, "avaliacao"],
  [/tarefa|para casa|dever de casa/, "tarefa"],
  [/mensagem|classapp|recado|comunicado/, "mensagem"],
];

export function keyOf(label: string): Key | null {
  const n = norm(label).replace(/^\d+(\.\d+)*\.?\s*/, "").replace(/[:?]$/, "");
  for (const [re, k] of RULES) if (re.test(n)) return k;
  return null;
}

/** Largura aproximada de um texto (proporção entre partes do mesmo pedaço). */
function approxWidth(s: string): number {
  let w = 0;
  for (const c of s) {
    if (/[ilj.,:;'|!]/.test(c)) w += 0.25;
    else if (/[ftr()\[\] ]/.test(c)) w += 0.33;
    else if (/[mwMW]/.test(c)) w += 0.85;
    else if (/[A-ZÀ-Ý]/.test(c)) w += 0.68;
    else if (c === "_") w += 0.556;
    else w += 0.52;
  }
  return w;
}
const prefixWidth = (it: PdfItem, prefix: string) => (it.w * approxWidth(prefix)) / Math.max(0.01, approxWidth(it.str));

const ONLY_LINE = /^[_\s.]{4,}$/;
const HEADING = /^\d{1,2}(\.\d)*\.?\s+[A-ZÀ-Ý][A-ZÀ-Ý0-9 ()\/\-–,.]{3,}$/;

interface Ctx {
  key: Key;
  page: number;
  x: number;
  y: number;
  checkbox?: boolean;
}

export function detectTemplate(raw: PdfItem[], pages: PdfPageSize[]): TemplateInfo {
  const broken = hasBrokenLigatures(raw.map((i) => i.str).join(" "));
  const items = raw
    .map((i) => ({ ...i, str: cleanText(i.str, broken) }))
    .sort((a, b) => a.page - b.page || b.y - a.y || a.x - b.x);

  const fields: TemplateField[] = [];
  const ignored = new Set<string>();
  const ctxs: Ctx[] = [];
  const used = new Set<PdfItem>();
  const lineHits: { key: PlanKey; page: number; x: number; y: number; w: number; size: number; bullet: boolean; bx?: number }[] = [];

  const sameLine = (a: PdfItem, b: PdfItem) => a.page === b.page && Math.abs(a.y - b.y) < Math.max(2, a.h * 0.4);
  const ctxFor = (it: PdfItem): Ctx | null => {
    let best: Ctx | null = null;
    for (const c of ctxs) {
      if (c.page !== it.page || c.y < it.y - 1 || Math.abs(c.x - it.x) > 45) continue;
      if (c.y - it.y > 160) continue;
      if (!best || c.y < best.y) best = c;
    }
    // título no fim da página anterior ("12 MENSAGEM...") vale para o topo da seguinte
    if (!best) {
      const prevPage = ctxs.filter((c) => c.page === it.page - 1 && Math.abs(c.x - it.x) <= 45);
      const last = prevPage.sort((a, b) => a.y - b.y)[0];
      if (last && last.y < 140 && it.y > (pages[it.page - 1]?.height ?? 800) - 140) best = last;
    }
    return best;
  };

  const boxCtx = (it: PdfItem): Ctx | null => {
    let best: Ctx | null = null;
    for (const c of ctxs) {
      if (c.page !== it.page || c.y < it.y - 1 || c.y - it.y > 220 || c.checkbox) continue;
      if (!best || c.y < best.y) best = c;
    }
    return best;
  };
  const ignoredLines: PdfItem[] = [];

  for (const it of items) {
    if (used.has(it)) continue;
    const s = it.str.trim();
    // mesmo tamanho dos rótulos do modelo
    const size = Math.min(11.5, Math.max(8, it.h * 1.1)); // Calibri parece menor que Arial no mesmo tamanho

    // títulos de seção
    if (HEADING.test(s) && !s.includes("_")) {
      const k = keyOf(s);
      ctxs.push({ key: k ?? "ignore", page: it.page, x: it.x, y: it.y });
      if (!k) ignored.add(s);
      continue;
    }

    // linha em branco solta
    if (ONLY_LINE.test(s)) {
      const c = ctxFor(it);
      if (c && c.key !== "ignore") {
        const key = c.key === "recursos" && c.checkbox ? "recursosOutros" : (c.key as PlanKey);
        lineHits.push({ key, page: it.page, x: it.x, y: it.y, w: it.w, size, bullet: false });
      }
      continue;
    }

    // caixinha "[ ]"
    const box = s.match(/^\[\s*\]\s*(.*)$/);
    if (box) {
      const rest = box[1].trim();
      const c = boxCtx(it);
      if (!rest) continue; // tabela da coordenação etc.
      if (ONLY_LINE.test(rest)) {
        if (c && c.key !== "ignore") {
          const dx = prefixWidth(it, s.slice(0, s.indexOf(rest)));
          lineHits.push({ key: c.key as PlanKey, page: it.page, x: it.x + dx, y: it.y, w: it.w - dx, size, bullet: true, bx: it.x });
        }
        continue;
      }
      if (c && (c.key === "recursos" || c.key === "avaliacao")) {
        // rótulo pode continuar na linha de baixo ("Notebook /" + "Computador")
        let label = rest;
        const below = items.find((o) => o.page === it.page && !used.has(o) && Math.abs(o.x - (it.x + prefixWidth(it, "[ ] "))) < 16 && it.y - o.y > 4 && it.y - o.y < it.h * 1.6 && !/^\[/.test(o.str.trim()));
        if (below && /[\/,]$/.test(rest)) {
          label = `${rest} ${below.str.trim()}`;
          used.add(below);
        }
        fields.push({ type: "check", key: c.key, page: it.page, x: it.x, y: it.y, size, label: label.replace(/:$/, "") });
        if (/^outros?/i.test(rest)) ctxs.push({ key: c.key, page: it.page, x: it.x, y: it.y, checkbox: true });
      }
      continue;
    }

    // "Rótulo: valor" / "Rótulo: ____" / "Rótulo:" (+ valor ao lado, ou linhas abaixo)
    const m = s.match(/^([^:_\[\]]{2,45}?):\s*(.*)$/);
    if (m) {
      const label = m[1].trim();
      const rest = m[2];
      const k = keyOf(label);
      if (!k) {
        ignored.add(label);
        continue;
      }
      if (k === "ignore") {
        ctxs.push({ key: "ignore", page: it.page, x: it.x, y: it.y });
        ignoredLines.push(it);
        continue;
      }
      // na mesma linha de um campo da coordenação ("Coordenador(a): ___ Data: ___")
      if (ignoredLines.some((o) => sameLine(o, it) && o.x < it.x)) continue;
      const labelW = prefixWidth(it, s.slice(0, s.length - rest.length));
      if (rest.trim()) {
        const blank = /^[_\s\/.]+$/.test(rest);
        fields.push({
          type: "text",
          key: k,
          page: it.page,
          x: it.x + labelW + 2,
          y: it.y,
          w: Math.max(30, it.w - labelW - 2),
          size,
          cover: blank ? undefined : { x: it.x + labelW, w: it.w - labelW + 1 },
          date: blank && rest.includes("/"),
        });
        continue;
      }
      // valor em outro pedaço, na mesma linha
      const right = items
        .filter((o) => o !== it && !used.has(o) && sameLine(o, it) && o.x > it.x + it.w - 1)
        .sort((a, b) => a.x - b.x);
      const val = right[0];
      if (val && val.x - (it.x + it.w) < 40 && !/:/.test(val.str) && !/^\[/.test(val.str.trim())) {
        used.add(val);
        const nextStart = right[1]?.x ?? (pages[it.page - 1]?.width ?? 600) - 40;
        const blank = ONLY_LINE.test(val.str.trim());
        fields.push({
          type: "text",
          key: k,
          page: it.page,
          x: val.x + (blank ? 2 : 0),
          y: it.y,
          w: Math.max(val.w, Math.min(nextStart - val.x - 8, 260)),
          size,
          cover: blank ? undefined : { x: val.x, w: val.w + 1 },
        });
        continue;
      }
      // sem valor ao lado: as linhas de baixo são deste rótulo…
      const linesBelow = items.some((o) => o.page === it.page && o.y < it.y && it.y - o.y < 45 && Math.abs(o.x - it.x) < 45 && (ONLY_LINE.test(o.str.trim()) || /^\[\s*\]/.test(o.str.trim())));
      if (linesBelow) {
        ctxs.push({ key: k, page: it.page, x: it.x, y: it.y });
        continue;
      }
      // …ou, sem linhas, escreve logo depois do rótulo
      const nextX = right[0]?.x ?? (pages[it.page - 1]?.width ?? 600) - 40;
      fields.push({ type: "text", key: k, page: it.page, x: it.x + it.w + 3, y: it.y, w: Math.max(40, Math.min(nextX - it.x - it.w - 10, 300)), size });
      continue;
    }

    // rótulo sem ":" seguido de linha ("Critérios observados" já tem ":"), títulos em caixa alta sem número
    const k = keyOf(s);
    if (k && s.length < 60 && /^[A-ZÀ-Ý0-9 ().\/\-–]+$/.test(s)) ctxs.push({ key: k, page: it.page, x: it.x, y: it.y });
  }

  // linhas seguidas do mesmo assunto = um campo de várias linhas
  for (const h of lineHits) {
    const group = fields.find(
      (f) =>
        f.type === "lines" &&
        f.key === h.key &&
        f.page === h.page &&
        Boolean(f.bullets) === h.bullet &&
        Math.abs(f.lines[f.lines.length - 1].x - h.x) < 45 &&
        f.lines[f.lines.length - 1].y > h.y &&
        f.lines[f.lines.length - 1].y - h.y < 40,
    ) as Extract<TemplateField, { type: "lines" }> | undefined;
    if (group) group.lines.push({ x: h.x, y: h.y, w: h.w, bx: h.bx });
    else fields.push({ type: "lines", key: h.key, page: h.page, lines: [{ x: h.x, y: h.y, w: h.w, bx: h.bx }], size: h.size, bullets: h.bullet || undefined });
  }

  // campos de uma linha podem usar o espaço livre à direita (ex.: "Data: __/__/__" com o período)
  for (const f of fields) {
    if (f.type !== "text" || (!f.cover && !f.date)) continue; // linha em branco: fica na linha
    const start = f.cover?.x ?? f.x;
    const next = items
      .filter((o) => o.page === f.page && Math.abs(o.y - f.y) < Math.max(2, o.h * 0.4) && o.x > start + 4)
      .filter((o) => !(o.x <= f.x + f.w - 1 && /^[_\s\/.]+$/.test(o.str.trim())))
      .sort((a, b) => a.x - b.x)[0];
    const limit = (next ? next.x : (pages[f.page - 1]?.width ?? 600) - 45) - 10;
    if (limit - f.x > f.w) f.w = limit - f.x;
  }

  // espaço livre abaixo de cada grupo de linhas (até o próximo texto da mesma coluna)
  for (const f of fields) {
    if (f.type !== "lines" || f.bullets) continue;
    const last = f.lines[f.lines.length - 1];
    const pitch = f.lines.length > 1 ? f.lines[0].y - f.lines[1].y : f.size * 1.5;
    const below = items
      .filter((o) => o.page === f.page && o.y < last.y - 2 && o.x < last.x + last.w && o.x + o.w > last.x)
      .sort((a, b) => b.y - a.y)[0];
    const floor = below ? below.y + below.h + f.size * 1.6 : last.y - pitch * 1.6;
    f.bottom = Math.min(last.y - 1, Math.max(last.y - pitch * 1.6, floor));
    // largura útil: até o próximo texto à direita nessas alturas (outra coluna) ou a margem da página
    const first = f.lines[0];
    const end = Math.max(...f.lines.map((l) => l.x + l.w));
    const rightItem = items
      .filter((o) => o.page === f.page && o.x > end - 2 && o.y <= first.y + pitch + 2 && o.y >= (f.bottom ?? last.y) - 2)
      .sort((a, b) => a.x - b.x)[0];
    const margin = (pages[f.page - 1]?.width ?? 600) - 52;
    f.right = Math.max(end, Math.min(rightItem ? rightItem.x - 10 : margin, margin));
  }

  return { pages: pages.map((p) => ({ width: p.width, height: p.height })), fields, ignored: [...ignored] };
}

/** Quais informações este modelo pede (para mostrar ao professor). */
export function keysOf(info: TemplateInfo): PlanKey[] {
  const out: PlanKey[] = [];
  for (const f of info.fields) if (!out.includes(f.key)) out.push(f.key);
  return out;
}
