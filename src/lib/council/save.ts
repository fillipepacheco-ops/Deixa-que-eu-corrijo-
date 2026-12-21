"use client";

import { createClient } from "@/lib/supabase/client";
import { FLAG_IDS, cleanPeriods, type FlagPeriods } from "@/lib/council/flags";

/**
 * Salvamento rápido do Conselho: vai direto do navegador para o banco (uma chamada só,
 * sem passar pelo servidor do app nem recarregar a página). A segurança é a mesma:
 * o banco só deixa cada professor mexer nos próprios alunos.
 */
let client: ReturnType<typeof createClient> | null = null;
const db = () => (client ??= createClient());

// toques seguidos no mesmo aluno saem em ordem (o último toque é o que fica)
const queues = new Map<string, Promise<unknown>>();
function inOrder<T>(key: string, run: () => Promise<T>): Promise<T> {
  const next = (queues.get(key) ?? Promise.resolve()).catch(() => null).then(run);
  queues.set(key, next);
  void next.finally(() => queues.get(key) === next && queues.delete(key));
  return next;
}

type Result = { ok: true } | { error: string };
const fail = (msg: string): Result => ({
  error: /JWT|auth|session/i.test(msg) ? "Sua sessão expirou. Recarregue a página." : /fetch|network/i.test(msg) ? "Sem internet. Tente de novo." : msg,
});
const okPeriod = (p: string) => /^\d{4}-[1-4]$/.test(p);

export function saveRecord(studentId: string, period: string, flags: string[], note: string, periods?: FlagPeriods): Promise<Result> {
  if (!okPeriod(period)) return Promise.resolve({ error: "Bimestre inválido." });
  const clean = [...new Set(flags.filter((f) => FLAG_IDS.has(f)))];
  const row = { student_id: studentId, period, flags: clean, note: note.trim().slice(0, 2000) || null, periods: cleanPeriods(clean, periods) };
  return inOrder(`${studentId}:${period}`, async () => {
    const { error } = await db().from("student_observations").upsert(row, { onConflict: "student_id,period" });
    return error ? fail(error.message) : { ok: true as const };
  });
}

export function saveFinalStatus(studentIds: string[], period: string, situacao: "aprovado" | "retido" | null): Promise<Result> {
  if (!okPeriod(period)) return Promise.resolve({ error: "Bimestre inválido." });
  const ids = [...new Set(studentIds)].slice(0, 200);
  if (!ids.length) return Promise.resolve({ ok: true });
  const situacao_at = situacao ? new Date().toISOString() : null;
  const rows = ids.map((student_id) => ({ student_id, period, situacao, situacao_at }));
  // só as colunas da situação: marcações e observação do aluno ficam como estão
  return inOrder(ids.length === 1 ? `${ids[0]}:${period}:sit` : `lote:${period}`, async () => {
    const { error } = await db().from("student_observations").upsert(rows, { onConflict: "student_id,period" });
    return error ? fail(error.message) : { ok: true as const };
  });
}

export function saveNeuroFast(studentId: string, neuro: string): Promise<Result> {
  const value = neuro.trim().slice(0, 200) || null;
  return inOrder(`neuro:${studentId}`, async () => {
    const { error } = await db().from("students").update({ neuro: value }).eq("id", studentId);
    return error ? fail(error.message) : { ok: true as const };
  });
}
