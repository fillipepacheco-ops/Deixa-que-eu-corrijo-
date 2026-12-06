import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { IME_QUESTIONS, filterBank, BANK_QUESTIONS, sourceLabel, answerLabel, isMilitary } from "../src/lib/banco/enem";

test("IME: 8 provas objetivas, 320 questões, gabarito oficial e cinco alternativas em todas", () => {
  assert.equal(IME_QUESTIONS.length, 320);
  assert.deepEqual([...new Set(IME_QUESTIONS.map((q) => q.y))].sort(), [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]);
  for (const q of IME_QUESTIONS) {
    assert.equal(q.src, "ime");
    assert.ok(isMilitary(q));
    assert.equal(q.op.length, 5, q.id);
    assert.ok(q.op.every((o) => o.startsWith("[[img:/banco/ime/")), q.id);
    assert.ok(q.nul || /^[A-E]$/.test(q.ans ?? ""), q.id);
    assert.ok(q.tags.length > 0, q.id);
    assert.equal(q.d, q.n <= 15 ? "Matemática" : q.n <= 30 ? "Física" : "Química", q.id);
    for (const s of [q.st, ...q.op]) for (const m of s.matchAll(/\[\[img:([^|\]]+)/g)) assert.ok(existsSync("public" + m[1]), m[1]);
  }
  // anuladas pelo IME (gabaritos definitivos)
  assert.deepEqual(IME_QUESTIONS.filter((q) => q.nul).map((q) => q.id).sort(),
    ["ime-2020-14", "ime-2020-28", "ime-2022-01", "ime-2022-29", "ime-2023-30", "ime-2023-40", "ime-2024-08", "ime-2026-40"]);
  assert.match(answerLabel(IME_QUESTIONS.find((q) => q.id === "ime-2026-40")!), /anulada pelo IME/);
  assert.equal(IME_QUESTIONS.find((q) => q.id === "ime-2026-01")!.ans, "D");
  assert.equal(IME_QUESTIONS.find((q) => q.id === "ime-2019-40")!.ans, "A");
});

test("IME: filtro pela prova e busca por número e ano", () => {
  assert.equal(filterBank(BANK_QUESTIONS, { fonte: "ime" }).length, 320);
  const r = filterBank(BANK_QUESTIONS, { q: "ime 2024 12" });
  assert.equal(r[0].id, "ime-2024-12");
  assert.equal(sourceLabel(r[0]), "IME 2024");
  assert.ok(filterBank(BANK_QUESTIONS, { fonte: "ime", q: "hipérbole" }).length > 0);
});
