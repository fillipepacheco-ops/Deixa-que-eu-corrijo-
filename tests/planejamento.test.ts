import { test } from "node:test";
import assert from "node:assert/strict";
import { PDFDocument, StandardFonts } from "pdf-lib";
import * as pdfjs from "pdfjs-dist/legacy/build/pdf.mjs";
import { readPdfItems } from "../src/lib/planning/pdf-items";
import { detectTemplate, keysOf } from "../src/lib/planning/template";
import { fillTemplate } from "../src/lib/planning/fill";
import { fixLigatures, hasBrokenLigatures } from "../src/lib/planning/fix-text";
import { buildContent, DEFAULTS } from "../src/lib/planning/content";
import { upcoming } from "../src/lib/planning/schedule";

async function modelo() {
  const doc = await PDFDocument.create();
  const page = doc.addPage([612, 792]);
  const f = await doc.embedFont(StandardFonts.Helvetica);
  const t = (s: string, x: number, y: number) => page.drawText(s, { x, y, size: 10, font: f });
  t("1 IDENTIFICACAO", 50, 740);
  t("Professor(a):", 48, 700);
  t("Turma: A", 320, 700);
  t("Data: ____/____/_____", 48, 680);
  t("Tema da aula: ______________________________________", 48, 660);
  t("5 OBJETIVOS DA AULA", 50, 620);
  t("[ ] ______________________________________________", 48, 600);
  t("[ ] ______________________________________________", 48, 585);
  t("8 RECURSOS DIDATICOS", 50, 550);
  t("[ ] Livro didatico", 48, 530);
  t("[ ] Quadro", 200, 530);
  t("11 TAREFA DE CASA", 50, 500);
  t("______________________________________________", 48, 480);
  t("______________________________________________", 48, 465);
  t("15 ACOMPANHAMENTO DA COORDENACAO", 50, 420);
  t("Coordenador(a): ____________", 48, 400);
  t("Data: ____/____/____", 260, 400);
  return doc.save();
}

test("planejamento: acha os campos do modelo e ignora a coordenação", async () => {
  const bytes = await modelo();
  const { items, pages } = await readPdfItems(pdfjs as never, bytes);
  const info = detectTemplate(items, pages);
  const keys = keysOf(info);
  for (const k of ["professor", "turma", "data", "tema", "objetivos", "recursos", "tarefa"]) assert.ok(keys.includes(k as never), k);
  assert.equal(info.fields.filter((f) => f.key === "data").length, 1, "Data da coordenação fica de fora");
  const content = buildContent(
    [{ date: "2027-03-11", bimestre: 1, kind: "Conteúdo", aulas: [{ titulo: "Razão e proporção", descricao: "Grandezas proporcionais." }], bncc: ["EF09MA08"], ref: "Cap. 3" }],
    { ...DEFAULTS, professor: "Fulano", turma: "B" },
  );
  assert.equal(content.data, "11/03/2027");
  assert.match(content.habilidades[0], /EF09MA08/);
  const out = await fillTemplate(bytes, info, [content, content]);
  const filled = await PDFDocument.load(out);
  assert.equal(filled.getPageCount(), 2);
  const text = (await readPdfItems(pdfjs as never, out)).items.map((i) => i.str).join(" ");
  assert.match(text, /Fulano/);
  assert.match(text, /Razão e proporção/);
});

test("planejamento: conserta ligaduras quebradas e calcula os envios", () => {
  const s = "Matemá=ca ProgramáUco Jxação grákco desako ciennkca";
  assert.ok(hasBrokenLigatures(s));
  assert.equal(fixLigatures(s), "Matemática Programático fixação gráfico desafio científica");
  const u = upcoming("2027-01-22", 15, 2);
  assert.deepEqual(u[1], { from: "2027-02-06", to: "2027-02-20" });
});

import { suggestHabilidades } from "../src/lib/planning/bncc-match";
const codes = (tema: string, disciplina: string, serie: string, extra = "") =>
  suggestHabilidades({ text: `${tema}. ${extra}`, tema, disciplina, serie }).map((s) => s.match(/\((\w+)\)/)![1]);

test("BNCC: liga o conteúdo às habilidades certas (e não inventa)", () => {
  assert.ok(codes("Função afim: definição e gráfico; zero da função afim", "Matemática", "9º Ano").includes("EF09MA06"));
  assert.ok(codes("Introdução a funções: plano e produto cartesiano; definição de função", "Matemática", "1º Ano").some((c) => c.startsWith("EM13MAT40")));
  assert.ok(codes("Gênero notícia", "Língua Portuguesa", "7º ano", "estrutura, manchete, lide").includes("EF67LP10"));
  assert.deepEqual(codes("Máquinas simples", "Ciências", "7º ano", "alavancas, roldanas e planos inclinados"), ["EF07CI01"]);
  assert.ok(!codes("Números e operações; linguagem dos conjuntos", "Matemática", "1º Ano").includes("EM13MAT405"));
  assert.deepEqual(codes("Leis de Newton", "Física", "1ª série", "força, massa e aceleração"), []);
});
