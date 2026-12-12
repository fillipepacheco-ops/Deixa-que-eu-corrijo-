import { test } from "node:test";
import assert from "node:assert/strict";
import { activityScore, finalGrade, valuePerActivity } from "../src/lib/activities/score";

test("caderno de 2 pontos com 7 atividades", () => {
  const d = [true, true, false, true, null, true, true]; // 5 de 7
  assert.equal(activityScore(2, d), 1.43);
  assert.equal(activityScore(2, [true, true, true, true, true, true, true]), 2);
  assert.equal(activityScore(2, []), null);
  assert.equal(valuePerActivity(2, 7), 0.29);
});

test("nota final é a soma dos pontos", () => {
  assert.equal(finalGrade([{ score: 3, max: 3 }, { score: 1, max: 2 }]), 4);
  assert.equal(finalGrade([{ score: 2, max: 4 }]), 2);
  assert.equal(finalGrade([{ score: 4, max: 5 }, { score: 2.5, max: 3 }, { score: 1.43, max: 2 }]), 7.93);
  assert.equal(finalGrade([]), null);
});
