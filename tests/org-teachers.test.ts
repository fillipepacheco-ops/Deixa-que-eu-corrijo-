import { test } from "node:test";
import assert from "node:assert/strict";
import { parseTeacherLine } from "../src/lib/org/teachers";

test("lê nome; e-mail; WhatsApp em qualquer ordem", () => {
  assert.deepEqual(parseTeacherLine("Ana Souza; ana@escola.com; (61) 99999-1234"), { full_name: "Ana Souza", email: "ana@escola.com", phone: "(61) 99999-1234" });
  assert.deepEqual(parseTeacherLine("61999991234, Carlos Lima, Carlos@Escola.com"), { full_name: "Carlos Lima", email: "carlos@escola.com", phone: "61999991234" });
});

test("exige os três campos", () => {
  assert.equal(parseTeacherLine("Ana Souza; ana@escola.com"), null);
  assert.equal(parseTeacherLine("ana@escola.com; 61999991234"), null);
  assert.equal(parseTeacherLine("Ana; 61999991234"), null);
});
