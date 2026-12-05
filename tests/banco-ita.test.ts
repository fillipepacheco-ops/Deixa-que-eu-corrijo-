import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { ITA_QUESTIONS, filterBank, BANK_QUESTIONS, sourceLabel, contextText } from "../src/lib/banco/enem";

test("ITA: 8 provas, 486 questões, gabarito e cinco alternativas em todas", () => {
  assert.equal(ITA_QUESTIONS.length, 486);
  assert.deepEqual([...new Set(ITA_QUESTIONS.map((q) => q.y))].sort(), [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]);
  for (const q of ITA_QUESTIONS) {
    assert.equal(q.op.length, 5, q.id);
    assert.ok(q.nul || /^[A-E]$/.test(q.ans ?? ""), q.id);
    assert.ok(q.tags.length > 0, q.id);
    for (const s of [q.st, ...q.op, contextText(q)])
      for (const m of s.matchAll(/\[\[img:([^|\]]+)/g)) assert.ok(existsSync("public" + m[1]), m[1]);
  }
});

test("ITA: filtro pela prova e busca por número e ano", () => {
  assert.equal(filterBank(BANK_QUESTIONS, { fonte: "ita" }).length, 486);
  const r = filterBank(BANK_QUESTIONS, { q: "ita 2023 45" });
  assert.equal(r[0].id, "ita-2023-45");
  assert.equal(sourceLabel(r[0]), "ITA 2023");
  assert.ok(filterBank(BANK_QUESTIONS, { fonte: "ita", q: "hipérbole" }).length > 0);
});
