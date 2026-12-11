/**
 * Leitura do Controle de Atividades (servidor).
 *
 * Usa só tabelas que o banco já tem (nenhuma atualização no Supabase):
 *  - o controle ("Caderno", 2 pontos) é uma linha de `reports` com kind = "controle_atividades";
 *  - cada atividade é uma linha de `activities` com period = "ctrl:<id do controle>";
 *  - as marcações (+/−) ficam em `activity_deliveries`.
 */
import type { SupabaseClient } from "@supabase/supabase-js";
import { activityScore } from "@/lib/activities/score";

export const CONTROL_KIND = "controle_atividades";
export const ctrlPeriod = (controlId: string) => `ctrl:${controlId}`;

export interface ActivityRow {
  id: string;
  title: string;
  due_date: string | null;
  position: number;
}
export interface ControlData {
  id: string;
  title: string;
  points: number;
  activities: ActivityRow[];
  /** aluno → atividade → entregou? */
  deliveries: Record<string, Record<string, boolean>>;
}
export interface ControlParams {
  class_id: string;
  period: string;
  title: string;
  points: number;
}

/** Controles da turma no bimestre ("2026-4"). */
export async function loadControls(supabase: SupabaseClient, classId: string, period: string): Promise<{ controls: ControlData[]; missing: boolean }> {
  const { data: rows, error } = await supabase
    .from("reports")
    .select("id, params, created_at")
    .eq("kind", CONTROL_KIND)
    .eq("params->>class_id", classId)
    .eq("params->>period", period)
    .order("created_at");
  if (error) return { controls: [], missing: true };
  const ctrls = (rows ?? []) as { id: string; params: ControlParams }[];
  if (!ctrls.length) return { controls: [], missing: false };
  const { data: acts } = await supabase
    .from("activities")
    .select("id, title, due_date, period, created_at")
    .in("period", ctrls.map((c) => ctrlPeriod(c.id)))
    .order("created_at");
  const actList = (acts ?? []) as { id: string; title: string; due_date: string | null; period: string }[];
  const { data: dels } = actList.length
    ? await supabase.from("activity_deliveries").select("activity_id, student_id, delivered").in("activity_id", actList.map((a) => a.id))
    : { data: [] };
  return {
    missing: false,
    controls: ctrls.map((c) => {
      const mine = actList.filter((a) => a.period === ctrlPeriod(c.id));
      const set = new Set(mine.map((a) => a.id));
      const deliveries: ControlData["deliveries"] = {};
      for (const d of (dels ?? []) as { activity_id: string; student_id: string; delivered: boolean }[]) {
        if (set.has(d.activity_id)) (deliveries[d.student_id] ??= {})[d.activity_id] = d.delivered;
      }
      return {
        id: c.id,
        title: c.params.title,
        points: Number(c.params.points),
        activities: mine.map((a, i) => ({ id: a.id, title: a.title, due_date: a.due_date, position: i + 1 })),
        deliveries,
      };
    }),
  };
}

/** Nota de um aluno num controle (null se ainda não há atividade lançada). */
export function controlScore(c: ControlData, studentId: string): number | null {
  const d = c.deliveries[studentId] ?? {};
  return activityScore(c.points, c.activities.map((a) => d[a.id]));
}
