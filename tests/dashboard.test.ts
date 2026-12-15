import { test } from "node:test";
import assert from "node:assert/strict";
import { lastMonths, monthKey, monthlySeries, niceMax, pctChange } from "../src/lib/billing/dashboard";

test("mês no fuso de Brasília", () => {
  // 1º de dezembro 01h UTC ainda é 30 de novembro em Brasília
  assert.equal(monthKey("2026-12-01T01:00:00Z"), "2026-11");
  assert.equal(monthKey("2026-12-01T05:00:00Z"), "2026-12");
});

test("últimos meses atravessando o ano", () => {
  assert.deepEqual(lastMonths(3, new Date("2027-01-15T12:00:00Z")), ["2026-11", "2026-12", "2027-01"]);
  assert.equal(lastMonths(12, new Date("2026-12-14T12:00:00Z")).length, 12);
});

test("receita por mês usa o plano da hora e ignora desfeitos", () => {
  const s = monthlySeries(
    [
      { action: "pagou", at: "2026-12-03T15:00:00Z", before: { plan: "professor" } },
      { action: "pagou", at: "2026-12-04T15:00:00Z", before: { plan: "direcao" } },
      { action: "pagou", at: "2026-12-05T15:00:00Z", before: { plan: "direcao" }, undone: true },
      { action: "suspender", at: "2026-12-05T15:00:00Z" },
      { action: "pagou", at: "2026-11-10T15:00:00Z", before: { plan: "professor" } },
    ],
    ["2026-12-01T15:00:00Z", "2026-12-02T15:00:00Z"],
    ["2026-11", "2026-12"],
  );
  assert.equal(s[0].cents, 990);
  assert.equal(s[1].cents, 990 + 2990);
  assert.equal(s[1].payments, 2);
  assert.equal(s[1].signups, 2);
  assert.equal(s[1].label, "dez");
});

test("variação e topo do eixo", () => {
  assert.equal(pctChange(150, 100), 50);
  assert.equal(pctChange(10, 0), null);
  assert.equal(niceMax(137), 150);
  assert.equal(niceMax(0), 100);
});

test("pagamentos das escolas entram na receita do mês", () => {
  const s = monthlySeries([], [], ["2026-12"], [{ at: "2026-12-10T15:00:00Z", cents: 5940 }]);
  assert.equal(s[0].cents, 5940);
  assert.equal(s[0].payments, 1);
});
