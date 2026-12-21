import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { BackLink } from "@/components/planning/BackLink";
import { PageHeader } from "@/components/ui/PageHeader";
import { keysOf } from "@/lib/planning/template";
import type { PlanContent, TemplateInfo } from "@/lib/planning/types";
import { templateShape } from "@/services/planning-data";
import { DocEditor } from "@/components/planning/DocEditor";

export const metadata: Metadata = { title: "Planejamento" };

export default async function DocPage({ params }: { params: Promise<{ docId: string }> }) {
  const { docId } = await params;
  const supabase = await createClient();
  const { data: doc } = await supabase.from("plan_docs").select("id, title, contents, template_id, routine_id, period_from").eq("id", docId).maybeSingle();
  if (!doc) notFound();
  const [{ data: tpl }, { data: routine }] = await Promise.all([
    supabase.from("plan_templates").select("name, info").eq("id", doc.template_id).maybeSingle(),
    doc.routine_id ? supabase.from("plan_routines").select("id, name").eq("id", doc.routine_id).maybeSingle() : Promise.resolve({ data: null }),
  ]);
  const info = (tpl?.info ?? { fields: [], pages: [], ignored: [] }) as TemplateInfo;
  const shape = templateShape(info);
  const r = routine as { id: string; name: string } | null;
  const contents = (doc.contents ?? []) as PlanContent[];

  return (
    <>
      <BackLink href={r ? `/planejamento/rotina/${r.id}` : "/planejamento"} label={r ? r.name : "Planejamento"} />
      <PageHeader
        eyebrow={r ? `Planejamento · ${r.name}` : "Planejamento"}
        title={doc.title as string}
        description={`${contents.length} ${contents.length === 1 ? "planejamento" : "planejamentos"} no modelo “${tpl?.name ?? ""}”. Confira, ajuste o que quiser e exporte.`}
      />
      <DocEditor
        doc={{ id: doc.id as string, title: doc.title as string, contents, routineId: (doc.routine_id as string) ?? null, periodFrom: (doc.period_from as string) ?? null }}
        keys={keysOf(info)}
        options={{ recursos: shape.recursos, avaliacao: shape.avaliacao }}
      />
    </>
  );
}
