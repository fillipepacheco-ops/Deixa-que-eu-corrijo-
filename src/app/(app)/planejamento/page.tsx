import type { Metadata } from "next";
import Link from "next/link";
import { CalendarRange, FilePlus2, FileText, Plus, Upload } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { Card, EmptyState, PageHeader } from "@/components/ui/PageHeader";
import { buttonClass } from "@/components/ui/button";
import { SwipeRow } from "@/components/ui/SwipeRow";
import { fmtDate } from "@/lib/planning/content";
import { loadPlanClasses, missingTable } from "@/services/planning-data";
import { deleteDoc, deleteRoutine, deleteTemplate } from "@/services/planning";
import { DeleteButton } from "@/components/planning/DeleteButton";

export const metadata: Metadata = { title: "Planejamento" };

type Routine = { id: string; name: string; first_send: string; interval_days: number; annual_name: string | null; class_id: string | null };
type Doc = { id: string; title: string; updated_at: string; class_id: string | null; routine_id: string | null };

export default async function PlanejamentoPage({ searchParams }: { searchParams: Promise<{ turma?: string }> }) {
  const sp = await searchParams;
  const supabase = await createClient();
  const [tpls, routines, docs, schools, classes] = await Promise.all([
    supabase.from("plan_templates").select("id, name, school_id, created_at").order("created_at", { ascending: false }),
    supabase.from("plan_routines").select("id, name, first_send, interval_days, annual_name, class_id").order("created_at"),
    supabase.from("plan_docs").select("id, title, updated_at, class_id, routine_id").order("updated_at", { ascending: false }).limit(60),
    supabase.from("schools").select("id, name"),
    loadPlanClasses(supabase),
  ]);

  const header = (
    <PageHeader
      title="Planejamento"
      description="Suba o modelo da sua escola, escreva só os conteúdos (ou use o seu planejamento anual) e o app preenche o resto. Depois é só baixar ou compartilhar o PDF."
      actions={
        <>
          <Link href="/planejamento/novo" className={buttonClass("secondary")}>
            <FilePlus2 className="h-4 w-4" /> Planejamento avulso
          </Link>
          <Link href="/planejamento/rotina/nova" className={buttonClass()}>
            <CalendarRange className="h-4 w-4" /> Planejamento anual
          </Link>
        </>
      }
    />
  );

  if (missingTable(tpls.error?.message) || missingTable(routines.error?.message)) {
    return (
      <>
        {header}
        <EmptyState title="Estamos ativando o Planejamento" text="A aba está quase pronta: falta só a atualização do banco de dados. Volte em alguns minutos." />
      </>
    );
  }

  const templates = (tpls.data ?? []) as { id: string; name: string; school_id: string | null }[];
  const schoolName = new Map(((schools.data ?? []) as { id: string; name: string }[]).map((s) => [s.id, s.name]));
  const allRoutines = (routines.data ?? []) as Routine[];
  const allDocs = (docs.data ?? []) as Doc[];
  const className = new Map(classes.map((c) => [c.id, c.name]));
  const routineClass = new Map(allRoutines.map((r) => [r.id, r.class_id]));
  const docClass = (d: Doc) => d.class_id ?? (d.routine_id ? (routineClass.get(d.routine_id) ?? null) : null);

  // filtro por turma (?turma=<id> | "sem" = sem turma)
  const turma = sp.turma ?? "";
  const match = (cid: string | null) => !turma || (turma === "sem" ? !cid : cid === turma);
  const rts = allRoutines.filter((r) => match(r.class_id));
  const ds = allDocs.filter((d) => match(docClass(d))).slice(0, 25);
  const used = new Set([...allRoutines.map((r) => r.class_id), ...allDocs.map(docClass)]);
  const chipClasses = classes.filter((c) => used.has(c.id));
  const hasNone = used.has(null);
  const chip = (on: boolean) => `rounded-full px-3 py-1.5 text-[13px] font-bold ${on ? "bg-brand-900 text-white" : "bg-white text-brand-900 ring-1 ring-line"}`;

  return (
    <>
      {header}

      {chipClasses.length > 0 && (
        <div className="mb-6 flex flex-wrap gap-2">
          <Link href="/planejamento" className={chip(!turma)}>
            Todas as turmas
          </Link>
          {chipClasses.map((c) => (
            <Link key={c.id} href={`/planejamento?turma=${c.id}`} className={chip(turma === c.id)}>
              {c.name}
            </Link>
          ))}
          {hasNone && (
            <Link href="/planejamento?turma=sem" className={chip(turma === "sem")}>
              Sem turma
            </Link>
          )}
        </div>
      )}

      <h2 className="mb-3 text-[17px] font-extrabold text-brand-900">1. Modelos da escola</h2>
      {templates.length === 0 ? (
        <EmptyState
          title="Comece pelo modelo da escola"
          text="Envie o arquivo de planejamento que a sua escola usa (PDF, com a logo). O app encontra os campos sozinho: professor, data, tema, objetivos, habilidades, recursos…"
          action={
            <Link href="/planejamento/modelo/novo" className={buttonClass()}>
              <Upload className="h-4 w-4" /> Subir modelo
            </Link>
          }
        />
      ) : (
        <div className="mb-2 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {templates.map((t) => (
            <Card key={t.id} className="overflow-hidden">
              <SwipeRow
                actions={[
                  {
                    label: "Apagar",
                    icon: "delete",
                    tone: "danger",
                    run: deleteTemplate.bind(null, t.id),
                    confirm: `Apagar o modelo "${t.name}"? Os planejamentos feitos com ele também serão apagados.`,
                  },
                ]}
              >
                <div className="flex items-center gap-3 p-4">
                  <FileText className="h-8 w-8 shrink-0 text-brand-700" />
                  <div className="min-w-0 flex-1">
                    <p className="truncate font-bold text-brand-900">{t.name}</p>
                    <p className="truncate text-[13px] text-muted">{t.school_id ? schoolName.get(t.school_id) : "Sem escola"}</p>
                  </div>
                  <DeleteButton kind="template" id={t.id} />
                </div>
              </SwipeRow>
            </Card>
          ))}
          <Link href="/planejamento/modelo/novo" className="flex items-center justify-center gap-2 rounded-xl border border-dashed border-brand-200 p-4 text-[14px] font-bold text-brand-700 hover:bg-brand-50">
            <Plus className="h-4 w-4" /> Outro modelo
          </Link>
        </div>
      )}

      <h2 className="mb-3 mt-8 text-[17px] font-extrabold text-brand-900">2. Planejamento anual</h2>
      {rts.length === 0 ? (
        <EmptyState
          title={turma ? "Nenhum planejamento anual nesta turma" : "Já tem o planejamento anual?"}
          text="Suba o arquivo uma vez para cada turma. O app divide em períodos (ex.: de 15 em 15 dias) e monta cada ficha no modelo da escola quando você precisar."
          action={
            <Link href="/planejamento/rotina/nova" className={buttonClass()}>
              <CalendarRange className="h-4 w-4" /> Subir planejamento anual
            </Link>
          }
        />
      ) : (
        <div className="grid gap-3 sm:grid-cols-2">
          {rts.map((r) => (
            <Card key={r.id} className="overflow-hidden">
              <SwipeRow
                actions={[
                  {
                    label: "Apagar",
                    icon: "delete",
                    tone: "danger",
                    run: deleteRoutine.bind(null, r.id),
                    confirm: `Apagar "${r.name}"? As fichas quinzenais dele também serão apagadas.`,
                  },
                ]}
              >
                <Link href={`/planejamento/rotina/${r.id}`} className="block p-4 hover:bg-brand-50/40">
                  <div className="flex items-start justify-between gap-2">
                    <p className="font-bold text-brand-900">{r.name}</p>
                    {r.class_id && className.get(r.class_id) && (
                      <span className="shrink-0 rounded-full bg-brand-100 px-2 py-0.5 text-[12px] font-bold text-brand-900">{className.get(r.class_id)}</span>
                    )}
                  </div>
                  <p className="mt-1 text-[14px] text-muted">
                    Desde {fmtDate(r.first_send)} · períodos de {r.interval_days} dias
                  </p>
                  {r.annual_name && <p className="truncate text-[13px] text-muted">{r.annual_name}</p>}
                </Link>
              </SwipeRow>
            </Card>
          ))}
        </div>
      )}

      <h2 className="mb-3 mt-8 text-[17px] font-extrabold text-brand-900">3. Planejamentos</h2>
      {ds.length === 0 ? (
        <p className="text-[14px] text-muted">Os planejamentos que você montar aparecem aqui.</p>
      ) : (
        <>
          <Card className="divide-y divide-line overflow-hidden">
            {ds.map((d) => {
              const cid = docClass(d);
              return (
                <SwipeRow
                  key={d.id}
                  actions={[{ label: "Apagar", icon: "delete", tone: "danger", run: deleteDoc.bind(null, d.id), confirm: `Apagar "${d.title}"?` }]}
                >
                  <Link href={`/planejamento/${d.id}`} className="flex items-center gap-3 px-4 py-3 hover:bg-brand-50/50">
                    <FileText className="h-4 w-4 shrink-0 text-brand-700" />
                    <span className="min-w-0 flex-1 truncate font-semibold text-brand-900">{d.title}</span>
                    {cid && className.get(cid) && <span className="shrink-0 rounded-full bg-brand-100 px-2 py-0.5 text-[12px] font-bold text-brand-900">{className.get(cid)}</span>}
                    <span className="shrink-0 text-[12px] text-muted">{new Date(d.updated_at).toLocaleDateString("pt-BR")}</span>
                  </Link>
                </SwipeRow>
              );
            })}
          </Card>
          <p className="mt-2 text-[12px] text-muted">Dica: deslize um item para a esquerda para apagar.</p>
        </>
      )}
    </>
  );
}
