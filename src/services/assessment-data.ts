import type { SupabaseClient } from "@supabase/supabase-js";
import type { Assessment, AssessmentQuestion, QuestionOption, QuestionType } from "@/lib/models/types";
import { inlineImageSources, isAllowedInlineSrc } from "@/lib/assessment/inline-images";

export interface AssessmentRow {
  id: string;
  class_id: string | null;
  title: string;
  subject: string | null;
  grade_level: string | null;
  teacher_name: string | null;
  school_name: string | null;
  school_logo_path: string | null;
  applied_on: string | null;
  instructions: string | null;
  template: Assessment["template"];
  max_score: number;
  annul_policy: Assessment["annul_policy"];
  status: string;
  classes: { name: string } | null;
  template_options?: { cover?: string } | null;
}

export interface QuestionRow {
  id: string;
  position: number;
  type: QuestionType;
  statement: string;
  options: QuestionOption[];
  correct_answers: string[];
  weight: number;
  annulled: boolean;
  table_data: { rows: string[][] } | null;
  image_path: string | null;
  section?: string | null;
}

export function toAssessment(row: AssessmentRow): Assessment {
  return {
    id: row.id,
    title: row.title,
    subject: row.subject,
    grade_level: row.grade_level,
    class_name: row.classes?.name ?? null,
    teacher_name: row.teacher_name,
    school_name: row.school_name,
    applied_on: row.applied_on,
    instructions: row.instructions,
    template: row.template,
    max_score: Number(row.max_score),
    annul_policy: row.annul_policy,
    term: (row as { term?: number | null }).term ?? null,
    versions: Math.max(1, Number((row as { versions?: number }).versions ?? 1) || 1),
    cover: row.template_options?.cover === "economica" ? "economica" : "completa",
  };
}

export function toQuestion(row: QuestionRow): AssessmentQuestion {
  return {
    id: row.id,
    position: row.position,
    type: row.type,
    statement: row.statement,
    options: row.options ?? [],
    // Questões antigas de verdadeiro/falso (V/F) passam a certo/errado (C/E).
    correct_answers:
      row.type === "true_false"
        ? (row.correct_answers ?? []).map((a) => (a === "V" ? "C" : a === "F" ? "E" : a))
        : (row.correct_answers ?? []),
    weight: Number(row.weight),
    annulled: row.annulled,
    table_data: row.table_data,
    image: null,
    image_path: row.image_path,
    section: row.section ?? null,
  };
}

/** Carrega a avaliação com a turma e as questões (o RLS garante que é do professor logado). */
export async function loadAssessment(supabase: SupabaseClient, id: string) {
  const { data: row } = await supabase
    .from("assessments")
    .select("*, classes(name)")
    .eq("id", id)
    .maybeSingle<AssessmentRow>();
  if (!row) return null;
  const { data: qs } = await supabase
    .from("assessment_questions")
    .select("*") // inclui "section" quando a migração 0011 já rodou
    .eq("assessment_id", id)
    .order("position");
  return {
    row,
    assessment: toAssessment(row),
    questions: ((qs ?? []) as QuestionRow[]).map(toQuestion),
  };
}

/** Baixa a logo da escola do Storage (bytes JPEG) para embutir no PDF/Word. */
export async function loadSchoolLogo(supabase: SupabaseClient, path: string | null | undefined): Promise<Uint8Array | null> {
  if (!path) return null;
  const { data } = await supabase.storage.from("school-logos").download(path);
  return data ? new Uint8Array(await data.arrayBuffer()) : null;
}

/** Link temporário para mostrar a logo no formulário. */
export async function schoolLogoUrl(supabase: SupabaseClient, path: string | null | undefined): Promise<string | null> {
  if (!path) return null;
  const { data } = await supabase.storage.from("school-logos").createSignedUrl(path, 60 * 60);
  return data?.signedUrl ?? null;
}

/** Escolas do professor com a logo pronta para mostrar (para o seletor do cabeçalho). */
export async function schoolOptions(supabase: SupabaseClient) {
  const { data, error } = await supabase.from("schools").select("id, name, logo_path").order("name");
  if (error || !data) return [];
  return Promise.all(
    (data as { id: string; name: string; logo_path: string | null }[]).map(async (s) => ({ ...s, logo_url: await schoolLogoUrl(supabase, s.logo_path) })),
  );
}

/** Alunos ativos da turma, na ordem de chamada. */
export async function loadStudents(supabase: SupabaseClient, classId: string | null) {
  if (!classId) return [] as { id: string; name: string; roll_number: number | null }[];
  const { data } = await supabase
    .from("students")
    .select("id, name, roll_number")
    .eq("class_id", classId)
    .eq("active", true)
    .order("roll_number", { ascending: true, nullsFirst: false })
    .order("name");
  return (data ?? []) as { id: string; name: string; roll_number: number | null }[];
}

/** Baixa as imagens das questões (para gerar PDF/Word). */
export async function attachQuestionImages(supabase: SupabaseClient, questions: AssessmentQuestion[]) {
  await Promise.all(
    questions.map(async (q) => {
      if (!q.image_path) return;
      const { data } = await supabase.storage.from("question-images").download(q.image_path);
      if (!data) return;
      const bytes = new Uint8Array(await data.arrayBuffer());
      q.image = { bytes, kind: bytes[0] === 0x89 ? "png" : "jpg" };
    }),
  );
  await attachInlineImages(questions);
  return questions;
}

// ---------- figuras do banco de questões ([[img:/banco/...]]) ----------
const inlineCache = new Map<string, Promise<Uint8Array | null>>();

async function siteOrigin(): Promise<string> {
  try {
    const { headers } = await import("next/headers");
    const h = await headers();
    const host = h.get("x-forwarded-host") ?? h.get("host");
    if (host) return `${h.get("x-forwarded-proto") ?? (host.startsWith("localhost") ? "http" : "https")}://${host}`;
  } catch {
    // fora de uma requisição (testes)
  }
  return process.env.NEXT_PUBLIC_SITE_URL ?? "https://deixa-que-eu-corrijo.vercel.app";
}

/** Fonte da prova: Carlito (mesmas medidas do Calibri), da pasta public/fonts. */
let examFontsCache: Promise<{ regular: Uint8Array; bold: Uint8Array; italic: Uint8Array } | null> | null = null;
export function loadExamFonts() {
  examFontsCache ??= (async () => {
    const [regular, bold, italic] = await Promise.all(
      ["Carlito-Regular.ttf", "Carlito-Bold.ttf", "Carlito-Italic.ttf"].map((f) => readInlineImage(`/fonts/${f}`)),
    );
    if (!regular || !bold || !italic) {
      examFontsCache = null; // tenta de novo na próxima prova
      return null;
    }
    return { regular, bold, italic };
  })().catch(() => {
    examFontsCache = null;
    return null;
  });
  return examFontsCache;
}

async function readInlineImage(src: string): Promise<Uint8Array | null> {
  // 1) arquivo da pasta public (quando existe no servidor)
  try {
    const { readFile } = await import("node:fs/promises");
    const { join } = await import("node:path");
    return new Uint8Array(await readFile(join(process.cwd(), "public", src)));
  } catch {
    // 2) pelo próprio site
  }
  try {
    const res = await fetch(`${await siteOrigin()}${src}`, { cache: "force-cache" });
    if (!res.ok) return null;
    return new Uint8Array(await res.arrayBuffer());
  } catch {
    return null;
  }
}

/** Baixa as figuras citadas no texto das questões (para o PDF e o Word). */
export async function attachInlineImages(questions: AssessmentQuestion[]) {
  await Promise.all(
    questions.map(async (q) => {
      const srcs = inlineImageSources(q).filter(isAllowedInlineSrc);
      if (!srcs.length) return;
      const inline: NonNullable<AssessmentQuestion["inline"]> = {};
      for (const src of srcs) {
        if (!inlineCache.has(src)) inlineCache.set(src, readInlineImage(src));
        const bytes = await inlineCache.get(src)!;
        if (!bytes) {
          inlineCache.delete(src);
          continue;
        }
        inline[src] = { bytes, kind: bytes[0] === 0x89 ? "png" : "jpg" };
      }
      q.inline = inline;
    }),
  );
  return questions;
}

/** Links temporários das imagens (para mostrar no editor). */
export async function questionImageUrls(supabase: SupabaseClient, questions: AssessmentQuestion[]) {
  const paths = questions.map((q) => q.image_path).filter((p): p is string => !!p);
  if (!paths.length) return {} as Record<string, string>;
  const { data } = await supabase.storage.from("question-images").createSignedUrls(paths, 60 * 60);
  const out: Record<string, string> = {};
  for (const d of data ?? []) if (d.path && d.signedUrl) out[d.path] = d.signedUrl;
  return out;
}
