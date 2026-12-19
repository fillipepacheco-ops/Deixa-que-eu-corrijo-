import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { splitInline, inlineImageSources, stripInline, isAllowedInlineSrc } from "@/lib/assessment/inline-images";
import { tidyText } from "@/lib/assessment/tidy-text";
import { ENEM_QUESTIONS, bankQuestionRow, filterBank, numberLabel, tagCounts } from "@/lib/banco/enem";

test("separa texto e figuras", () => {
  const s = splitInline("Veja a figura\n[[img:/banco/enem/2025/q101-1.png|62.5]]\nResponda.");
  assert.deepEqual(s.map((x) => x.t), ["text", "img", "text"]);
  assert.equal((s[1] as { wmm: number }).wmm, 62.5);
  assert.equal(stripInline("a [[img:/banco/x.png|3]] b", ""), "a b");
  assert.ok(isAllowedInlineSrc("/banco/enem/2025/q101-1.png"));
  assert.ok(!isAllowedInlineSrc("https://evil.com/x.png"));
});

test("tidyText não junta nem altera a marcação de figura", () => {
  const t = tidyText("Uma linha bem comprida que não termina com ponto final de jeito nenhum\n[[img:/banco/enem/2025/q101-1.png|62.5]]\nx² + 1");
  assert.ok(t.includes("\n[[img:/banco/enem/2025/q101-1.png|62.5]]\n"));
  assert.ok(t.endsWith("x^{2} + 1"));
});

test("banco do ENEM: 1850 questões completas (2017–2026), com gabarito e classificação", () => {
  assert.equal(ENEM_QUESTIONS.length, 1850);
  assert.equal(new Set(ENEM_QUESTIONS.map((q) => q.id)).size, 1850);
  for (const q of ENEM_QUESTIONS) {
    assert.equal(q.op.filter((o) => o.trim()).length, 5, q.id);
    assert.ok(q.st.trim(), q.id);
    assert.ok(q.nul ? q.ans === null : /^[A-E]$/.test(q.ans ?? ""), q.id);
    assert.ok(q.tags.length >= 1, q.id);
    for (const src of inlineImageSources({ statement: q.st, options: q.op.map((text) => ({ text })) })) assert.ok(isAllowedInlineSrc(src), src);
  }
  assert.equal(ENEM_QUESTIONS.filter((q) => q.nul).length, 11);
  assert.equal(ENEM_QUESTIONS.filter((q) => q.y === 2026).length, 185);
});

test("questão vai para a avaliação com origem e ano no enunciado", () => {
  const q = ENEM_QUESTIONS.find((x) => x.id === "enem-2025-091")!;
  const row = bankQuestionRow(q);
  assert.ok(row.statement.startsWith("(ENEM 2025) "));
  assert.equal(row.options.length, 5);
  assert.deepEqual(row.correct_answers, ["C"]);
  const fig = ENEM_QUESTIONS.find((x) => x.st.startsWith("[[img:"))!;
  assert.ok(bankQuestionRow(fig).statement.startsWith(`(ENEM ${fig.y})\n[[img:`));
});

test("filtros: subtópico, ano e busca sem acento", () => {
  const soma = filterBank(ENEM_QUESTIONS, { d: "Matemática", t: "Sequências" });
  assert.ok(soma.length > 0);
  assert.ok(filterBank(ENEM_QUESTIONS, { ano: 2025 }).every((q) => q.y === 2025));
  assert.ok(filterBank(ENEM_QUESTIONS, { q: "fotossintese" }).length > 0);
  const c = tagCounts(ENEM_QUESTIONS);
  assert.ok(c["Matemática"] >= 405);
});

test("busca pelo número e ano da questão", () => {
  const one = filterBank(ENEM_QUESTIONS, { q: "2025 101" });
  assert.deepEqual(one.map((q) => q.id), ["enem-2025-101"]);
  assert.deepEqual(filterBank(ENEM_QUESTIONS, { q: "questão 150 de 2019" }).map((q) => q.id), ["enem-2019-150"]);
  assert.deepEqual(filterBank(ENEM_QUESTIONS, { q: "ENEM 2022 q95" }).map((q) => q.id), ["enem-2022-095"]);
  assert.deepEqual(filterBank(ENEM_QUESTIONS, { q: "101/2025" }).map((q) => q.id), ["enem-2025-101"]);
  assert.equal(filterBank(ENEM_QUESTIONS, { q: "135" }).length, 10);
  assert.ok(filterBank(ENEM_QUESTIONS, { q: "2024" }).every((q) => q.y === 2024));
});

test("1º dia: Linguagens (inglês/espanhol) e Humanas", () => {
  assert.equal(ENEM_QUESTIONS.filter((q) => q.n <= 90).length, 950);
  assert.deepEqual(filterBank(ENEM_QUESTIONS, { q: "2025 1" }).map((q) => q.id), ["enem-2025-001i", "enem-2025-001e"]);
  assert.deepEqual(filterBank(ENEM_QUESTIONS, { q: "2024 3 espanhol" }).map((q) => q.id), ["enem-2024-003e"]);
  assert.deepEqual(filterBank(ENEM_QUESTIONS, { q: "2023 2i" }).map((q) => q.id), ["enem-2023-002i"]);
  const h = ENEM_QUESTIONS.find((q) => q.id === "enem-2025-046")!;
  assert.equal(h.area, "Ciências Humanas e suas Tecnologias");
  assert.equal(h.ans, "C");
  assert.ok(bankQuestionRow(h).statement.startsWith("(ENEM 2025)"));
  assert.equal(numberLabel(ENEM_QUESTIONS.find((q) => q.id === "enem-2025-001i")!), "Questão 1 (Inglês)");
  assert.ok(filterBank(ENEM_QUESTIONS, { d: "História" }).length > 100);
});

test("busca em linguagem natural", async () => {
  const { searchHint, parseQuery } = await import("@/lib/banco/enem");
  assert.deepEqual(parseQuery("questão dos times de futebol de 2025"), { ano: 2025, words: ["time", "futebol"] });
  // a dos times de futebol é de 2026: com 2026 ela vem; com 2025, aparece o aviso apontando 2026
  assert.ok(filterBank(ENEM_QUESTIONS, { q: "questão dos times de futebol de 2026" }).some((q) => q.id === "enem-2026-153"));
  const h = searchHint(ENEM_QUESTIONS, { q: "questão dos times de futebol de 2025" });
  assert.ok(h && h.anos.includes(2026));
  const in2025 = filterBank(ENEM_QUESTIONS, { q: "questão dos times de futebol de 2025" });
  assert.ok(in2025.length > 0 && in2025.every((q) => q.y === 2025));
  assert.ok(in2025.some((q) => q.id === "enem-2025-180")); // campeonato de futebol
  // plural/singular e acento
  assert.ok(filterBank(ENEM_QUESTIONS, { q: "campeonatos de futebol" }).some((q) => q.id === "enem-2025-180"));
  assert.ok(filterBank(ENEM_QUESTIONS, { q: "teorema de pitagoras" }).length > 0);
});

test("PAS 1: itens com texto-base, tipos e gabarito", async () => {
  const { PAS_QUESTIONS, BANK_QUESTIONS, contextText, contextItems, answerLabel } = await import("@/lib/banco/enem");
  assert.ok(PAS_QUESTIONS.length >= 890);
  const { PAS2_QUESTIONS } = await import("@/lib/banco/enem");
  assert.equal(BANK_QUESTIONS.length, ENEM_QUESTIONS.length + PAS_QUESTIONS.length + PAS2_QUESTIONS.length + 880 + 1570 + 486 + 320 + 448);
  assert.equal(new Set(BANK_QUESTIONS.map((q) => q.id)).size, BANK_QUESTIONS.length);
  for (const q of PAS_QUESTIONS) {
    assert.ok(q.st.trim() || q.op.length, q.id);
    if (q.type === "multiple_choice") assert.equal(q.op.filter((o) => o.trim()).length, 4, q.id);
    if (q.type === "true_false" && q.ans) assert.ok(q.ans === "C" || q.ans === "E", q.id);
    if (q.type === "numeric" && q.ans) assert.ok(/^\d{1,3}$/.test(q.ans), q.id);
    for (const src of inlineImageSources({ statement: contextText(q) + q.st, options: q.op.map((text) => ({ text })) })) assert.ok(isAllowedInlineSrc(src), src);
  }
  // 2025, itens 27 a 30: o mesmo texto (busto de Nefertiti) ligado aos quatro
  const it = PAS_QUESTIONS.find((q) => q.id === "pas1-2025-028")!;
  assert.deepEqual(contextItems(it).map((q) => q.n), [27, 28, 29, 30]);
  assert.match(contextText(it), /Nefertiti/);
  const row = bankQuestionRow(it);
  assert.equal(row.type, "true_false");
  assert.ok(row.statement.startsWith("(PAS 1 – 2025)"));
  assert.match(row.statement, /Nefertiti[\s\S]*alcalinoterroso/);
  assert.deepEqual(row.correct_answers, ["C"]);
  const b = PAS_QUESTIONS.find((q) => q.id === "pas1-2025-048")!;
  assert.equal(b.type, "numeric");
  assert.equal(bankQuestionRow(b).correct_answers[0], "625");
  const c = PAS_QUESTIONS.find((q) => q.id === "pas1-2025-020")!;
  assert.equal(c.type, "multiple_choice");
  assert.equal(bankQuestionRow(c).options.length, 4);
  assert.equal(answerLabel(PAS_QUESTIONS.find((q) => q.id === "pas1-2025-062")!), "Item discursivo (tipo D): sem gabarito objetivo.");
  // busca: "pas 2025 31" e palavras do texto-base
  assert.deepEqual(filterBank(BANK_QUESTIONS, { q: "pas 1 2025 31" }).map((q) => q.id), ["pas1-2025-031"]);
  assert.deepEqual(filterBank(BANK_QUESTIONS, { q: "pas 2025 31" }).map((q) => q.id).sort(), ["pas1-2025-031", "pas2-2025-031", "pas3-2025-031"]);
  assert.ok(filterBank(BANK_QUESTIONS, { q: "Nefertiti", fonte: "pas1" }).some((q) => q.id === "pas1-2025-029"));
  assert.ok(filterBank(BANK_QUESTIONS, { fonte: "pas1" }).every((q) => q.src === "pas1"));
  assert.ok(filterBank(BANK_QUESTIONS, { fonte: "enem" }).every((q) => !q.src));
});

test("PAS 2: itens com texto-base, tipos, gabarito e figuras", async () => {
  const { PAS2_QUESTIONS, BANK_QUESTIONS, contextText, contextItems, answerLabel, sourceLabel } = await import("@/lib/banco/enem");
  assert.equal(PAS2_QUESTIONS.length, 1000);
  assert.deepEqual([...new Set(PAS2_QUESTIONS.map((q) => q.y))].sort(), [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]);
  for (const q of PAS2_QUESTIONS) {
    assert.equal(q.src, "pas2");
    assert.ok(q.st.trim() || q.op.length, q.id);
    assert.ok(q.tags.length, q.id);
    assert.doesNotMatch(q.st + q.op.join(" ") + contextText(q), /\(cid:|[\uf000-\uf8ff]/, q.id);
    if (q.type === "multiple_choice") assert.equal(q.op.filter((o) => o.trim()).length, 4, q.id);
    if (q.type === "true_false" && !q.nul) assert.ok(q.ans === "C" || q.ans === "E", q.id);
    if (q.type === "numeric" && !q.nul) assert.ok(/^\d{1,3}$/.test(q.ans ?? ""), q.id);
    for (const src of inlineImageSources({ statement: contextText(q) + q.st, options: q.op.map((text) => ({ text })) })) {
      assert.ok(isAllowedInlineSrc(src), src);
      assert.ok(src.startsWith("/banco/pas2/"), src);
    }
  }
  const it = PAS2_QUESTIONS.find((q) => q.id === "pas2-2025-028")!;
  assert.deepEqual(contextItems(it).map((q) => q.n), [23, 24, 25, 26, 27, 28]);
  assert.match(contextText(it), /A canção do africano/);
  assert.equal(sourceLabel(it), "PAS 2 – 2025");
  assert.ok(bankQuestionRow(it).statement.startsWith("(PAS 2 – 2025)"));
  assert.equal(answerLabel(PAS2_QUESTIONS.find((q) => q.id === "pas2-2025-077")!), "Item discursivo (tipo D): sem gabarito objetivo.");
  assert.equal(PAS2_QUESTIONS.find((q) => q.id === "pas2-2025-096")!.ans, "B");
  // busca
  assert.deepEqual(filterBank(BANK_QUESTIONS, { q: "pas 2 2025 96" }).map((q) => q.id), ["pas2-2025-096"]);
  assert.ok(filterBank(BANK_QUESTIONS, { q: "Baudelaire", fonte: "pas2" }).some((q) => q.id === "pas2-2025-096"));
  assert.ok(filterBank(BANK_QUESTIONS, { fonte: "pas2" }).every((q) => q.src === "pas2"));
});

test("PAS 3: itens com texto-base, tipos, gabarito e figuras", async () => {
  const { PAS3_QUESTIONS, BANK_QUESTIONS, contextText, contextItems, sourceLabel } = await import("@/lib/banco/enem");
  assert.equal(PAS3_QUESTIONS.length, 880);
  assert.deepEqual([...new Set(PAS3_QUESTIONS.map((q) => q.y))].sort(), [2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]);
  for (const q of PAS3_QUESTIONS) {
    assert.equal(q.src, "pas3");
    assert.ok(q.st.trim() || q.op.length, q.id);
    assert.ok(q.tags.length, q.id);
    assert.doesNotMatch(q.st + q.op.join(" ") + contextText(q), /\(cid:|[\uf000-\uf8ff]|FIM ITEM|\d{6}_\d{2}N\d{6}/, q.id);
    if (q.type === "multiple_choice") assert.equal(q.op.filter((o) => o.trim()).length, 4, q.id);
    if (q.type === "true_false" && !q.nul) assert.ok(q.ans === "C" || q.ans === "E", q.id);
    if (q.type === "numeric" && !q.nul) assert.ok(/^\d{1,3}$/.test(q.ans ?? ""), q.id);
    for (const src of inlineImageSources({ statement: contextText(q) + q.st, options: q.op.map((text) => ({ text })) })) {
      assert.ok(isAllowedInlineSrc(src), src);
      assert.ok(src.startsWith("/banco/pas3/"), src);
    }
  }
  const it = PAS3_QUESTIONS.find((q) => q.id === "pas3-2018-023")!;
  assert.match(contextText(it), /Psicologia de um vencido/);
  assert.ok(contextItems(it).length >= 10);
  assert.equal(sourceLabel(it), "PAS 3 – 2018");
  // 2018: o texto-base do item 11 não leva a questão de inglês que vem antes
  assert.doesNotMatch(contextText(PAS3_QUESTIONS.find((q) => q.id === "pas3-2018-011")!), /cartoon/);
  // 2020: gabarito definitivo do Cebraspe
  assert.equal(PAS3_QUESTIONS.find((q) => q.id === "pas3-2020-097")!.ans, "B");
  assert.equal(PAS3_QUESTIONS.find((q) => q.id === "pas3-2020-011")!.ans, "E");
  // busca
  assert.deepEqual(filterBank(BANK_QUESTIONS, { q: "pas 3 2020 97" }).map((q) => q.id), ["pas3-2020-097"]);
  assert.ok(filterBank(BANK_QUESTIONS, { q: "Quebranto", fonte: "pas3" }).length >= 3);
  assert.ok(filterBank(BANK_QUESTIONS, { fonte: "pas3" }).every((q) => q.src === "pas3"));
});

test("Vestibular UnB: Conhecimentos II e III, itens do Cebraspe com texto-base e gabarito", async () => {
  const { UNB_QUESTIONS, BANK_QUESTIONS, contextText, contextItems, sourceLabel, numberLabel, isPas } = await import("@/lib/banco/enem");
  assert.equal(UNB_QUESTIONS.length, 1570);
  assert.deepEqual([...new Set(UNB_QUESTIONS.map((q) => q.y))].sort(), [2019, 2022, 2023, 2024, 2025, 2026]);
  for (const q of UNB_QUESTIONS) {
    assert.equal(q.src, "unb");
    assert.ok(q.cad === 2 || q.cad === 3, q.id);
    assert.ok(isPas(q), q.id);
    assert.ok(q.st.trim() || q.op.length, q.id);
    assert.ok(q.tags.length, q.id);
    assert.doesNotMatch(q.st + q.op.join(" ") + contextText(q), /\(cid:|[\uf000-\uf8ff]|FIM ITEM|\d{6}_\d{2}N\d{4,6}|PROVA DE CON|HECIMENTOS/, q.id);
    if (q.type === "multiple_choice") assert.equal(q.op.filter((o) => o.trim()).length, 4, q.id);
    if (q.type === "true_false" && !q.nul) assert.ok(q.ans === "C" || q.ans === "E", q.id);
    if (q.type === "numeric" && !q.nul) assert.ok(/^\d{1,3}$/.test(q.ans ?? ""), q.id);
    for (const src of inlineImageSources({ statement: contextText(q) + q.st, options: q.op.map((text) => ({ text })) })) {
      assert.ok(isAllowedInlineSrc(src), src);
      assert.ok(src.startsWith("/banco/unb/"), src);
    }
  }
  // cadernos II (120 itens) e III (150 itens) de cada ano
  for (const y of [2019, 2022, 2023, 2024, 2025]) {
    assert.equal(UNB_QUESTIONS.filter((q) => q.y === y && q.cad === 2).length, 120, String(y));
    assert.equal(UNB_QUESTIONS.filter((q) => q.y === y && q.cad === 3).length, 150, String(y));
  }
  // 2026: Conhecimentos II do item 21 ao 120 e Conhecimentos III do 1 ao 120
  assert.equal(UNB_QUESTIONS.filter((q) => q.y === 2026 && q.cad === 2).length, 100);
  assert.equal(UNB_QUESTIONS.filter((q) => q.y === 2026 && q.cad === 3).length, 120);
  assert.equal(UNB_QUESTIONS.find((q) => q.id === "unb-2026-3-037")!.ans, "315");
  assert.equal(UNB_QUESTIONS.find((q) => q.id === "unb-2026-2-077")!.type, "essay");
  const it = UNB_QUESTIONS.find((q) => q.id === "unb-2019-2-044")!;
  assert.match(contextText(it), /Leito de folhas verdes/);
  assert.ok(contextItems(it).length >= 9);
  assert.equal(sourceLabel(it), "Vestibular UnB 2019 – Conhecimentos II");
  assert.equal(numberLabel(it), "Item 44 (tipo A)");
  assert.ok(bankQuestionRow(it).statement.startsWith("(Vestibular UnB 2019 – Conhecimentos II)"));
  // gabarito definitivo (Conhecimentos III de 2025: item 37 numérico, 40 com figuras nas opções)
  assert.equal(UNB_QUESTIONS.find((q) => q.id === "unb-2025-3-037")!.ans, "300");
  assert.equal(UNB_QUESTIONS.find((q) => q.id === "unb-2025-3-040")!.ans, "B");
  assert.equal(UNB_QUESTIONS.find((q) => q.id === "unb-2023-2-083")!.ans, "32");
  // busca
  assert.ok(filterBank(BANK_QUESTIONS, { fonte: "unb" }).every((q) => q.src === "unb"));
  assert.equal(filterBank(BANK_QUESTIONS, { fonte: "unb" }).length, 1570);
  assert.ok(filterBank(BANK_QUESTIONS, { q: "vestibular unb Gonçalves Dias" }).some((q) => q.id === "unb-2019-2-051"));
  assert.ok(filterBank(BANK_QUESTIONS, { fonte: "pas" }).every((q) => q.src?.startsWith("pas")));
  // filtro por tipo de item (A, B, C, D)
  const tipoB = filterBank(BANK_QUESTIONS, { fonte: "unb", tipo: "B" });
  assert.ok(tipoB.length > 0 && tipoB.every((q) => q.type === "numeric"));
  assert.equal(filterBank(BANK_QUESTIONS, { fonte: "unb", tipo: "D" }).length, 14);
  assert.ok(filterBank(BANK_QUESTIONS, { fonte: "pas2", tipo: "C" }).every((q) => q.src === "pas2" && q.type === "multiple_choice"));
  assert.equal(filterBank(BANK_QUESTIONS, { fonte: "enem", tipo: "A" }).length, 0);
});

test("texto-base compartilhado vai uma vez só para a prova", async () => {
  const { planBankRows, BANK_QUESTIONS } = await import("@/lib/banco/enem");
  const by = (id: string) => BANK_QUESTIONS.find((q) => q.id === id)!;
  // PAS 2025, itens 29, 27 e 28 (mesmo texto) + uma do ENEM no meio, a partir da questão 5
  const rows = planBankRows([by("pas1-2025-029"), by("enem-2025-101"), by("pas1-2025-027"), by("pas1-2025-028")], 5);
  assert.equal(rows.length, 4);
  assert.match(rows[0].statement, /^\(PAS 1 – 2025\)\nTexto para as questões 5 a 7\n[\s\S]*Nefertiti/);
  assert.match(rows[1].statement, /^\(PAS 1 – 2025 · use o texto da questão 5\) /);
  assert.doesNotMatch(rows[1].statement, /Nefertiti/);
  assert.match(rows[2].statement, /use o texto da questão 5/);
  assert.match(rows[3].statement, /^\(ENEM 2025\)/);
  // item sozinho: texto inteiro, sem título
  const one = planBankRows([by("pas1-2025-031")], 1);
  assert.doesNotMatch(one[0].statement, /Texto para as questões/);
  assert.ok(one[0].statement.length > by("pas1-2025-031").st.length + 100);
  // a prova já tem o texto (envio anterior): os novos apontam para a questão que o traz
  const again = planBankRows([by("pas1-2025-030")], 9, [{ position: 5, statement: rows[0].statement }]);
  assert.match(again[0].statement, /use o texto da questão 5/);
  // ENEM 2025, questões 6 a 10 (crônica): texto uma vez
  const en = planBankRows([by("enem-2025-006"), by("enem-2025-007")], 1);
  assert.match(en[0].statement, /Texto para as questões 1 a 2\nDe próprio punho/);
  assert.doesNotMatch(en[1].statement, /De próprio punho/);
});

test("PAS 1 de 2026: 90 itens, gabarito oficial e textos-base", async () => {
  const { PAS_QUESTIONS, TAXONOMY, contextText } = await import("@/lib/banco/enem");
  const l = PAS_QUESTIONS.filter((q) => q.y === 2026);
  assert.deepEqual(l.map((q) => q.n), Array.from({ length: 90 }, (_, i) => i + 11));
  const by = (n: number) => l.find((q) => q.n === n)!;
  assert.deepEqual([by(38).type, by(38).ans, by(82).ans, by(24).type], ["numeric", "35", "360", "essay"]);
  assert.equal([51, 71, 75, 76, 78, 89].map((n) => by(n).ans).join(""), "DAABBD");
  for (const q of l) {
    assert.ok(contextText(q).length > 60, q.id);
    assert.ok(q.tags.every(([d, t, s]) => TAXONOMY.find((x) => x.d === d)?.topics.find((x) => x.t === t)?.subs.includes(s)), q.id);
    assert.equal(q.op.length, q.type === "multiple_choice" ? 4 : 0);
    for (const m of (contextText(q) + q.st).matchAll(/\[\[img:([^|\]]+)/g)) assert.ok(existsSync("public" + m[1]), m[1]);
  }
});
