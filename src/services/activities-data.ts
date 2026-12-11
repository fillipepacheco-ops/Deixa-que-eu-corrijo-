/** Leitura do Controle de Atividades (servidor). */
import type { SupabaseClient } from "@supabase/supabase-js";
import { activityScore } from "@/lib/activities/score";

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

/** Controles da turma no bimestre. `missing` = o banco ainda não tem a atualização 0028. */
export async function loadControls(supabase: SupabaseClient, classId: string, period: string): Promise<{ controls: ControlData[]; missing: boolean }> {
  const { data: ctrls, error } = await supabase
    .from("activity_controls")
    .select("id, title, points, created_at")
    .eq("class_id", classId)
    .eq("period", period)
    .order("created_at");
  if (error) return { controls: [], missing: true };
  const ids = (ctrls ?? []).map((c) => c.id as string);
  if (!ids.length) return { controls: [], missing: false };
  const { data: acts } = await supabase
    .from("activities")
    .select("id, title, due_date, position, control_id")
    .in("control_id", ids)
    .order("position")
    .order("created_at");
  const actIds = (acts ?? []).map((a) => a.id as string);
  const { data: dels } = actIds.length
    ? await supabase.from("activity_deliveries").select("activity_id, student_id, delivered").in("activity_id", actIds)
    : { data: [] as { activity_id: string; student_id: string; delivered: boolean }[] };
  return {
    missing: false,
    controls: (ctrls ?? []).map((c) => {
      const mine = (acts ?? []).filter((a) => a.control_id === c.id) as (ActivityRow & { control_id: string })[];
      const set = new Set(mine.map((a) => a.id));
      const deliveries: ControlData["deliveries"] = {};
      for (const d of (dels ?? []) as { activity_id: string; student_id: string; delivered: boolean }[]) {
        if (!set.has(d.activity_id)) continue;
        (deliveries[d.student_id] ??= {})[d.activity_id] = d.delivered;
      }
      return {
        id: c.id as string,
        title: c.title as string,
        points: Number(c.points),
        activities: mine.map(({ id, title, due_date, position }) => ({ id, title, due_date, position })),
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
