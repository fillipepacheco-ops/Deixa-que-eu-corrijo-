/** Registros do Conselho de Classe (os mesmos da planilha da escola). */
export interface CouncilFlag {
  id: string;
  label: string;
  /** bom = destaque; atencao = comportamento; apoio = atendimento/encaminhamento */
  tone: "bom" | "atencao" | "apoio";
}

export const COUNCIL_FLAGS: CouncilFlag[] = [
  { id: "faltoso", label: "Faltoso", tone: "atencao" },
  { id: "nao_faz_atividades", label: "Não faz atividades", tone: "atencao" },
  { id: "conversa_excessiva", label: "Conversa excessiva", tone: "atencao" },
  { id: "mata_aula", label: "Mata aula", tone: "atencao" },
  { id: "destaque", label: "Destaque ou elogio", tone: "bom" },
  { id: "sala_recursos", label: "Sala de recursos", tone: "apoio" },
  { id: "eeaa", label: "E.E.A.A.", tone: "apoio" },
  { id: "encam_eeaa", label: "Encam. E.E.A.A.", tone: "apoio" },
  { id: "atestado_medico", label: "Atestado médico", tone: "apoio" },
];

export const FLAG_IDS = new Set(COUNCIL_FLAGS.map((f) => f.id));

/** Sugestões rápidas para a neurodivergência (o professor pode escrever outra). */
export const NEURO_SUGGESTIONS = ["TEA", "TDAH", "Dislexia", "Discalculia", "TOD", "Deficiência intelectual", "Altas habilidades"];

/** Chave do bimestre no banco: "2026-2". */
export const periodKey = (year: number, term: number) => `${year}-${term}`;

/** Média de 0 a 10 das notas do bimestre (cada prova convertida para 10). */
export function termAverage(scores: { score: number; max: number }[]): number | null {
  const ok = scores.filter((s) => s.max > 0);
  if (!ok.length) return null;
  return ok.reduce((sum, s) => sum + (s.score / s.max) * 10, 0) / ok.length;
}
