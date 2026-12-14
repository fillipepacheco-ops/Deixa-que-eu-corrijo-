import type { SupabaseClient } from "@supabase/supabase-js";

const SKIP = new Set(["id", "created_at", "updated_at", "owner_id"]);
const copyRow = (r: Record<string, unknown>) => Object.fromEntries(Object.entries(r).filter(([k]) => !SKIP.has(k)));

/**
 * Cópia de uma avaliação para outra turma (questões inclusas). Cada turma fica com
 * a sua cópia, com cartões e notas separados. Se a turma já tem uma cópia com o
 * mesmo título, devolve essa.
 */
export async function copyAssessmentToClass(
  supabase: SupabaseClient,
  assessmentId: string,
  classId: string,
  opts: { reuse?: boolean } = {},
): Promise<{ id: string; created: boolean } | { error: string }> {
  const { data: original } = await supabase.from("assessments").select("*").eq("id", assessmentId).maybeSingle();
  if (!original) return { error: "Avaliação não encontrada." };
  if (original.class_id === classId) return { id: assessmentId, created: false };
  const { data: turma } = await supabase.from("classes").select("id, name, subject, grade_level, school_id").eq("id", classId).maybeSingle();
  if (!turma) return { error: "Turma não encontrada." };

  if (opts.reuse) {
    const { data: same } = await supabase.from("assessments").select("id").eq("class_id", classId).eq("title", original.title).limit(1);
    if (same?.length) return { id: same[0].id as string, created: false };
  }
  // escola da turma de destino (nome e logo no cabeçalho)
  type School = { name?: string; logo_path?: string | null };
  const school: School | null = turma.school_id
    ? (((await supabase.from("schools").select("*").eq("id", turma.school_id).maybeSingle()).data as School | null) ?? null)
    : null;
  const { data: row, error } = await supabase
    .from("assessments")
    .insert({
      ...copyRow(original),
      class_id: turma.id,
      subject: original.subject ?? turma.subject,
      grade_level: original.grade_level ?? turma.grade_level,
      ...(school ? { school_name: school.name ?? original.school_name, school_logo_path: school.logo_path ?? original.school_logo_path } : {}),
      status: "draft",
    })
    .select("id")
    .single();
  if (error || !row) return { error: `Não foi possível copiar a prova para ${turma.name}. (${error?.message ?? "erro"})` };
  const { data: questions } = await supabase.from("assessment_questions").select("*").eq("assessment_id", assessmentId).order("position");
  if (questions?.length) {
    const { error: qErr } = await supabase
      .from("assessment_questions")
      .insert(questions.map((q) => ({ ...copyRow(q), assessment_id: row.id, question_id: q.question_id ?? null })));
    if (qErr) return { error: `A cópia para ${turma.name} foi criada, mas as questões não. (${qErr.message})` };
  }
  return { id: row.id as string, created: true };
}

/**
 * Deixa a cópia de outra turma igual à original (cabeçalho, questões e gabarito),
 * para a impressão de várias turmas sair sempre com a versão mais nova da prova.
 * Se a cópia já tem correções, não mexe (as notas ficariam erradas) e avisa.
 * Mantém a turma, a escola (nome e logo) e os cartões da cópia.
 */
export async function syncCopyFromOriginal(
  supabase: SupabaseClient,
  originalId: string,
  copyId: string,
): Promise<{ synced: boolean; locked: boolean; versionsChanged: boolean } | { error: string }> {
  if (originalId === copyId) return { synced: false, locked: false, versionsChanged: false };
  const [{ data: original }, { data: copy }, { count }] = await Promise.all([
    supabase.from("assessments").select("*").eq("id", originalId).maybeSingle(),
    supabase.from("assessments").select("*").eq("id", copyId).maybeSingle(),
    supabase.from("submissions").select("id", { count: "exact", head: true }).eq("assessment_id", copyId),
  ]);
  if (!original || !copy) return { error: "Avaliação não encontrada." };
  if ((count ?? 0) > 0) return { synced: false, locked: true, versionsChanged: false };

  const KEEP = new Set([...SKIP, "class_id", "school_name", "school_logo_path", "status"]);
  // matéria e série vazias na original: fica o que a turma da cópia tem
  const header = Object.fromEntries(
    Object.entries(original).filter(([k, v]) => !KEEP.has(k) && !((k === "subject" || k === "grade_level") && (v === null || v === ""))),
  );
  const { error: hErr } = await supabase.from("assessments").update(header).eq("id", copyId);
  if (hErr) return { error: `Não foi possível atualizar a cópia. (${hErr.message})` };

  const { data: questions } = await supabase.from("assessment_questions").select("*").eq("assessment_id", originalId).order("position");
  const { error: dErr } = await supabase.from("assessment_questions").delete().eq("assessment_id", copyId);
  if (dErr) return { error: `Não foi possível atualizar as questões da cópia. (${dErr.message})` };
  if (questions?.length) {
    const { error: qErr } = await supabase
      .from("assessment_questions")
      .insert(questions.map((q) => ({ ...copyRow(q), assessment_id: copyId, question_id: q.question_id ?? null })));
    if (qErr) return { error: `Não foi possível atualizar as questões da cópia. (${qErr.message})` };
  }
  return { synced: true, locked: false, versionsChanged: (original.versions ?? 1) !== (copy.versions ?? 1) };
}
