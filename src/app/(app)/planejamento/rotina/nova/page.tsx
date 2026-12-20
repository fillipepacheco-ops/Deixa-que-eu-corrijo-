import type { Metadata } from "next";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { PageHeader } from "@/components/ui/PageHeader";
import { buttonClass } from "@/components/ui/button";
import { RoutineForm } from "@/components/planning/RoutineForm";

export const metadata: Metadata = { title: "Planejamento anual" };

export default async function NovaRotinaPage() {
  const supabase = await createClient();
  const [{ data: tpls }, { data: schools }] = await Promise.all([
    supabase.from("plan_templates").select("id, name, school_id").order("created_at", { ascending: false }),
    supabase.from("schools").select("id, name"),
  ]);
  const names = new Map(((schools ?? []) as { id: string; name: string }[]).map((s) => [s.id, s.name]));
  const templates = ((tpls ?? []) as { id: string; name: string; school_id: string | null }[]).map((t) => ({ id: t.id, name: t.name, school: t.school_id ? (names.get(t.school_id) ?? "") : "" }));
  return (
    <>
      <PageHeader
        eyebrow="Planejamento"
        title="Planejamento anual"
        description="Suba o planejamento anual uma vez. O app divide em períodos (ex.: de 15 em 15 dias) e, quando você precisar, monta os planejamentos das aulas no modelo da escola."
      />
      {templates.length === 0 ? (
        <Link href="/planejamento/modelo/novo" className={buttonClass()}>
          Primeiro, subir o modelo da escola
        </Link>
      ) : (
        <RoutineForm templates={templates} />
      )}
    </>
  );
}
