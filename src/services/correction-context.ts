/**
 * Tudo o que a tela da câmera precisa para corrigir os cartões de UMA avaliação:
 * desenho do cartão, gabarito, versões, alunos da turma, cartões impressos e notas já salvas.
 * Usado pela página da avaliação e pela leitura contínua (que descobre a avaliação pelo cartão).
 */
import type { SupabaseClient } from "@supabase/supabase-js";
import { sheetQuestionsFrom, type SheetQuestionSpec } from "@/lib/answer-sheet/layout";
import { keyFromQuestions } from "@/lib/correction/key";
import { versionOrders } from "@/lib/versions/versions";
import type { AnswerKeyItem } from "@/lib/grading/grading";
import type { AnnulPolicy } from "@/lib/models/types";
import { loadAssessment, loadStudents, schoolLogoUrl } from "./assessment-data";

export interface CorrectionContext {
  assessmentId: string;
  title: string;
  className: string;
  classId: string | null;
  maxScore: number;
  annulPolicy: AnnulPolicy;
  answerKey: AnswerKeyItem[];
  specs: SheetQuestionSpec[];
  versionOrders: number[][] | null;
  sheets: { sheet_number: number; student_id: string | null; version: number; layout_version: number }[];
  students: { id: string; name: string; roll_number: number | null }[];
  /** aluno → nota já salva */
  corrected: Record<string, number>;
  schoolLogoUrl: string | null;
}

export async function loadCorrectionContext(supabase: SupabaseClient, assessmentId: string): Promise<CorrectionContext | null> {
  const data = await loadAssessment(supabase, assessmentId);
  if (!data) return null;
  const { assessment, questions, row } = data;
  const [students, { data: sheets }, { data: subs }] = await Promise.all([
    loadStudents(supabase, row.class_id),
    supabase.from("answer_sheets").select("*").eq("assessment_id", assessmentId),
    supabase.from("submissions").select("student_id, score").eq("assessment_id", assessmentId),
  ]);
  const versions = assessment.versions ?? 1;
  return {
    assessmentId,
    title: assessment.title,
    className: assessment.class_name ?? "",
    classId: row.class_id,
    maxScore: assessment.max_score,
    annulPolicy: assessment.annul_policy,
    answerKey: keyFromQuestions(questions),
    specs: sheetQuestionsFrom(questions),
    versionOrders: versions > 1 ? versionOrders(questions, versions, assessmentId) : null,
    sheets: ((sheets ?? []) as { sheet_number: number; student_id: string | null; version?: number | null; layout_version?: number | null }[]).map((s) => ({
      sheet_number: s.sheet_number,
      student_id: s.student_id,
      version: s.version ?? 0,
      layout_version: s.layout_version ?? 1,
    })),
    students,
    corrected: Object.fromEntries(
      ((subs ?? []) as { student_id: string; score: number | null }[]).filter((s) => s.score !== null).map((s) => [s.student_id, Number(s.score)]),
    ),
    schoolLogoUrl: await schoolLogoUrl(supabase, row.school_logo_path),
  };
}

/** Avaliação dona de um cartão (pelo número impresso no código). */
export async function assessmentOfSheet(supabase: SupabaseClient, sheetNumber: number): Promise<string | null> {
  const { data } = await supabase.from("answer_sheets").select("assessment_id").eq("sheet_number", sheetNumber).maybeSingle();
  return (data?.assessment_id as string | undefined) ?? null;
}
