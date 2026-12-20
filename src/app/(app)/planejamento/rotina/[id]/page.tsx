import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { PageHeader } from "@/components/ui/PageHeader";
import { fmtDate, lessonsBetween } from "@/lib/planning/content";
import { upcoming } from "@/lib/planning/schedule";
import { withDefaults, type RoutineRow } from "@/services/planning-data";
import { RoutineForm } from "@/components/planning/RoutineForm";
import { RoutineSends } from "@/components/planning/RoutineSends";

export const metadata: Metadata = { title: "Envio automático" };

export default async function RotinaPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const supabase = await createClient();
  const { data } = await supabase.from("plan_routines").select("*").eq("id", id).maybeSingle();
  if (!data) notFound();
  const r = data as RoutineRow;
  const [{ data: tpls }, { data: schools }, { data: docs }] = await Promise.all([
    supabase.from("plan_templates").select("id, name, school_id").order("created_at", { ascending: false }),
    supabase.from("schools").select("id, name"),
    supabase.from("plan_docs").select("id, period_from, status, sent_at").eq("routine_id", id),
  ]);
  const names = new Map(((schools ?? []) as { id: string; name: string }[]).map((s) => [s.id, s.name]));
  const templates = ((tpls ?? []) as { id: string; name: string; school_id: string | null }[]).map((t) => ({ id: t.id, name: t.name, school: t.school_id ? (names.get(t.school_id) ?? "") : "" }));
  const docBy = new Map(((docs ?? []) as { id: string; period_from: string; status: string; sent_at: string | null }[]).map((d) => [d.period_from, d]));

  const sends = upcoming(r.next_send, r.interval_days, 8).map((p) => {
    const ls = lessonsBetween(r.lessons, p.from, p.to);
    const doc = docBy.get(p.from);
    return { ...p, days: ls.map((l) => fmtDate(l.date).slice(0, 5)), topics: ls.flatMap((l) => l.aulas.map((a) => a.titulo)).slice(0, 4), docId: doc?.id ?? null, status: doc?.status ?? null };
  });
  const past = ((docs ?? []) as { id: string; period_from: string; status: string; sent_at: string | null }[])
    .filter((d) => d.period_from < r.next_send)
    .sort((a, b) => b.period_from.localeCompare(a.period_from));

  return (
    <>
      <PageHeader
        eyebrow="Planejamento · envio automático"
        title={r.name}
        description={`Próximo envio em ${fmtDate(r.next_send)}, a cada ${r.interval_days} dias${r.emails ? `, para ${r.emails}` : ""}.`}
      />
      <RoutineSends routine={{ id: r.id, active: r.active, autoSend: r.auto_send, emails: r.emails, lastError: r.last_error }} sends={sends} past={past} />
      <h2 className="mb-3 mt-10 text-[17px] font-extrabold text-brand-900">Configurações</h2>
      <RoutineForm
        templates={templates}
        initial={{
          id: r.id,
          templateId: r.template_id,
          name: r.name,
          annualName: r.annual_name ?? "",
          defaults: withDefaults(r.defaults),
          lessons: r.lessons,
          groupMode: r.group_mode,
          firstSend: r.first_send,
          nextSend: r.next_send,
          intervalDays: r.interval_days,
          emails: r.emails,
          whatsapp: r.whatsapp,
          autoSend: r.auto_send,
          useAi: r.use_ai,
        }}
      />
    </>
  );
}
