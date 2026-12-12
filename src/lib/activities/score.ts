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
 * Nota final do bimestre = SOMA de tudo que o aluno tirou (provas + controles de atividades).
 * Ex.: caderno 3/3 + comportamento 1/2 + prova 4/5 = 8. O que ele não fez conta zero.
 */
export function finalGrade(items: { score: number; max: number }[]): number | null {
  if (!items.length) return null;
  return Math.round(items.reduce((s, i) => s + i.score, 0) * 100) / 100;
}
