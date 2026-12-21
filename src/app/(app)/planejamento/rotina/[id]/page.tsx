import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { BackLink } from "@/components/planning/BackLink";
import { PageHeader } from "@/components/ui/PageHeader";
import { fmtDate, lessonsBetween } from "@/lib/planning/content";
import { periodOf, addDays, todayBR } from "@/lib/planning/schedule";
import { loadPlanClasses, withDefaults, type RoutineRow } from "@/services/planning-data";
import { RoutineForm } from "@/components/planning/RoutineForm";
import { RoutinePeriods } from "@/components/planning/RoutinePeriods";

export const metadata: Metadata = { title: "Planejamento anual" };

export default async function RotinaPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const supabase = await createClient();
  const { data } = await supabase.from("plan_routines").select("*").eq("id", id).maybeSingle();
  if (!data) notFound();
  const r = data as RoutineRow;
  const [{ data: tpls }, { data: schools }, { data: docs }] = await Promise.all([
    supabase.from("plan_templates").select("id, name, school_id").order("created_at", { ascending: false }),
    supabase.from("schools").select("id, name"),
    supabase.from("plan_docs").select("id, period_from").eq("routine_id", id),
  ]);
  const names = new Map(((schools ?? []) as { id: string; name: string }[]).map((s) => [s.id, s.name]));
  const templates = ((tpls ?? []) as { id: string; name: string; school_id: string | null }[]).map((t) => ({ id: t.id, name: t.name, school: t.school_id ? (names.get(t.school_id) ?? "") : "" }));
  const docBy = new Map(((docs ?? []) as { id: string; period_from: string }[]).map((d) => [d.period_from, d.id]));

  // todos os períodos, do início até a última aula do anual
  const last = r.lessons.reduce((m, l) => (l.date > m ? l.date : m), r.first_send);
  const today = todayBR();
  const periods = [];
  for (let from = r.first_send, i = 0; from <= last && i < 60; from = addDays(from, r.interval_days), i++) {
    const p = periodOf(from, r.interval_days);
    const ls = lessonsBetween(r.lessons, p.from, p.to);
    periods.push({
      ...p,
      days: ls.map((l) => fmtDate(l.date).slice(0, 5)),
      topics: ls.flatMap((l) => l.aulas.map((a) => a.titulo)).slice(0, 4),
      docId: docBy.get(p.from) ?? null,
      current: today >= p.from && today <= p.to,
    });
  }

  return (
    <>
      <BackLink href={"/planejamento"} label="Planejamento" />
      <PageHeader
        eyebrow="Planejamento anual"
        title={r.name}
        description={`Dividido em períodos de ${r.interval_days} dias. Toque em “Montar planejamento” no período que precisar: o app preenche o modelo da escola e você baixa ou compartilha o PDF.`}
      />
      <RoutinePeriods routineId={r.id} periods={periods} />
      <h2 className="mb-3 mt-10 text-[17px] font-extrabold text-brand-900">Configurações</h2>
      <RoutineForm
        templates={templates}
        classes={await loadPlanClasses(supabase)}
        initial={{
          id: r.id,
          classId: r.class_id ?? null,
          templateId: r.template_id,
          name: r.name,
          annualName: r.annual_name ?? "",
          defaults: withDefaults(r.defaults),
          lessons: r.lessons,
          groupMode: r.group_mode,
          firstSend: r.first_send,
          intervalDays: r.interval_days,
          useAi: r.use_ai,
        }}
      />
    </>
  );
}
