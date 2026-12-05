import type { Metadata } from "next";
import { Building2, CheckCircle2, ChevronDown, Clock, MessageCircle, Pencil, Plus, ShieldCheck, Trash2, Users } from "lucide-react";
import { headers } from "next/headers";
import { createClient } from "@/lib/supabase/server";
import { Card, PageHeader } from "@/components/ui/PageHeader";
import { ActionForm } from "@/components/ui/ActionForm";
import { ConfirmButton } from "@/components/ui/ConfirmButton";
import { ShareButtons } from "@/components/multi/InviteShare";
import { buttonClass } from "@/components/ui/button";
import { addOrgTeachers, createOrganization, deleteOrganization, removeOrgTeacher, renameOrganization, setOrgRole } from "@/services/organizations";
import { brDate, whatsappLink } from "@/lib/billing/plans";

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
  phone?: string | null;
  role?: "professor" | "coordenador";
  /** Bonificado pelo Deixa que eu Corrijo: não entra na mensalidade. */
  free?: boolean;
  user_id: string | null;
}

const money = (cents: number) => (cents / 100).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

function Status({ o }: { o: Org }) {
  if (o.status === "active")
    return (
      <span className="text-brand-700">
        <CheckCircle2 size={14} className="mr-1 inline" />
        Ativa{o.paid_until ? ` · pago até ${brDate(o.paid_until)}` : ""}
      </span>
    );
  if (o.status === "suspended") return <span className="text-red-700">Suspensa</span>;
  return (
    <span className="text-amber-800">
      <Clock size={14} className="mr-1 inline" />
      Aguardando o primeiro pagamento
    </span>
  );
}

function NewSchoolForm({ first }: { first: boolean }) {
  return (
    <ActionForm action={createOrganization} submitLabel={first ? "Criar organização" : "Cadastrar escola"} resetOnSuccess>
      <label className="label" htmlFor="org-name">
        Nome da escola
      </label>
      <input className="field" id="org-name" name="name" placeholder="Ex.: Escola Master" required />
    </ActionForm>
  );
}

export default async function OrganizacaoPage({ searchParams }: { searchParams: Promise<{ editar?: string }> }) {
  const { editar } = await searchParams;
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
  // administra: a direção que criou ou um coordenador cadastrado (já com a conta ligada)
  const coordinates = (o: Org) => members.some((m) => m.org_id === o.id && m.user_id === user?.id && m.role === "coordenador");
  const mine = orgs.filter((o) => o.owner_id === user?.id || coordinates(o));
  const asTeacher = orgs.filter((o) => !mine.includes(o));
  const { data: isAdmin } = await supabase.rpc("is_app_admin");
  const canDelete = (o: Org) => o.owner_id === user?.id || !!isAdmin;
  const h = await headers();
  const origin = `${h.get("x-forwarded-proto") ?? "https"}://${h.get("host") ?? "deixa-que-eu-corrijo.vercel.app"}`;

  const rows = mine.map((o) => {
    const list = members.filter((m) => m.org_id === o.id);
    const paid = list.filter((m) => !m.free).length;
    return {
      o,
      list,
      paid,
      bonus: list.length - paid,
      linked: list.filter((m) => m.user_id).length,
      total: paid * o.seat_cents,
      coord: list.filter((m) => m.role === "coordenador").length,
    };
  });
  const sum = {
    teachers: rows.reduce((a, r) => a + r.list.length, 0),
    coord: rows.reduce((a, r) => a + r.coord, 0),
    linked: rows.reduce((a, r) => a + r.linked, 0),
    total: rows.reduce((a, r) => a + r.total, 0),
    active: rows.filter((r) => r.o.status === "active").length,
  };

  return (
    <>
      <PageHeader
        title="Organização"
        description="Plano escola: a direção cadastra os professores (nome, e-mail e WhatsApp) e a escola paga uma assinatura por professor cadastrado. Cada professor entra com o próprio e-mail e usa o app completo."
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

      {rows.length > 0 && (
        <Card className="mb-6 p-5">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-[18px] font-extrabold text-brand-900">Resumo de todas as escolas</h2>
            <details className="group relative">
              <summary className={`${buttonClass("primary")} cursor-pointer list-none gap-1.5`}>
                <Plus size={16} /> Cadastrar outra escola
              </summary>
              <div className="mt-3 w-[min(22rem,80vw)] rounded-2xl border border-line bg-white p-4 shadow-lg sm:absolute sm:right-0 sm:z-20">
                <NewSchoolForm first={false} />
              </div>
            </details>
          </div>
          <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
            <div className="rounded-xl bg-brand-50/70 p-3">
              <p className="text-[12px] font-semibold text-muted">Escolas</p>
              <p className="text-[26px] font-extrabold text-brand-900">{rows.length}</p>
              <p className="text-[12px] text-muted">{sum.active} ativas</p>
            </div>
            <div className="rounded-xl bg-brand-50/70 p-3">
              <p className="text-[12px] font-semibold text-muted">Cadastrados</p>
              <p className="text-[26px] font-extrabold text-brand-900">{sum.teachers}</p>
              <p className="text-[12px] text-muted">
                {sum.coord} {sum.coord === 1 ? "coordenador" : "coordenadores"}
              </p>
            </div>
            <div className="rounded-xl bg-brand-50/70 p-3">
              <p className="text-[12px] font-semibold text-muted">Já entraram</p>
              <p className="text-[26px] font-extrabold text-brand-900">{sum.linked}</p>
              <p className="text-[12px] text-muted">{sum.teachers - sum.linked} sem conta ainda</p>
            </div>
            <div className="rounded-xl bg-brand-900 p-3 text-white">
              <p className="text-[12px] font-semibold text-white/70">Total por mês</p>
              <p className="text-[26px] font-extrabold">{money(sum.total)}</p>
            </div>
          </div>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-[14px]">
              <thead>
                <tr className="border-b border-line text-[12px] uppercase text-muted">
                  <th className="py-2 pr-3 font-bold">Escola</th>
                  <th className="py-2 pr-3 font-bold">Situação</th>
                  <th className="py-2 pr-3 text-right font-bold">Cadastrados</th>
                  <th className="py-2 pr-3 text-right font-bold">Entraram</th>
                  <th className="py-2 text-right font-bold">Por mês</th>
                  <th className="py-2 pl-2" />
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {rows.map(({ o, list, linked, total }) => (
                  <tr key={o.id}>
                    <td className="py-2.5 pr-3">
                      <a href={`#org-${o.id}`} className="font-bold text-brand-900 underline-offset-2 hover:underline">
                        {o.name}
                      </a>
                    </td>
                    <td className="py-2.5 pr-3 text-[13px] font-semibold">
                      <Status o={o} />
                    </td>
                    <td className="py-2.5 pr-3 text-right tabular-nums">{list.length}</td>
                    <td className="py-2.5 pr-3 text-right tabular-nums">{linked}</td>
                    <td className="py-2.5 text-right font-bold tabular-nums">{money(total)}</td>
                    <td className="py-1.5 pl-2 text-right">
                      <span className="inline-flex gap-1">
                        <a href={`?editar=${o.id}#editar-${o.id}`} className={`${buttonClass("secondary")} px-2.5!`} title="Editar" aria-label={`Editar ${o.name}`}>
                          <Pencil size={15} />
                        </a>
                        {canDelete(o) && (
                          <ConfirmButton
                            action={deleteOrganization.bind(null, o.id)}
                            className="px-2.5!"
                            message={`Apagar a organização ${o.name}? A lista de ${list.length} professores e coordenadores some e eles perdem o acesso pago pela escola (as contas e as turmas deles continuam). Não dá para desfazer.`}
                          >
                            <Trash2 size={15} />
                          </ConfirmButton>
                        )}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {rows.map(({ o, list, linked, total, coord, paid, bonus }) => {
        const inviteText =
          `Olá, professores! A ${o.name} assinou o *Deixa que eu Corrijo* para vocês: provas prontas em PDF e Word, correção pela câmera do celular, notas para o diário e modo game.\n\n` +
          `Crie a sua conta com o seu e-mail (é por conta da escola):\n\n` +
          list.map((m, i) => `*${i + 1}. ${m.full_name}*\n${origin}/login?modo=criar&email=${encodeURIComponent(m.email)}`).join("\n\n");
        const personal = (m: Member) =>
          `Olá, ${m.full_name.split(" ")[0]}! A ${o.name} assinou o *Deixa que eu Corrijo* para você: provas prontas, correção pela câmera do celular e notas para o diário.\n\n` +
          `Crie a sua conta com este e-mail (${m.email}), é por conta da escola:\n${origin}/login?modo=criar&email=${encodeURIComponent(m.email)}`;
        return (
          <details key={o.id} id={`org-${o.id}`} open={rows.length === 1 || editar === o.id} className="group mb-5 scroll-mt-4 rounded-2xl border border-line bg-white">
            <summary className="flex cursor-pointer list-none items-center gap-3 p-5">
              <span className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-brand-50 text-brand-700">
                <Building2 size={24} />
              </span>
              <span className="min-w-0 flex-1">
                <span className="block truncate text-[19px] font-extrabold text-brand-900">{o.name}</span>
                <span className="block text-[13px] font-semibold">
                  <Status o={o} />{" "}
                  <span className="text-muted">
                    · {list.length} cadastrados{coord ? ` (${coord} coord.)` : ""} · {money(total)}/mês
                    {o.owner_id !== user?.id && " · você é coordenador(a)"}
                  </span>
                </span>
              </span>
              <ChevronDown size={20} className="shrink-0 text-muted transition group-open:rotate-180" />
            </summary>

            <div className="space-y-4 border-t border-line p-5">
              <div className="grid gap-3 sm:grid-cols-3">
                <div className="rounded-xl bg-brand-50/70 p-3">
                  <p className="text-[12px] font-semibold text-muted">Professores e coordenadores</p>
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
              <p className="text-[13px] text-muted">
                A escola paga {paid} × {money(o.seat_cents)} = <b className="text-ink">{money(total)}</b> por mês
                {bonus > 0 && (
                  <span className="font-semibold text-violet-800">
                    {" "}
                    ({bonus} {bonus === 1 ? "bonificado" : "bonificados"} pelo Deixa que eu Corrijo, sem custo)
                  </span>
                )}
                . Depois da confirmação do pagamento, todos os
                professores cadastrados ficam liberados por 30 dias. Professor novo cadastrado entra na próxima mensalidade.
              </p>
              <details id={`editar-${o.id}`} open={editar === o.id} className="scroll-mt-4 rounded-2xl border border-line">
                <summary className="flex cursor-pointer list-none items-center gap-2 px-4 py-3 text-[14px] font-bold text-brand-700">
                  <Pencil size={15} /> Editar ou apagar a escola
                </summary>
                <div className="space-y-4 border-t border-line p-4">
                  <ActionForm action={renameOrganization.bind(null, o.id)} submitLabel="Salvar">
                    <label className="label" htmlFor={`nome-${o.id}`}>
                      Nome da escola
                    </label>
                    <input name="name" id={`nome-${o.id}`} defaultValue={o.name} className="field" required />
                  </ActionForm>
                  {canDelete(o) ? (
                    <div className="rounded-xl bg-red-50/70 p-3">
                      <p className="mb-2 text-[13px] text-red-900">
                        Apagar tira a lista de professores e coordenadores e o acesso pago pela escola. As contas, turmas e provas de cada um continuam.
                      </p>
                      <ConfirmButton
                        action={deleteOrganization.bind(null, o.id)}
                        message={`Apagar a organização ${o.name}? A lista de ${list.length} professores e coordenadores some e eles perdem o acesso pago pela escola. Não dá para desfazer.`}
                      >
                        <Trash2 size={15} /> Apagar esta escola
                      </ConfirmButton>
                    </div>
                  ) : (
                    <p className="text-[12px] text-muted">Só a direção que criou a organização pode apagá-la.</p>
                  )}
                </div>
              </details>

              <div className="rounded-2xl border border-line p-4">
                <h3 className="mb-3 flex items-center gap-2 text-[16px] font-extrabold text-brand-900">
                  <Users size={18} /> Cadastrar professor ou coordenador
                </h3>
                <p className="mb-3 text-[13px] text-muted">
                  O <b className="text-ink">coordenador</b> usa o app completo e também administra esta escola aqui na Organização (vê o resumo, cadastra e tira professores),
                  como a direção. Ele entra na mensalidade como um professor.
                </p>
                <ActionForm action={addOrgTeachers.bind(null, o.id)} submitLabel="Cadastrar" resetOnSuccess className="space-y-3">
                  <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                    <div>
                      <label className="label" htmlFor={`r-${o.id}`}>
                        Função *
                      </label>
                      <select className="field" id={`r-${o.id}`} name="role" defaultValue="professor">
                        <option value="professor">Professor</option>
                        <option value="coordenador">Coordenador</option>
                      </select>
                    </div>
                    <div>
                      <label className="label" htmlFor={`n-${o.id}`}>
                        Nome completo *
                      </label>
                      <input className="field" id={`n-${o.id}`} name="full_name" autoComplete="off" />
                    </div>
                    <div>
                      <label className="label" htmlFor={`e-${o.id}`}>
                        E-mail *
                      </label>
                      <input className="field" id={`e-${o.id}`} name="email" type="email" autoComplete="off" />
                    </div>
                    <div>
                      <label className="label" htmlFor={`w-${o.id}`}>
                        WhatsApp com DDD *
                      </label>
                      <input className="field" id={`w-${o.id}`} name="phone" type="tel" inputMode="tel" placeholder="(61) 99999-9999" autoComplete="off" />
                    </div>
                  </div>
                  <details>
                    <summary className="cursor-pointer text-[13px] font-bold text-brand-700">Cadastrar vários de uma vez</summary>
                    <textarea
                      name="list"
                      className="field mt-2 min-h-32 text-[14px]"
                      placeholder={"Um por linha: Nome; e-mail; WhatsApp\nAna Souza; ana@escola.com; 61 99999-1234\nMarta Reis; marta@escola.com; 61 98888-4321; coordenadora"}
                    />
                  </details>
                </ActionForm>
              </div>

              <div className="divide-y divide-line rounded-2xl border border-line">
                <div className="flex flex-wrap items-center justify-between gap-2 p-4">
                  <p className="text-[14px] font-bold text-brand-900">
                    {list.length} {list.length === 1 ? "cadastrado" : "cadastrados"} · {linked} já {linked === 1 ? "entrou" : "entraram"}
                  </p>
                  {list.length > 0 && <ShareButtons text={inviteText} copyLabel="Copiar convite do grupo" whatsLabel="Mandar no grupo" />}
                </div>
                {list.map((m) => {
                  const wa = whatsappLink(m.phone, personal(m));
                  return (
                    <div key={m.id} className="flex flex-wrap items-center gap-3 px-4 py-3">
                      <div className="min-w-0 flex-1">
                        <p className="flex items-center gap-2 truncate font-semibold text-brand-900">
                          <span className="truncate">{m.full_name}</span>
                          {m.free && (
                            <span className="shrink-0 rounded-full bg-violet-600 px-2 py-0.5 text-[11px] font-bold text-white">Bonificado</span>
                          )}
                          {m.role === "coordenador" && (
                            <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-violet-100 px-2 py-0.5 text-[11px] font-bold text-violet-800">
                              <ShieldCheck size={11} /> Coordenador
                            </span>
                          )}
                        </p>
                        <p className="truncate text-[13px] text-muted">
                          {m.email}
                          {m.phone ? ` · ${m.phone}` : <span className="text-amber-700"> · sem WhatsApp</span>}
                        </p>
                      </div>
                      <span className={`rounded-full px-2.5 py-1 text-[12px] font-bold ${m.user_id ? "bg-brand-50 text-brand-700" : "bg-amber-50 text-amber-800"}`}>
                        {m.user_id ? "Conta ativa" : "Ainda não criou a conta"}
                      </span>
                      {wa && (
                        <a href={wa} target="_blank" rel="noreferrer" className={`${buttonClass("secondary")} gap-1.5`} title="Mandar convite no WhatsApp">
                          <MessageCircle size={15} /> {m.user_id ? "WhatsApp" : "Convidar"}
                        </a>
                      )}
                      {m.user_id !== user?.id && (
                        <ConfirmButton
                          variant="secondary"
                          action={setOrgRole.bind(null, m.id, m.role === "coordenador" ? "professor" : "coordenador")}
                          message={
                            m.role === "coordenador"
                              ? `Voltar ${m.full_name} para professor? Deixa de administrar a escola na Organização.`
                              : `Tornar ${m.full_name} coordenador? Passa a administrar a escola na Organização (ver o resumo, cadastrar e tirar professores).`
                          }
                        >
                          <ShieldCheck size={15} /> {m.role === "coordenador" ? "Tirar coordenação" : "Tornar coordenador"}
                        </ConfirmButton>
                      )}
                      <ConfirmButton variant="secondary" action={removeOrgTeacher.bind(null, m.id)} message={`Tirar ${m.full_name} da organização? Ele perde o acesso pago pela escola.`}>
                        <Trash2 size={15} />
                      </ConfirmButton>
                    </div>
                  );
                })}
              </div>
            </div>
          </details>
        );
      })}

      {!missing && rows.length === 0 && (
        <Card className="max-w-xl p-5">
          <h2 className="mb-1 text-[17px] font-extrabold text-brand-900">Criar a organização da escola</h2>
          <p className="mb-4 text-[14px] text-muted">Para a direção: depois de criar, cadastre os professores. O valor é por professor cadastrado. Dá para cadastrar mais de uma escola.</p>
          <NewSchoolForm first />
        </Card>
      )}
    </>
  );
}
