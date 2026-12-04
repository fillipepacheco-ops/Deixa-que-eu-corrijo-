import type { Metadata } from "next";
import { Building2, CheckCircle2, Clock, Trash2, Users } from "lucide-react";
import { headers } from "next/headers";
import { createClient } from "@/lib/supabase/server";
import { Card, PageHeader } from "@/components/ui/PageHeader";
import { ActionForm } from "@/components/ui/ActionForm";
import { ConfirmButton } from "@/components/ui/ConfirmButton";
import { ShareButtons } from "@/components/multi/InviteShare";
import { buttonClass } from "@/components/ui/button";
import { addOrgTeachers, createOrganization, removeOrgTeacher, renameOrganization } from "@/services/organizations";
import { brDate } from "@/lib/billing/plans";

export const metadata: Metadata = { title: "Organização" };

interface Org {
  id: string;
  owner_id: string;
  name: string;
  seat_cents: number;
  status: "pending" | "active" | "suspended";
  paid_until: string | null;
}
interface Member {
  id: string;
  org_id: string;
  full_name: string;
  email: string;
  user_id: string | null;
}

const money = (cents: number) => (cents / 100).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

export default async function OrganizacaoPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  const [orgRes, memRes] = await Promise.all([
    supabase.from("organizations").select("*").order("created_at"),
    supabase.from("organization_members").select("*").order("full_name"),
  ]);
  const missing = !!orgRes.error;
  const orgs = (orgRes.data ?? []) as Org[];
  const members = (memRes.data ?? []) as Member[];
  const mine = orgs.filter((o) => o.owner_id === user?.id);
  const asTeacher = orgs.filter((o) => o.owner_id !== user?.id);
  const h = await headers();
  const origin = `${h.get("x-forwarded-proto") ?? "https"}://${h.get("host") ?? "deixa-que-eu-corrijo.vercel.app"}`;

  return (
    <>
      <PageHeader
        title="Organização"
        description="Plano escola: a direção cadastra os professores (nome e e-mail) e a escola paga uma assinatura por professor cadastrado. Cada professor entra com o próprio e-mail e usa o app completo."
      />
      {missing && (
        <p className="mb-5 rounded-xl bg-amber-50 px-4 py-3 text-[14px] text-amber-900">
          Para liberar esta aba, rode a atualização <b>0022_gestao_conselho_organizacao.sql</b> no Supabase.
        </p>
      )}

      {asTeacher.map((o) => (
        <Card key={o.id} className="mb-5 flex items-center gap-3 p-4">
          <Building2 className="text-brand-700" size={24} />
          <p className="text-[15px] text-ink">
            Você faz parte da organização <b>{o.name}</b>: a sua assinatura é paga pela escola.
          </p>
        </Card>
      ))}

      {mine.map((o) => {
        const list = members.filter((m) => m.org_id === o.id);
        const total = list.length * o.seat_cents;
        const linked = list.filter((m) => m.user_id).length;
        const inviteText =
          `Olá, professores! A ${o.name} assinou o *Deixa que eu Corrijo* para vocês: provas prontas em PDF e Word, correção pela câmera do celular, notas para o diário e modo game.\n\n` +
          `Crie a sua conta com o seu e-mail (é por conta da escola):\n\n` +
          list.map((m, i) => `*${i + 1}. ${m.full_name}*\n${origin}/login?modo=criar&email=${encodeURIComponent(m.email)}`).join("\n\n");
        return (
          <section key={o.id} className="mb-8 space-y-4">
            <Card className="p-5">
              <div className="flex flex-wrap items-start gap-3">
                <span className="grid h-12 w-12 place-items-center rounded-2xl bg-brand-50 text-brand-700">
                  <Building2 size={24} />
                </span>
                <div className="min-w-0 flex-1">
                  <h2 className="text-[20px] font-extrabold text-brand-900">{o.name}</h2>
                  <p className="text-[13px] font-semibold">
                    {o.status === "active" ? (
                      <span className="text-brand-700">
                        <CheckCircle2 size={14} className="mr-1 inline" />
                        Ativa{o.paid_until ? ` · pago até ${brDate(o.paid_until)}` : ""}
                      </span>
                    ) : o.status === "suspended" ? (
                      <span className="text-red-700">Suspensa</span>
                    ) : (
                      <span className="text-amber-800">
                        <Clock size={14} className="mr-1 inline" />
                        Aguardando o primeiro pagamento
                      </span>
                    )}
                  </p>
                </div>
              </div>
              <div className="mt-4 grid gap-3 sm:grid-cols-3">
                <div className="rounded-xl bg-brand-50/70 p-3">
                  <p className="text-[12px] font-semibold text-muted">Professores cadastrados</p>
                  <p className="text-[26px] font-extrabold text-brand-900">{list.length}</p>
                </div>
                <div className="rounded-xl bg-brand-50/70 p-3">
                  <p className="text-[12px] font-semibold text-muted">Valor por professor</p>
                  <p className="text-[26px] font-extrabold text-brand-900">{money(o.seat_cents)}</p>
                </div>
                <div className="rounded-xl bg-brand-900 p-3 text-white">
                  <p className="text-[12px] font-semibold text-white/70">Total por mês</p>
                  <p className="text-[26px] font-extrabold">{money(total)}</p>
                </div>
              </div>
              <p className="mt-3 text-[13px] text-muted">
                A escola paga {list.length} × {money(o.seat_cents)} = <b className="text-ink">{money(total)}</b> por mês. Depois da confirmação do pagamento, todos os
                professores cadastrados ficam liberados por 30 dias. Professor novo cadastrado entra na próxima mensalidade.
              </p>
              <details className="mt-3">
                <summary className="cursor-pointer text-[13px] font-bold text-brand-700">Trocar o nome</summary>
                <form action={renameOrganization.bind(null, o.id)} className="mt-2 flex gap-2">
                  <input name="name" defaultValue={o.name} className="field" />
                  <button className={buttonClass("secondary")}>Salvar</button>
                </form>
              </details>
            </Card>

            <Card className="p-5">
              <h3 className="mb-3 flex items-center gap-2 text-[16px] font-extrabold text-brand-900">
                <Users size={18} /> Cadastrar professores
              </h3>
              <ActionForm action={addOrgTeachers.bind(null, o.id)} submitLabel="Cadastrar" resetOnSuccess className="space-y-3">
                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <label className="label" htmlFor={`n-${o.id}`}>Nome completo</label>
                    <input className="field" id={`n-${o.id}`} name="full_name" />
                  </div>
                  <div>
                    <label className="label" htmlFor={`e-${o.id}`}>E-mail</label>
                    <input className="field" id={`e-${o.id}`} name="email" type="email" />
                  </div>
                </div>
                <details>
                  <summary className="cursor-pointer text-[13px] font-bold text-brand-700">Cadastrar vários de uma vez</summary>
                  <textarea
                    name="list"
                    className="field mt-2 min-h-32 text-[14px]"
                    placeholder={"Um por linha: Nome; e-mail\nAna Souza; ana@escola.com\nCarlos Lima; carlos@escola.com"}
                  />
                </details>
              </ActionForm>
            </Card>

            <Card className="divide-y divide-line">
              <div className="flex flex-wrap items-center justify-between gap-2 p-4">
                <p className="text-[14px] font-bold text-brand-900">
                  {list.length} {list.length === 1 ? "professor" : "professores"} · {linked} já {linked === 1 ? "entrou" : "entraram"}
                </p>
                {list.length > 0 && <ShareButtons text={inviteText} copyLabel="Copiar convite do grupo" whatsLabel="Mandar no grupo" />}
              </div>
              {list.map((m) => (
                <div key={m.id} className="flex items-center gap-3 px-4 py-3">
                  <div className="min-w-0 flex-1">
                    <p className="truncate font-semibold text-brand-900">{m.full_name}</p>
                    <p className="truncate text-[13px] text-muted">{m.email}</p>
                  </div>
                  <span className={`rounded-full px-2.5 py-1 text-[12px] font-bold ${m.user_id ? "bg-brand-50 text-brand-700" : "bg-amber-50 text-amber-800"}`}>
                    {m.user_id ? "Conta ativa" : "Ainda não criou a conta"}
                  </span>
                  <ConfirmButton variant="secondary" action={removeOrgTeacher.bind(null, m.id)} message={`Tirar ${m.full_name} da organização? Ele perde o acesso pago pela escola.`}>
                    <Trash2 size={15} />
                  </ConfirmButton>
                </div>
              ))}
            </Card>
          </section>
        );
      })}

      {!missing && mine.length === 0 && (
        <Card className="max-w-xl p-5">
          <h2 className="mb-1 text-[17px] font-extrabold text-brand-900">Criar a organização da escola</h2>
          <p className="mb-4 text-[14px] text-muted">Para a direção: depois de criar, cadastre os professores. O valor é por professor cadastrado.</p>
          <ActionForm action={createOrganization} submitLabel="Criar organização">
            <label className="label" htmlFor="org-name">Nome da escola</label>
            <input className="field" id="org-name" name="name" placeholder="Ex.: Escola Master" required />
          </ActionForm>
        </Card>
      )}
    </>
  );
}
