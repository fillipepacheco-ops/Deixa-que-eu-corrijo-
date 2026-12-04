import { test } from "node:test";
import assert from "node:assert/strict";
import { cleanPeriods, periodActive, periodLabel, COUNCIL_FLAGS } from "../src/lib/council/flags";

test("E.E.A.A. saiu e gestante entrou", () => {
  const ids = COUNCIL_FLAGS.map((f) => f.id);
  assert.ok(!ids.includes("eeaa") && !ids.includes("encam_eeaa"));
  assert.ok(ids.includes("gestante"));
});

test("período só fica no registro marcado e com datas válidas", () => {
  assert.deepEqual(
    cleanPeriods(["atestado_medico", "faltoso"], {
      atestado_medico: { from: "2026-11-23", to: "2026-11-01" },
      gestante: { from: "2026-10-01" },
      faltoso: { from: "2026-10-01" },
    }),
    { atestado_medico: { from: "2026-11-23", to: "2026-11-23" } },
  );
  assert.deepEqual(cleanPeriods(["gestante"], { gestante: { from: "lixo" } }), {});
});

test("texto e vigência do período", () => {
  assert.equal(periodLabel({ from: "2026-11-23", to: "2026-12-11" }), "23/11 a 11/12");
  assert.equal(periodLabel({ from: "2026-10-01" }), "desde 01/10");
  assert.equal(periodLabel({ to: "2026-12-11" }), "até 11/12");
  assert.equal(periodActive({ from: "2026-11-23", to: "2026-12-11" }, "2026-12-04"), true);
  assert.equal(periodActive({ from: "2026-11-23", to: "2026-12-01" }, "2026-12-04"), false);
});
