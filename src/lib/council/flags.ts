/** Registros do Conselho de Classe (os mesmos da planilha da escola). */
export interface CouncilFlag {
  id: string;
  label: string;
  /** bom = destaque; atencao = comportamento; apoio = atendimento/encaminhamento */
  tone: "bom" | "atencao" | "apoio";
  /** Tem período (de/até), como o atestado médico e a gestante. */
  dated?: boolean;
}

export const COUNCIL_FLAGS: CouncilFlag[] = [
  { id: "faltoso", label: "Faltoso", tone: "atencao" },
  { id: "nao_faz_atividades", label: "Não faz atividades", tone: "atencao" },
  { id: "conversa_excessiva", label: "Conversa excessiva", tone: "atencao" },
  { id: "mata_aula", label: "Mata aula", tone: "atencao" },
  { id: "destaque", label: "Destaque ou elogio", tone: "bom" },
  { id: "sala_recursos", label: "Sala de recursos", tone: "apoio" },
  { id: "atestado_medico", label: "Atestado médico", tone: "apoio", dated: true },
  { id: "gestante", label: "Gestante", tone: "apoio", dated: true },
];

export const FLAG_IDS = new Set(COUNCIL_FLAGS.map((f) => f.id));
export const DATED_FLAGS = new Set(COUNCIL_FLAGS.filter((f) => f.dated).map((f) => f.id));

/** Período de um registro (datas yyyy-mm-dd; uma delas pode faltar enquanto a pessoa preenche). */
export interface FlagPeriod {
  from?: string;
  to?: string;
}
export type FlagPeriods = Record<string, FlagPeriod>;

const ISO = /^\d{4}-\d{2}-\d{2}$/;

/** Guarda só os períodos dos registros com data que estão marcados; datas válidas, "até" nunca antes de "de". */
export function cleanPeriods(flags: string[], periods: FlagPeriods | null | undefined): FlagPeriods {
  const out: FlagPeriods = {};
  for (const id of flags) {
    if (!DATED_FLAGS.has(id)) continue;
    const p = periods?.[id];
    const from = p?.from && ISO.test(p.from) ? p.from : undefined;
    let to = p?.to && ISO.test(p.to) ? p.to : undefined;
    if (from && to && to < from) to = from;
    if (from || to) out[id] = { ...(from ? { from } : {}), ...(to ? { to } : {}) };
  }
  return out;
}

const br = (iso: string) => `${iso.slice(8, 10)}/${iso.slice(5, 7)}`;

/** "12/11 a 30/11", "desde 12/11", "até 30/11". */
export function periodLabel(p: FlagPeriod | undefined): string {
  if (!p || (!p.from && !p.to)) return "";
  if (p.from && p.to) return `${br(p.from)} a ${br(p.to)}`;
  return p.from ? `desde ${br(p.from)}` : `até ${br(p.to!)}`;
}

/** O período cobre hoje? */
export function periodActive(p: FlagPeriod | undefined, today: string): boolean {
  if (!p || (!p.from && !p.to)) return false;
  return (!p.from || p.from <= today) && (!p.to || today <= p.to);
}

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
