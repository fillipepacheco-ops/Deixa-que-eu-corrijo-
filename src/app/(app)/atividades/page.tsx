import type { Metadata } from "next";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { classIdsOfCurrent } from "@/services/school-context";
import { loadStudents } from "@/services/assessment-data";
import { loadControls } from "@/services/activities-data";
import { Card, EmptyState, PageHeader } from "@/components/ui/PageHeader";
import { ActivitiesBoard } from "@/components/activities/ActivitiesBoard";
import { periodKey } from "@/lib/council/flags";
import { termFromDate } from "@/lib/assessment/term";

export const metadata: Metadata = { title: "Controle de atividades" };

export default async function AtividadesPage({ searchParams }: { searchParams: Promise<{ turma?: string; b?: string; ano?: string }> }) {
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
      title="Controle de atividades"
      description="A lista de “+” e “−” sem papel: defina quanto vale (ex.: caderno = 2 pontos), lance as atividades e marque quem entregou. O app calcula a nota e manda para o Conselho de Classe."
    />
  );
  if (!classId) {
    return (
      <>
        {header}
        <EmptyState title="Nenhuma turma ainda" text="Crie uma turma para controlar as atividades." />
      </>
    );
  }

  const [students, { controls, missing }] = await Promise.all([loadStudents(supabase, classId), loadControls(supabase, classId, period)]);
  const link = (q: Record<string, string | number>) => {
    const p = new URLSearchParams({ turma: classId, b: String(term), ano: String(year), ...Object.fromEntries(Object.entries(q).map(([k, v]) => [k, String(v)])) });
    return `/atividades?${p.toString()}`;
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
      </Card>

      {missing ? (
        <EmptyState
          title="Falta uma atualização no banco de dados"
          text="Rode o arquivo supabase/migrations/0028_controle_atividades.sql no SQL Editor do Supabase e recarregue esta página."
        />
      ) : students.length === 0 ? (
        <EmptyState title="A turma não tem alunos" text="Cadastre os alunos da turma para marcar as entregas." />
      ) : (
        <ActivitiesBoard
          key={`${classId}-${period}`}
          classId={classId}
          period={period}
          termLabel={`${classes.find((c) => c.id === classId)?.name ?? ""} · ${term}º bimestre de ${year}`}
          students={students}
          controls={controls}
        />
      )}
    </>
  );
}
