import type { Metadata } from "next";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { BackLink } from "@/components/planning/BackLink";
import { PageHeader } from "@/components/ui/PageHeader";
import { buttonClass } from "@/components/ui/button";
import { loadPlanClasses, withDefaults } from "@/services/planning-data";
import type { SetupDefaults } from "@/lib/planning/content";
import { SingleDocForm } from "@/components/planning/SingleDocForm";

export const metadata: Metadata = { title: "Novo planejamento" };

export default async function NovoPlanejamentoPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  const [{ data: tpls }, { data: routines }, { data: schools }, { data: profile }] = await Promise.all([
    supabase.from("plan_templates").select("id, name, school_id").order("created_at", { ascending: false }),
    supabase.from("plan_routines").select("template_id, defaults").order("updated_at", { ascending: false }),
    supabase.from("schools").select("id, name"),
    user ? supabase.from("profiles").select("full_name").eq("id", user.id).maybeSingle() : Promise.resolve({ data: null }),
  ]);
  const names = new Map(((schools ?? []) as { id: string; name: string }[]).map((s) => [s.id, s.name]));
  const rs = (routines ?? []) as { template_id: string; defaults: SetupDefaults }[];
  const templates = ((tpls ?? []) as { id: string; name: string; school_id: string | null }[]).map((t) => {
    const fromRoutine = rs.find((r) => r.template_id === t.id)?.defaults ?? rs[0]?.defaults;
    const d = withDefaults(fromRoutine);
    return {
      id: t.id,
      name: t.name,
      defaults: { ...d, professor: d.professor || ((profile as { full_name?: string } | null)?.full_name ?? ""), escola: t.school_id ? (names.get(t.school_id) ?? d.escola) : d.escola },
    };
  });
  return (
    <>
      <BackLink href={"/planejamento"} label="Planejamento" />
      <PageHeader eyebrow="Planejamento" title="Planejamento avulso" description="Escreva só o tema e os conteúdos da aula. O app preenche o modelo da escola com o resto e você envia." />
      {templates.length === 0 ? (
        <Link href="/planejamento/modelo/novo" className={buttonClass()}>
          Primeiro, subir o modelo da escola
        </Link>
      ) : (
        <SingleDocForm templates={templates} classes={await loadPlanClasses(supabase)} />
      )}
    </>
  );
}
