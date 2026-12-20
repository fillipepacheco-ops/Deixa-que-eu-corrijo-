import type { Metadata } from "next";
import Link from "next/link";
import { CalendarClock, FilePlus2, FileText, Plus, Send, Upload } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { Card, EmptyState, PageHeader } from "@/components/ui/PageHeader";
import { buttonClass } from "@/components/ui/button";
import { fmtDate } from "@/lib/planning/content";

import { missingTable } from "@/services/planning-data";
import { DeleteButton } from "@/components/planning/DeleteButton";

export const metadata: Metadata = { title: "Planejamento" };

export default async function PlanejamentoPage() {
  const supabase = await createClient();
  const [tpls, routines, docs, schools] = await Promise.all([
    supabase.from("plan_templates").select("id, name, school_id, created_at").order("created_at", { ascending: false }),
    supabase.from("plan_routines").select("id, name, next_send, interval_days, emails, auto_send, active, last_error, template_id").order("created_at"),
    supabase.from("plan_docs").select("id, title, status, sent_at, sent_to, period_from, routine_id").order("updated_at", { ascending: false }).limit(20),
    supabase.from("schools").select("id, name"),
  ]);

  const header = (
    <PageHeader
      title="Planejamento"
      description="Suba o modelo da sua escola, escreva só os conteúdos (ou use o seu planejamento anual) e o app preenche o resto e envia por e-mail ou WhatsApp."
      actions={
        <>
          <Link href="/planejamento/novo" className={buttonClass("secondary")}>
            <FilePlus2 className="h-4 w-4" /> Planejamento avulso
          </Link>
          <Link href="/planejamento/rotina/nova" className={buttonClass()}>
            <CalendarClock className="h-4 w-4" /> Envio automático
          </Link>
        </>
      }
    />
  );

  if (missingTable(tpls.error?.message)) {
    return (
      <>
        {header}
        <EmptyState title="Estamos ativando o Planejamento" text="A aba está quase pronta: falta só a atualização do banco de dados. Volte em alguns minutos." />
      </>
    );
  }

  const templates = (tpls.data ?? []) as { id: string; name: string; school_id: string | null }[];
  const schoolName = new Map(((schools.data ?? []) as { id: string; name: string }[]).map((s) => [s.id, s.name]));
  const rts = (routines.data ?? []) as { id: string; name: string; next_send: string; interval_days: number; emails: string; auto_send: boolean; active: boolean; last_error: string | null }[];
  const ds = (docs.data ?? []) as { id: string; title: string; status: string; sent_at: string | null; sent_to: string | null }[];

  return (
    <>
      {header}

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
            <Card key={t.id} className="flex items-center gap-3 p-4">
              <FileText className="h-8 w-8 shrink-0 text-brand-700" />
              <div className="min-w-0 flex-1">
                <p className="truncate font-bold text-brand-900">{t.name}</p>
                <p className="truncate text-[13px] text-muted">{t.school_id ? schoolName.get(t.school_id) : "Sem escola"}</p>
              </div>
              <DeleteButton kind="template" id={t.id} />
            </Card>
          ))}
          <Link href="/planejamento/modelo/novo" className="flex items-center justify-center gap-2 rounded-xl border border-dashed border-brand-200 p-4 text-[14px] font-bold text-brand-700 hover:bg-brand-50">
            <Plus className="h-4 w-4" /> Outro modelo
          </Link>
        </div>
      )}

      <h2 className="mb-3 mt-8 text-[17px] font-extrabold text-brand-900">2. Envio automático</h2>
      {rts.length === 0 ? (
        <EmptyState
          title="Nenhum envio automático"
          text="Já tem o planejamento anual? Suba o arquivo, escolha a data do primeiro envio e de quantos em quantos dias. O app monta cada planejamento no modelo da escola e envia sozinho."
          action={
            <Link href="/planejamento/rotina/nova" className={buttonClass()}>
              <CalendarClock className="h-4 w-4" /> Criar envio automático
            </Link>
          }
        />
      ) : (
        <div className="grid gap-3 sm:grid-cols-2">
          {rts.map((r) => (
            <Link key={r.id} href={`/planejamento/rotina/${r.id}`} className="block">
              <Card className="p-4 transition hover:border-brand-200 hover:bg-brand-50/40">
                <div className="flex items-start justify-between gap-2">
                  <p className="font-bold text-brand-900">{r.name}</p>
                  <span className={`rounded-full px-2 py-0.5 text-[12px] font-bold ${r.active && r.auto_send ? "bg-brand-100 text-brand-900" : "bg-gray-100 text-gray-600"}`}>
                    {r.active ? (r.auto_send ? "Automático" : "Manual") : "Pausado"}
                  </span>
                </div>
                <p className="mt-1 text-[14px] text-muted">
                  Próximo envio: <b className="text-brand-900">{fmtDate(r.next_send)}</b> · a cada {r.interval_days} dias
                </p>
                {r.emails && <p className="truncate text-[13px] text-muted">Para: {r.emails}</p>}
                {r.last_error && <p className="mt-1 text-[13px] font-semibold text-red-700">Último envio falhou: {r.last_error}</p>}
              </Card>
            </Link>
          ))}
        </div>
      )}

      <h2 className="mb-3 mt-8 text-[17px] font-extrabold text-brand-900">3. Planejamentos</h2>
      {ds.length === 0 ? (
        <p className="text-[14px] text-muted">Os planejamentos que você abrir, editar ou enviar aparecem aqui.</p>
      ) : (
        <Card className="divide-y divide-line">
          {ds.map((d) => (
            <Link key={d.id} href={`/planejamento/${d.id}`} className="flex items-center gap-3 px-4 py-3 hover:bg-brand-50/50">
              {d.status === "enviado" ? <Send className="h-4 w-4 text-brand-700" /> : <FileText className="h-4 w-4 text-muted" />}
              <span className="min-w-0 flex-1 truncate font-semibold text-brand-900">{d.title}</span>
              <span className={`text-[12px] font-bold ${d.status === "enviado" ? "text-brand-700" : d.status === "erro" ? "text-red-700" : "text-muted"}`}>
                {d.status === "enviado" ? `Enviado${d.sent_at ? " " + new Date(d.sent_at).toLocaleDateString("pt-BR") : ""}` : d.status === "erro" ? "Erro" : "Rascunho"}
              </span>
            </Link>
          ))}
        </Card>
      )}
    </>
  );
}
