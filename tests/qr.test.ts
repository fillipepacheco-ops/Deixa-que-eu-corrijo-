import { test } from "node:test";
import assert from "node:assert/strict";
import { qrMatrix } from "@/lib/qr";

test("QR Code do telão: tamanho e padrões de posição", () => {
  const m = qrMatrix("https://deixaqueeucorrijo.com.br/jogar?pin=482913");
  assert.equal(m.length, 33); // versão 4
  for (const [x, y] of [[0, 0], [m.length - 7, 0], [0, m.length - 7]]) {
    for (let i = 0; i < 7; i++) {
      assert.ok(m[y][x + i] && m[y + 6][x + i] && m[y + i][x] && m[y + i][x + 6]);
      assert.ok(m[y + 3][x + 3]);
    }
  }
  assert.throws(() => qrMatrix("x".repeat(400)));
});
