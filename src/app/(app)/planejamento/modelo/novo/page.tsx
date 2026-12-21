import type { Metadata } from "next";
import { createClient } from "@/lib/supabase/server";
import { BackLink } from "@/components/planning/BackLink";
import { PageHeader } from "@/components/ui/PageHeader";
import { currentSchool } from "@/services/school-context";
import { TemplateUpload } from "@/components/planning/TemplateUpload";

export const metadata: Metadata = { title: "Novo modelo de planejamento" };

export default async function NovoModeloPage() {
  const supabase = await createClient();
  const { schools, current } = await currentSchool(supabase);
  return (
    <>
      <BackLink href={"/planejamento"} label="Planejamento" />
      <PageHeader eyebrow="Planejamento" title="Modelo da escola" description="Suba o arquivo de planejamento da escola. O app encontra os campos e mostra como fica preenchido." />
      <TemplateUpload schools={schools.map((s) => ({ id: s.id, name: s.name }))} defaultSchool={current?.id ?? null} />
    </>
  );
}
