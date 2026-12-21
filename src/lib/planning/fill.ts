/**
 * Preenche o MODELO da escola (o próprio PDF, com logo e layout intactos) com o
 * conteúdo de um ou mais planejamentos. Cada planejamento = uma cópia do modelo.
 */
import { PDFDocument, rgb, StandardFonts, type PDFFont, type PDFPage } from "pdf-lib";
import fontkit from "@pdf-lib/fontkit";
import type { PlanContent, TemplateField, TemplateInfo } from "./types";
import { norm } from "./template";

const INK = rgb(0.08, 0.09, 0.16);
const WHITE = rgb(1, 1, 1);

const SWAP: Record<string, string> = {
  "√": "raiz de ",
  "Δ": "delta",
  "π": "pi",
  "₁": "1",
  "₂": "2",
  "–": "-",
  "—": "-",
  "“": '"',
  "”": '"',
  "’": "'",
  "•": "-",
};

function safeText(font: PDFFont, chars: Set<number> | null, s: string): string {
  let out = "";
  for (const ch of s.replace(/\s+/g, " ")) {
    const cp = ch.codePointAt(0)!;
    if (chars ? chars.has(cp) : cp < 256) out += ch;
    else if (SWAP[ch] !== undefined) out += safeText(font, chars, SWAP[ch]);
    else if (ch === "²") out += "^2";
    else if (ch === "³") out += "^3";
  }
  return out;
}

function wrap(font: PDFFont, text: string, size: number, width: number): string[] {
  const words = text.split(" ").filter(Boolean);
  const rows: string[] = [];
  let cur = "";
  for (const w of words) {
    const tryRow = cur ? `${cur} ${w}` : w;
    if (font.widthOfTextAtSize(tryRow, size) <= width || !cur) cur = tryRow;
    else {
      rows.push(cur);
      cur = w;
    }
  }
  if (cur) rows.push(cur);
  return rows;
}

/** Linha justificada: espalha as palavras até a margem (a última linha do parágrafo fica normal). */
function drawRow(page: PDFPage, font: PDFFont, row: { text: string; last: boolean }, x: number, y: number, size: number, width: number) {
  const words = row.text.split(" ").filter(Boolean);
  const natural = font.widthOfTextAtSize(row.text, size);
  if (row.last || words.length < 2 || natural < width * 0.6) {
    page.drawText(row.text, { x, y, size, font, color: INK });
    return;
  }
  const wordsW = words.reduce((s, w) => s + font.widthOfTextAtSize(w, size), 0);
  const gap = (width - wordsW) / (words.length - 1);
  // espaços largos demais ficam feios: nesse caso, alinha à esquerda
  if (gap > font.widthOfTextAtSize(" ", size) * 2.2) {
    page.drawText(row.text, { x, y, size, font, color: INK });
    return;
  }
  let cx = x;
  for (const w of words) {
    page.drawText(w, { x: cx, y, size, font, color: INK });
    cx += font.widthOfTextAtSize(w, size) + gap;
  }
}

/** Quebra os itens em linhas, marcando a última linha de cada item (não justifica). */
function layout(font: PDFFont, items: string[], size: number, width: number) {
  return items.flatMap((t) => {
    const rows = wrap(font, t, size, width);
    return rows.map((text, i) => ({ text, last: i === rows.length - 1 }));
  });
}

function ellipsize(font: PDFFont, s: string, size: number, width: number): string {
  if (font.widthOfTextAtSize(s, size) <= width) return s;
  let t = s;
  while (t.length > 1 && font.widthOfTextAtSize(t + "…", size) > width) t = t.slice(0, -1);
  return t.trimEnd() + "…";
}

const asList = (v: string | string[]): string[] => (Array.isArray(v) ? v.filter((x) => x.trim()) : v.trim() ? [v] : []);

export function sameOption(a: string, b: string): boolean {
  const x = norm(a).replace(/[^a-z0-9 ]/g, " ").replace(/\s+/g, " ").trim();
  const y = norm(b).replace(/[^a-z0-9 ]/g, " ").replace(/\s+/g, " ").trim();
  if (!x || !y) return false;
  if (x === y || x.startsWith(y + " ") || y.startsWith(x + " ")) return true;
  // "Datashow" ↔ "Datashow / Projetor"; mas "Atividade individual" ≠ "Atividade em grupo"
  const [wx, wy] = [x.split(" "), y.split(" ")];
  return (wx.length === 1 || wy.length === 1) && wx[0] === wy[0];
}

function drawField(page: PDFPage, f: TemplateField, c: PlanContent, font: PDFFont, chars: Set<number> | null) {
  const T = (s: string) => safeText(font, chars, s);

  if (f.type === "check") {
    const opts = asList(c[f.key] as string | string[]);
    if (opts.some((o) => sameOption(o, f.label))) {
      page.drawText("X", { x: f.x + f.size * 0.3, y: f.y + 0.6, size: f.size * 0.82, font, color: INK });
    }
    return;
  }

  if (f.type === "text") {
    const value = T(String(c[f.key] ?? "").trim());
    if (!value) return;
    if (f.cover || f.date) {
      const cx = f.cover?.x ?? f.x - 2;
      const cw = f.cover?.w ?? f.w + 2;
      page.drawRectangle({ x: cx - 0.5, y: f.y - f.size * 0.35, width: cw + 1.5, height: f.size * 1.55, color: WHITE });
    }
    let size = f.size;
    const room = Math.max(f.w, 40);
    while (size > 7.5 && font.widthOfTextAtSize(value, size) > room) size -= 0.5;
    page.drawText(ellipsize(font, value, size, room), { x: f.cover ? f.cover.x + 2.5 : f.x, y: f.cover || f.date ? f.y : f.y + 1.3, size, font, color: INK });
    return;
  }

  // várias linhas
  const items = asList(c[f.key] as string | string[]).map(T);
  if (!items.length) return;
  const lines = f.lines;
  const pitch = lines.length > 1 ? Math.abs(lines[0].y - lines[1].y) : f.size * 1.4;

  if (f.bullets) {
    items.slice(0, lines.length).forEach((text, i) => {
      const l = lines[i];
      let size = f.size;
      while (size > 7 && font.widthOfTextAtSize(text, size) > l.w - 2) size -= 0.5;
      if (l.bx !== undefined) page.drawText("X", { x: l.bx + f.size * 0.3, y: l.y + 0.6, size: f.size * 0.82, font, color: INK });
      page.drawText(ellipsize(font, text, size, l.w - 2), { x: l.x + 1, y: l.y + 1.3, size, font, color: INK });
    });
    return;
  }

  const minW = Math.min(...lines.map((l) => l.w)) - 3;
  const x0 = Math.min(...lines.map((l) => l.x)) + 1.5;
  // 1) uma linha de texto em cada linha do modelo (mesmo tamanho de letra do modelo)
  for (const size of [f.size, f.size - 0.5, f.size - 1]) {
    const rows = layout(font, items, size, minW);
    if (rows.length <= lines.length) {
      rows.forEach((r, i) => drawRow(page, font, r, lines[i].x + 1.5, lines[i].y + 1.3, size, minW));
      return;
    }
  }
  // 2) não coube: apaga as linhas pontilhadas desse campo e escreve um parágrafo
  //    justificado no espaço todo, sem passar por cima de nada
  for (const l of lines) page.drawRectangle({ x: l.x - 1, y: l.y - 3, width: l.w + 2, height: 4.2, color: WHITE });
  const top = lines[0].y + pitch * 0.42;
  const bottom = lines[lines.length - 1].y - 1;
  for (let size = f.size - 1; ; size = Math.max(6, size - 0.25)) {
    const lead = size * 1.18;
    const capacity = Math.floor((top - bottom) / lead) + 1;
    const rows = layout(font, items, size, minW);
    if (rows.length <= capacity || size <= 6) {
      rows.slice(0, capacity).forEach((r, i) => {
        const last = i === capacity - 1 && rows.length > capacity;
        drawRow(page, font, last ? { text: ellipsize(font, r.text + " …", size, minW), last: true } : r, x0, top - i * lead, size, minW);
      });
      return;
    }
  }
}

export async function fillTemplate(
  templatePdf: Uint8Array,
  info: TemplateInfo,
  contents: PlanContent[],
  fontBytes?: Uint8Array | null,
): Promise<Uint8Array> {
  const src = await PDFDocument.load(templatePdf, { ignoreEncryption: true });
  const out = await PDFDocument.create();
  let font: PDFFont;
  let chars: Set<number> | null = null;
  if (fontBytes) {
    out.registerFontkit(fontkit);
    font = await out.embedFont(fontBytes, { subset: true });
    chars = new Set(font.getCharacterSet());
  } else font = await out.embedFont(StandardFonts.Helvetica);

  const idx = src.getPageIndices();
  for (const c of contents) {
    const pages = await out.copyPages(src, idx);
    pages.forEach((p) => out.addPage(p));
    for (const f of info.fields) {
      const page = pages[f.page - 1];
      if (page) drawField(page, f, c, font, chars);
    }
  }
  out.setTitle("Planejamento");
  out.setProducer("Deixa que eu Corrijo");
  return out.save();
}
