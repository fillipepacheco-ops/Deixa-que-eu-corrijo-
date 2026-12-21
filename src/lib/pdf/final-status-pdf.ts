/**
 * Conselho final em PDF: resumo (liberados / em recuperação / retidos) e a lista da turma
 * com as notas e a situação de cada aluno, para entregar à gestão ou arquivar.
 * Gerado no navegador (pdf-lib), na fonte Calibri (Carlito) do app.
 */
import fontkit from "@pdf-lib/fontkit";
import { PDFDocument, StandardFonts, rgb, type PDFFont, type PDFImage, type PDFPage, type RGB } from "pdf-lib";
import { A4, BRAND, mm, sanitize } from "./common";

export type FinalSituacao = "aprovado" | "retido" | null;

export interface FinalStatusPdfInput {
  className: string;
  termLabel: string;
  assessments: { title: string; max: number }[];
  students: { name: string; roll: number | null; inactive: boolean; inactiveReason: string | null; scores: (number | null)[]; average: number | null; situacao: FinalSituacao }[];
  fonts?: { regular: Uint8Array; bold: Uint8Array } | null;
  logo?: Uint8Array | null;
  /** Logo da escola da turma (PNG ou JPEG) e o nome dela. */
  schoolLogo?: Uint8Array | null;
  schoolName?: string | null;
}

const C = {
  green: { strong: rgb(0x13 / 255, 0x7a / 255, 0x1a / 255), soft: rgb(0.94, 0.97, 0.92), text: rgb(0x0f / 255, 0x4a / 255, 0x27 / 255) },
  orange: { strong: rgb(0.976, 0.451, 0.086), soft: rgb(1, 0.969, 0.929), text: rgb(0.604, 0.204, 0.071) },
  red: { strong: rgb(0.863, 0.149, 0.149), soft: rgb(0.996, 0.949, 0.949), text: rgb(0.6, 0.106, 0.106) },
  gray: { strong: rgb(0.6, 0.62, 0.61), soft: rgb(0.96, 0.965, 0.96), text: rgb(0.42, 0.45, 0.43) },
};
const num = (v: number) => v.toLocaleString("pt-BR", { maximumFractionDigits: 1 });

function fit(font: PDFFont, size: number, text: string, width: number) {
  let t = sanitize(font, text);
  if (font.widthOfTextAtSize(t, size) <= width) return t;
  while (t.length > 1 && font.widthOfTextAtSize(t + "…", size) > width) t = t.slice(0, -1);
  return t + "…";
}

export async function generateFinalStatusPdf(input: FinalStatusPdfInput): Promise<Uint8Array> {
  const doc = await PDFDocument.create();
  doc.setTitle(`Conselho final · ${input.className} · ${input.termLabel}`);
  doc.setCreator("Deixa que eu Corrijo");
  let regular: PDFFont, bold: PDFFont;
  try {
    if (!input.fonts) throw new Error("sem fonte");
    doc.registerFontkit(fontkit);
    const opt = { subset: true, features: { liga: false, kern: false, calt: false } };
    regular = await doc.embedFont(input.fonts.regular, opt);
    bold = await doc.embedFont(input.fonts.bold, opt);
  } catch {
    regular = await doc.embedFont(StandardFonts.Helvetica);
    bold = await doc.embedFont(StandardFonts.HelveticaBold);
  }
  let logo: PDFImage | null = null;
  try {
    if (input.logo?.length) logo = await doc.embedPng(input.logo);
  } catch {
    logo = null;
  }

  let schoolLogo: PDFImage | null = null;
  if (input.schoolLogo?.length) {
    try {
      schoolLogo = input.schoolLogo[0] === 0x89 ? await doc.embedPng(input.schoolLogo) : await doc.embedJpg(input.schoolLogo);
    } catch {
      schoolLogo = null;
    }
  }

  const landscape = input.assessments.length > 4;
  const W = landscape ? A4.h : A4.w;
  const H = landscape ? A4.w : A4.h;
  const M = mm(14);
  const TW = W - 2 * M;
  const ROW = 19;

  const active = input.students.filter((s) => !s.inactive);
  const groups = {
    aprovado: active.filter((s) => s.situacao === "aprovado").length,
    pendente: active.filter((s) => !s.situacao).length,
    retido: active.filter((s) => s.situacao === "retido").length,
  };

  // colunas: nº, aluno, notas..., nota final, situação
  const scoreW = landscape ? 62 : 58;
  const cols = [
    { label: "Nº", w: 26, align: "center" as const },
    { label: "Aluno", w: 0, align: "left" as const },
    ...input.assessments.map((a) => ({ label: `${a.title} (${num(a.max)})`, w: scoreW, align: "center" as const })),
    { label: "Nota final", w: 56, align: "center" as const },
    { label: "Situação", w: 96, align: "center" as const },
  ];
  cols[1].w = TW - cols.reduce((a, c) => a + c.w, 0);

  const txt = (p: PDFPage, t: string, x: number, y: number, font: PDFFont, size: number, color: RGB = BRAND.ink) =>
    p.drawText(sanitize(font, t), { x, y, size, font, color });
  const centered = (p: PDFPage, t: string, cx: number, y: number, font: PDFFont, size: number, color: RGB) => {
    const s = sanitize(font, t);
    p.drawText(s, { x: cx - font.widthOfTextAtSize(s, size) / 2, y, size, font, color });
  };
  const pill = (p: PDFPage, label: string, cx: number, cy: number, tone: (typeof C)["green"], solid: boolean) => {
    const size = 8.5;
    const w = bold.widthOfTextAtSize(label, size) + 14;
    const h = 13;
    p.drawRectangle({ x: cx - w / 2, y: cy - h / 2, width: w, height: h, color: solid ? tone.strong : tone.soft, borderColor: tone.strong, borderWidth: solid ? 0 : 0.6 });
    centered(p, label, cx, cy - 3, bold, size, solid ? BRAND.white : tone.text);
  };

  let page!: PDFPage;
  let y = 0;
  let pageNo = 0;
  const emitted = new Date().toLocaleDateString("pt-BR", { timeZone: "America/Sao_Paulo" });

  const tableHeader = () => {
    const h = 26;
    page.drawRectangle({ x: M, y: y - h, width: TW, height: h, color: BRAND.dark });
    let x = M;
    cols.forEach((c) => {
      const size = 8.5;
      if (c.align === "left") txt(page, fit(bold, size, c.label, c.w - 8), x + 6, y - 16, bold, size, BRAND.white);
      else {
        // títulos longos das avaliações em duas linhas
        const words = sanitize(bold, c.label).split(" ");
        let l1 = "";
        let i = 0;
        while (i < words.length && bold.widthOfTextAtSize(`${l1} ${words[i]}`.trim(), size) <= c.w - 6) l1 = `${l1} ${words[i++]}`.trim();
        const l2 = words.slice(i).join(" ");
        if (!l2) centered(page, l1 || fit(bold, size, c.label, c.w - 6), x + c.w / 2, y - 16, bold, size, BRAND.white);
        else {
          centered(page, l1, x + c.w / 2, y - 11, bold, size, BRAND.white);
          centered(page, fit(bold, size, l2, c.w - 6), x + c.w / 2, y - 21, bold, size, BRAND.white);
        }
      }
      x += c.w;
    });
    y -= h;
  };

  const newPage = () => {
    page = doc.addPage([W, H]);
    pageNo++;
    y = H - M;
    // topo: logo da escola (ou a do app, se a escola não tiver) à esquerda; título, escola e turma à direita
    const headH = 50;
    const mainLogo = schoolLogo ?? logo;
    let logoW = 0;
    if (mainLogo) {
      const sc = Math.min(headH / mainLogo.height, mm(55) / mainLogo.width);
      logoW = mainLogo.width * sc;
      const h = mainLogo.height * sc;
      page.drawImage(mainLogo, { x: M, y: y - (headH + h) / 2, width: logoW, height: h });
    }
    const right = (t: string, yy: number, font: PDFFont, size: number, color: RGB) => {
      const s = fit(font, size, t, TW - logoW - 20);
      page.drawText(s, { x: M + TW - font.widthOfTextAtSize(s, size), y: yy, size, font, color });
    };
    right("Conselho final · Situação dos alunos", y - 15, bold, 15, BRAND.dark);
    if (input.schoolName) right(input.schoolName, y - 30, bold, 10.5, BRAND.mid);
    right(`${input.className} · ${input.termLabel}`, y - (input.schoolName ? 43 : 31), regular, 10.5, BRAND.gray);
    y -= headH + 8;
    page.drawLine({ start: { x: M, y }, end: { x: M + TW, y }, thickness: 1.2, color: BRAND.vivid });
    y -= 14;
  };

  const footer = () => {
    let fx = M;
    if (schoolLogo && logo) {
      const h = 14;
      const w = (logo.width / logo.height) * h;
      page.drawImage(logo, { x: M, y: M - 20, width: w, height: h });
      fx += w + 8;
    }
    const left = `Emitido em ${emitted}${schoolLogo && logo ? "" : " · Deixa que eu Corrijo"}`;
    txt(page, left, fx, M - 16, regular, 8, BRAND.gray);
    const right = `Página ${pageNo}`;
    txt(page, right, M + TW - regular.widthOfTextAtSize(right, 8), M - 16, regular, 8, BRAND.gray);
  };

  newPage();

  // resumo: três cartões
  const gap = 10;
  const cardW = (TW - 2 * gap) / 3;
  const cardH = 52;
  const cards: { n: number; label: string; tone: (typeof C)["green"] }[] = [
    { n: groups.aprovado, label: "Liberados (aprovados)", tone: C.green },
    { n: groups.pendente, label: "Ainda em recuperação", tone: C.orange },
    { n: groups.retido, label: "Retidos", tone: C.red },
  ];
  cards.forEach((c, i) => {
    const x = M + i * (cardW + gap);
    page.drawRectangle({ x, y: y - cardH, width: cardW, height: cardH, color: c.tone.soft, borderColor: c.tone.strong, borderWidth: 0.8 });
    page.drawRectangle({ x, y: y - cardH, width: 4, height: cardH, color: c.tone.strong });
    txt(page, String(c.n), x + 14, y - 30, bold, 24, c.tone.text);
    txt(page, c.label, x + 14, y - 44, bold, 9.5, c.tone.text);
  });
  y -= cardH + 8;
  const inactive = input.students.length - active.length;
  txt(page, `${active.length} alunos frequentes${inactive ? ` · ${inactive} transferido(s) ou sem frequência (fora da contagem)` : ""}`, M, y - 4, regular, 9, BRAND.gray);
  y -= 20;

  tableHeader();
  input.students.forEach((s, ri) => {
    if (y - ROW < M + 14) {
      footer();
      newPage();
      tableHeader();
    }
    const top = y;
    if (ri % 2 === 1) page.drawRectangle({ x: M, y: top - ROW, width: TW, height: ROW, color: rgb(0.978, 0.983, 0.978) });
    const baseY = top - ROW + 6.5;
    const ink = s.inactive ? C.gray.text : BRAND.ink;
    let x = M;
    cols.forEach((c, i) => {
      const cx = x + c.w / 2;
      if (i === 0) centered(page, s.roll === null ? "" : String(s.roll), cx, baseY, regular, 9.5, BRAND.gray);
      else if (i === 1) txt(page, fit(s.inactive ? regular : bold, 10, s.name, c.w - 10), x + 6, baseY, s.inactive ? regular : bold, 10, ink);
      else if (i < cols.length - 2) {
        const v = s.scores[i - 2];
        centered(page, v === null || v === undefined ? "–" : num(v), cx, baseY, regular, 10, v === null || v === undefined ? C.gray.strong : ink);
      } else if (i === cols.length - 2) {
        const v = s.average;
        centered(page, v === null ? "–" : num(v), cx, baseY, bold, 10.5, v === null ? C.gray.strong : s.inactive ? C.gray.text : v < 6 ? C.red.strong : C.green.strong);
      } else {
        const cy = top - ROW / 2;
        if (s.inactive) pill(page, sanitize(bold, s.inactiveReason || "Não frequenta"), cx, cy, C.gray, false);
        else if (s.situacao === "aprovado") pill(page, "Aprovado", cx, cy, C.green, true);
        else if (s.situacao === "retido") pill(page, "Retido", cx, cy, C.red, true);
        else pill(page, "Em recuperação", cx, cy, C.orange, true);
      }
      x += c.w;
    });
    page.drawLine({ start: { x: M, y: top - ROW }, end: { x: M + TW, y: top - ROW }, thickness: 0.4, color: rgb(0.86, 0.88, 0.87) });
    y -= ROW;
  });

  // assinaturas
  if (y < M + 70) {
    footer();
    newPage();
  }
  y -= 44;
  const sigW = (TW - 40) / 2;
  ["Professor(a)", "Coordenação / Direção"].forEach((label, i) => {
    const x = M + i * (sigW + 40);
    page.drawLine({ start: { x, y }, end: { x: x + sigW, y }, thickness: 0.6, color: BRAND.ink });
    centered(page, label, x + sigW / 2, y - 12, regular, 9, BRAND.gray);
  });
  footer();
  return doc.save();
}
