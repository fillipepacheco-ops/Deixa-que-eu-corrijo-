import { test } from "node:test";
import assert from "node:assert/strict";
import { PDFDocument } from "pdf-lib";
import { buildPrintPdf } from "../src/services/print";

/** Supabase falso: só o suficiente para montar a impressão. */
function fakeSupabase() {
  const tables: Record<string, unknown[]> = {
    assessments: [{ id: "a1", class_id: "c1", title: "Prova de Teste", subject: "Matemática", grade_level: "9º ano", teacher_name: "Prof", school_name: "Escola", school_logo_path: null, applied_on: "2026-12-01", instructions: null, template: "larga_escala", max_score: 10, annul_policy: "credit_all", status: "draft", classes: { name: "9º A" } }],
    assessment_questions: [
      { id: "q1", position: 1, type: "multiple_choice", statement: "Quanto é 2+2?", options: [{ label: "A", text: "3" }, { label: "B", text: "4" }], correct_answers: ["B"], weight: 1, annulled: false, table_data: null, image_path: null },
      { id: "q2", position: 2, type: "true_false", statement: "1 é primo.", options: [], correct_answers: ["E"], weight: 1, annulled: false, table_data: null, image_path: null },
    ],
    students: [
      { id: "s1", name: "Ana", roll_number: 1 },
      { id: "s2", name: "Bruno", roll_number: 2 },
    ],
    answer_sheets: [],
  };
  let seq = 1000;
  const query = (table: string) => {
    let rows = [...(tables[table] ?? [])];
    let inserted: unknown[] | null = null;
    const q: Record<string, unknown> = {
      select: () => q,
      eq: (col: string, val: unknown) => {
        rows = rows.filter((r) => (r as Record<string, unknown>)[col] === undefined || (r as Record<string, unknown>)[col] === val);
        return q;
      },
      order: () => q,
      in: () => q,
      update: () => q,
      maybeSingle: async () => ({ data: rows[0] ?? null }),
      single: async () => ({ data: (inserted ?? rows)[0] ?? null }),
      insert: (vals: Record<string, unknown>[]) => {
        inserted = vals.map((v) => ({ ...v, sheet_number: ++seq }));
        tables[table].push(...inserted);
        return q;
      },
      then: (res: (v: unknown) => void) => res({ data: inserted ?? rows, error: null }),
    };
    return q;
  };
  return { from: query, storage: { from: () => ({ download: async () => ({ data: null }) }) } } as never;
}

async function pages(bytes: Uint8Array) {
  return (await PDFDocument.load(bytes)).getPageCount();
}

test("impressão: turma toda e um aluno; prova, cartão e prova + cartão", async () => {
  const sb = fakeSupabase();
  const provaUm = await pages(await buildPrintPdf(sb, "a1", { doc: "prova", studentId: "s1" }));
  assert.ok(provaUm >= 2); // capa + questões
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "prova" })), provaUm * 2);
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "prova", blank: true })), provaUm);
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "cartao", studentId: "s2" })), 1);
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "cartao" })), 2 + 3); // 2 alunos + 3 em branco
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "kit" })), (provaUm + 1) * 2);
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "kit", studentId: "s1" })), provaUm + 1);
  await assert.rejects(() => buildPrintPdf(sb, "a1", { doc: "prova", studentId: "nao-existe" }), /Aluno não encontrado/);
});

test("cartões: dois por folha (A4 deitada), sem meia folha sobrando", async () => {
  const sb = fakeSupabase();
  // 2 alunos + 3 em branco = 5 → ganha mais 1 em branco → 6 cartões em 3 folhas
  const turma = await PDFDocument.load(await buildPrintPdf(sb, "a1", { doc: "cartao", cardsPerSheet: 2 }));
  assert.equal(turma.getPageCount(), 3);
  const { width, height } = turma.getPage(0).getSize();
  assert.ok(width > height, "folha deitada");
  // alunos escolhidos: sem cartões extras
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "cartao", studentIds: ["s1", "s2"], cardsPerSheet: 2 })), 1);
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "cartao", studentId: "s1", cardsPerSheet: 2 })), 1);
  // só vale para cartões: a prova continua igual
  const provaUm = await pages(await buildPrintPdf(sb, "a1", { doc: "prova", studentId: "s1" }));
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "prova", studentId: "s1", cardsPerSheet: 2 })), provaUm);
});

test("frente e verso: cada prova fecha em número par e o cartão sai em folha própria", async () => {
  const sb = fakeSupabase();
  const provaUm = await pages(await buildPrintPdf(sb, "a1", { doc: "prova", studentId: "s1" }));
  const par = provaUm + (provaUm % 2);
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "kit", duplex: true })), (par + 2) * 2); // cartão com verso em branco
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "prova", duplex: true })), par * 2);
  // cartões não mudam
  assert.equal(await pages(await buildPrintPdf(sb, "a1", { doc: "cartao", duplex: true })), 2 + 3);
});

test("turma de 35: prova + cartão sai a tempo (bem abaixo do limite de 60 s do servidor)", async () => {
  const sb = fakeSupabase() as unknown as { from: (t: string) => unknown };
  const many = Array.from({ length: 35 }, (_, i) => ({ id: `x${i}`, name: `Aluno ${i + 1}`, roll_number: i + 1 }));
  const orig = sb.from;
  (sb as { from: (t: string) => unknown }).from = (t: string) => {
    const q = orig(t) as Record<string, unknown>;
    if (t === "students") q.then = (res: (v: unknown) => void) => res({ data: many, error: null });
    return q;
  };
  const t0 = Date.now();
  const n = await pages(await buildPrintPdf(sb as never, "a1", { doc: "kit" }));
  const ms = Date.now() - t0;
  assert.ok(n >= 35 * 2);
  assert.ok(ms < 30_000, `levou ${ms} ms`);
  console.log(`kit 35 alunos: ${n} páginas em ${ms} ms`);
});
