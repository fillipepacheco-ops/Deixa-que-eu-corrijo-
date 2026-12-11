/**
 * CONTROLE DE ATIVIDADES — cálculo da nota.
 * O professor define quanto o controle vale (ex.: caderno = 2 pontos) e cada atividade
 * vale a mesma fração: nota = pontos × entregues ÷ total de atividades.
 * Sem marcação conta como não entregue (é a "lista de + e −" do papel).
 */
export type Delivery = boolean | null | undefined; // true = entregou (+), false = não (−), vazio = não marcado

export function activityScore(points: number, deliveries: Delivery[], total = deliveries.length): number | null {
  if (!total || !(points >= 0)) return null;
  const done = deliveries.filter((d) => d === true).length;
  return Math.round(((points * done) / total) * 100) / 100;
}

/** Quanto vale cada atividade (para mostrar ao professor). */
export const valuePerActivity = (points: number, total: number) => (total ? Math.round((points / total) * 100) / 100 : points);

/**
 * Nota final do bimestre (0–10) a partir de tudo que tem nota: provas e controles de atividades.
 * Soma os pontos obtidos e divide pelo total possível — quem lança 5 + 3 + 2 pontos vê a soma
 * na escala de 10; quem lança provas valendo 10 vê a média delas.
 */
export function finalGrade(items: { score: number; max: number }[]): number | null {
  const ok = items.filter((i) => i.max > 0);
  if (!ok.length) return null;
  const got = ok.reduce((s, i) => s + i.score, 0);
  const max = ok.reduce((s, i) => s + i.max, 0);
  return Math.round((got / max) * 10 * 100) / 100;
}
