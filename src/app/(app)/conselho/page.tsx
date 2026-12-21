import type { Metadata } from "next";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { classIdsOfCurrent } from "@/services/school-context";
import { loadClassResults } from "@/services/results-data";
import { Card, EmptyState, PageHeader } from "@/components/ui/PageHeader";
import { CouncilBoard, type CouncilStudent } from "@/components/council/CouncilBoard";
import { periodKey, type FlagPeriods } from "@/lib/council/flags";
import { schoolLogoUrl } from "@/services/assessment-data";
import { finalGrade } from "@/lib/activities/score";
import { controlScore, loadControls } from "@/services/activities-data";
import { termFromDate } from "@/lib/assessment/term";

export const metadata: Metadata = { title: "Conselho de Classe" };

export default async function ConselhoPage({ searchParams }: { searchParams: Promise<{ turma?: string; b?: string; ano?: string }> }) {
  const sp = await searchParams;
  const supabase = await createClient();
  const only = await classIdsOfCurrent(supabase);
  const { data: classRows } = await supabase.from("classes").select("id, name").order("name");
  const classes = ((classRows ?? []) as { id: string; name: string }[]).filter((c) => !only || only.includes(c.id));

  const today = new Date().toLocaleDateString("sv-SE", { timeZone: "America/Sao_Paulo" });
  const year = Number(sp.ano) || Number(today.slice(0, 4));
  const term = ["1", "2", "3", "4"].includes(sp.b ?? "") ? Number(sp.b) : (termFromDate(today) ?? 1);
  const classId = classes.find((c) => c.id === sp.turma)?.id ?? classes[0]?.id ?? null;
  const period = periodKey(year, term);

  const header = (
    <PageHeader
      title="Conselho de Classe"
      description="Tudo do aluno no bimestre num lugar só: as notas de todas as avaliações e do controle de atividades, a nota final, os registros (faltoso, destaque, E.E.A.A....) e a neurodivergência em destaque."
    />
  );
  if (!classId) {
    return (
      <>
        {header}
        <EmptyState title="Nenhuma turma ainda" text="Crie uma turma e lance as avaliações para montar o conselho." />
      </>
    );
  }

  const res = await loadClassResults(supabase, classId, null);
  const assessments = (res?.assessments ?? []).filter(
    (a) => a.term === term && (!a.applied_on || Number(a.applied_on.slice(0, 4)) === year),
  );

  // neurodivergência (coluna nova: sem a atualização 0022, fica vazia) e registros do bimestre
  const [neuroRes, obsRes, { controls }] = await Promise.all([
    supabase.from("students").select("id, neuro").eq("class_id", classId),
    supabase
      .from("student_observations")
      .select("student_id, flags, note, periods, situacao")
      .eq("period", period)
      .then((r) => (r.error && /situacao/.test(r.error.message) ? supabase.from("student_observations").select("student_id, flags, note, periods").eq("period", period) : r)),
    loadControls(supabase, classId, period),
  ]);
  // controles de atividades com pelo menos uma atividade lançada entram como nota
  const activeControls = controls.filter((c) => c.activities.length > 0);
  const neuro = new Map(((neuroRes.error ? [] : neuroRes.data) ?? []).map((s) => [s.id as string, (s.neuro as string | null) ?? null]));
  const obs = new Map(((obsRes.data ?? []) as { student_id: string; flags: string[]; note: string | null; periods?: FlagPeriods | null; situacao?: string | null }[]).map((o) => [o.student_id, o]));

  const students: CouncilStudent[] = (res?.students ?? []).map((s) => {
    const scores = [
      ...assessments.map((a) => (a.scores.has(s.id) ? { score: a.scores.get(s.id)!, max: a.max_score } : null)),
      ...activeControls.map((c) => {
        const v = controlScore(c, s.id);
        return v === null ? null : { score: v, max: c.points };
      }),
    ];
    return {
      id: s.id,
      name: s.name,
      roll: s.roll_number,
      inactive: !!s.inactive,
      inactiveReason: s.inactive_reason ?? null,
      neuro: neuro.get(s.id) ?? null,
      scores: scores.map((x) => x?.score ?? null),
      average: finalGrade(scores.filter((x): x is { score: number; max: number } => x !== null)),
      flags: obs.get(s.id)?.flags ?? [],
      note: obs.get(s.id)?.note ?? "",
      periods: obs.get(s.id)?.periods ?? {},
      situacao: (["aprovado", "retido"].includes(obs.get(s.id)?.situacao ?? "") ? obs.get(s.id)!.situacao : null) as CouncilStudent["situacao"],
    };
  });

  // escola da turma (nome e logo para o PDF do conselho final); sem escola cadastrada, usa a da última avaliação da turma
  const school = await (async () => {
    const { data: cls } = await supabase.from("classes").select("school_id").eq("id", classId).maybeSingle();
    let name: string | null = null;
    let logoPath: string | null = null;
    if (cls?.school_id) {
      const { data: sc } = await supabase.from("schools").select("name, logo_path").eq("id", cls.school_id).maybeSingle();
      name = (sc?.name as string | null) ?? null;
      logoPath = (sc?.logo_path as string | null) ?? null;
    }
    if (!logoPath || !name) {
      const { data: a } = await supabase
        .from("assessments")
        .select("school_name, school_logo_path")
        .eq("class_id", classId)
        .not("school_logo_path", "is", null)
        .order("created_at", { ascending: false })
        .limit(1)
        .maybeSingle();
      name ??= (a?.school_name as string | null) ?? null;
      logoPath ??= (a?.school_logo_path as string | null) ?? null;
    }
    return { name, logoUrl: await schoolLogoUrl(supabase, logoPath).catch(() => null) };
  })();

  const link = (q: Record<string, string | number>) => {
    const p = new URLSearchParams({ turma: classId, b: String(term), ano: String(year), ...Object.fromEntries(Object.entries(q).map(([k, v]) => [k, String(v)])) });
    return `/conselho?${p.toString()}`;
  };
  const chip = (on: boolean) => `rounded-full px-3 py-1.5 text-[13px] font-bold ${on ? "bg-brand-900 text-white" : "bg-white text-brand-900 ring-1 ring-line"}`;

  return (
    <>
      {header}
      <Card className="mb-5 space-y-3 p-4">
        <div className="flex flex-wrap gap-2">
          {classes.map((c) => (
            <Link key={c.id} href={link({ turma: c.id })} className={chip(c.id === classId)}>
              {c.name}
            </Link>
          ))}
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {[1, 2, 3, 4].map((t) => (
            <Link key={t} href={link({ b: t })} className={chip(t === term)}>
              {t}º bimestre
            </Link>
          ))}
          <span className="ml-1 flex items-center gap-1 text-[13px] font-semibold text-muted">
            <Link href={link({ ano: year - 1 })} className="rounded px-1.5 hover:bg-brand-50">
              ‹
            </Link>
            {year}
            <Link href={link({ ano: year + 1 })} className="rounded px-1.5 hover:bg-brand-50">
              ›
            </Link>
          </span>
        </div>
        {neuroRes.error && (
          <p className="rounded-lg bg-amber-50 px-3 py-2 text-[13px] text-amber-900">
            Para guardar a neurodivergência dos alunos, rode a atualização <b>0022_gestao_conselho_organizacao.sql</b> no Supabase.
          </p>
        )}
      </Card>

      <CouncilBoard
        key={`${classId}-${period}`}
        period={period}
        className={res?.className ?? ""}
        termLabel={`${term}º bimestre de ${year}`}
        assessments={[
          ...assessments.map((a) => ({ id: a.id, title: a.title, max: a.max_score, kind: "prova" as const })),
          ...activeControls.map((c) => ({ id: c.id, title: c.title, max: c.points, kind: "atividade" as const })),
        ]}
        students={students}
        schoolName={school.name}
        schoolLogoUrl={school.logoUrl}
      />
    </>
  );
}
