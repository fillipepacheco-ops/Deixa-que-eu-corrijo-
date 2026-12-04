import { test } from "node:test";
import assert from "node:assert/strict";
import { fileTitle } from "@/lib/assessment/header";

test("nome do arquivo: turma + avaliação", () => {
  assert.equal(fileTitle("Avaliação de Recuperação - 2ºBimestre", "1ºK"), "1ºK - Avaliação de Recuperação - 2ºBimestre");
  assert.equal(fileTitle("1ºK Avaliação final", "1ºK"), "1ºK Avaliação final");
  assert.equal(fileTitle("Prova: frações/decimais", null, "Cartões"), "Prova frações decimais - Cartões");
  assert.equal(fileTitle("Simulado", "3º A", "Ana Souza"), "3º A - Simulado - Ana Souza");
});
