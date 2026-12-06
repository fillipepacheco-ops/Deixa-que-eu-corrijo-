import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { AFA_QUESTIONS, filterBank, BANK_QUESTIONS, sourceLabel, answerLabel, isMilitary, contextText } from "../src/lib/banco/enem";

const ORDER: Record<number, string> = { 2018: "PMIF", 2019: "PMIF", 2021: "IFPM", 2022: "IFPM", 2023: "IFPM", 2024: "PMIF", 2025: "PMIF" };
const DISC: Record<string, string[]> = { P: ["Língua Portuguesa", "Literatura"], M: ["Matemática"], I: ["Língua Inglesa"], F: ["Física"] };

test("AFA: 7 provas (versão A), 448 questões, quatro alternativas e gabarito oficial", () => {
  assert.equal(AFA_QUESTIONS.length, 448);
  assert.deepEqual([...new Set(AFA_QUESTIONS.map((q) => q.y))].sort(), [2018, 2019, 2021, 2022, 2023, 2024, 2025]);
  for (const q of AFA_QUESTIONS) {
    assert.equal(q.src, "afa");
    assert.ok(isMilitary(q));
    assert.equal(q.op.length, 4, q.id);
    assert.ok(q.op.every((o) => o.startsWith("[[img:/banco/afa/")), q.id);
    assert.ok(q.nul || /^[A-D]$/.test(q.ans ?? ""), q.id);
    assert.ok(q.tags.length > 0, q.id);
    assert.ok(DISC[ORDER[q.y][Math.floor((q.n - 1) / 16)]].includes(q.d), q.id);
    for (const s of [q.st, ...q.op, contextText(q)]) for (const m of s.matchAll(/\[\[img:([^|\]]+)/g)) assert.ok(existsSync("public" + m[1]), m[1]);
  }
  assert.equal(AFA_QUESTIONS.filter((q) => q.nul).length, 12);
  assert.match(answerLabel(AFA_QUESTIONS.find((q) => q.id === "afa-2018-14")!), /anulada pela AFA/);
  assert.equal(AFA_QUESTIONS.find((q) => q.id === "afa-2025-01")!.ans, "B");
  assert.equal(AFA_QUESTIONS.find((q) => q.id === "afa-2018-01")!.ans, "D");
});

test("AFA: textos-base ligados às questões de Português e Inglês; Matemática sem texto", () => {
  for (const q of AFA_QUESTIONS) {
    const s = ORDER[q.y][Math.floor((q.n - 1) / 16)];
    if (s === "P" || s === "I") assert.ok(contextText(q).startsWith("[[img:/banco/afa/"), q.id);
    if (s === "M") assert.equal(q.ctx, undefined, q.id);
  }
  // questão que compara dois textos traz os dois
  assert.equal(AFA_QUESTIONS.find((q) => q.id === "afa-2024-41")!.ctx, "afa-2024-t06+afa-2024-t07");
});

test("AFA: filtro pela prova e busca por número e ano", () => {
  assert.equal(filterBank(BANK_QUESTIONS, { fonte: "afa" }).length, 448);
  const r = filterBank(BANK_QUESTIONS, { q: "afa 2023 12" });
  assert.equal(r[0].id, "afa-2023-12");
  assert.equal(sourceLabel(r[0]), "AFA 2023");
  assert.ok(filterBank(BANK_QUESTIONS, { fonte: "afa", q: "Carnot" }).length > 0);
});
