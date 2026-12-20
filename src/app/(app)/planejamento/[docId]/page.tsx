import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { PageHeader } from "@/components/ui/PageHeader";
import { keysOf } from "@/lib/planning/template";
import type { PlanContent, TemplateInfo } from "@/lib/planning/types";
import { emailReady } from "@/lib/planning/email";
import { templateShape } from "@/services/planning-data";
import { DocEditor } from "@/components/planning/DocEditor";

export const metadata: Metadata = { title: "Planejamento" };

export default async function DocPage({ params }: { params: Promise<{ docId: string }> }) {
  const { docId } = await params;
  const supabase = await createClient();
  const { data: doc } = await supabase.from("plan_docs").select("id, title, status, sent_to, contents, template_id, routine_id").eq("id", docId).maybeSingle();
  if (!doc) notFound();
  const [{ data: tpl }, { data: routine }] = await Promise.all([
    supabase.from("plan_templates").select("name, info").eq("id", doc.template_id).maybeSingle(),
    doc.routine_id ? supabase.from("plan_routines").select("id, name, emails, whatsapp").eq("id", doc.routine_id).maybeSingle() : Promise.resolve({ data: null }),
  ]);
  const info = (tpl?.info ?? { fields: [], pages: [], ignored: [] }) as TemplateInfo;
  const shape = templateShape(info);
  const r = routine as { id: string; name: string; emails: string; whatsapp: string } | null;
  const contents = (doc.contents ?? []) as PlanContent[];

  return (
    <>
      <PageHeader
        eyebrow={r ? `Planejamento · ${r.name}` : "Planejamento"}
        title={doc.title as string}
        description={`${contents.length} ${contents.length === 1 ? "planejamento" : "planejamentos"} no modelo “${tpl?.name ?? ""}”. Confira, ajuste o que quiser e envie.`}
        actions={r ? <Link href={`/planejamento/rotina/${r.id}`} className="text-[14px] font-bold text-brand-700 hover:underline">← Voltar ao envio automático</Link> : undefined}
      />
      <DocEditor
        doc={{ id: doc.id as string, title: doc.title as string, status: doc.status as string, sentTo: (doc.sent_to as string) ?? null, contents }}
        keys={keysOf(info)}
        options={{ recursos: shape.recursos, avaliacao: shape.avaliacao }}
        defaultEmails={r?.emails ?? ""}
        whatsapp={r?.whatsapp ?? ""}
        emailReady={emailReady()}
      />
    </>
  );
}
