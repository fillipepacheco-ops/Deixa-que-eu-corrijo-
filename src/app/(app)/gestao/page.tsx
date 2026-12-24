import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArchiveRestore, Gift, MessageCircle, Search, Trash2, Undo2 } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { loadAccess } from "@/services/access";
import { adminOrg, adminOrgMemberFree, adminOrgPrice } from "@/services/organizations";
import { adminChangePlan, adminGrantFree, adminRemoveFreeInvite, adminDeleteUser, adminPurgeUser, adminRestoreUser, adminSetPaidUntil, adminSetPhone, adminSubscription } from "@/services/billing";
import { Card, EmptyState, PageHeader } from "@/components/ui/PageHeader";
import { SalesDashboard, type DueItem } from "@/components/gestao/SalesDashboard";
import { lastMonths, monthlySeries, pctChange, type PaymentChange } from "@/lib/billing/dashboard";
import { ConfirmButton } from "@/components/ui/ConfirmButton";
import { ActionForm } from "@/components/ui/ActionForm";
import { buttonClass } from "@/components/ui/button";
import {
  PLANS,
  STATE_LABEL,
  accessState,
  ONLINE_MS,
  blockDate,
  brDate,
  lastSeenLabel,
  whatsappLink,
  daysBetween,
  todayISO,
  type AccessState,
  type Subscription,
} from "@/lib/billing/plans";

export const metadata: Metadata = { title: "Gestão" };

const FILTERS: { id: "todos" | "lixeira" | "online" | "sem_whats" | "gratis" | AccessState; label: string }[] = [
  { id: "todos", label: "Todos" },
  { id: "online", label: "Online agora" },
  { id: "sem_whats", label: "Sem WhatsApp" },
  { id: "gratis", label: "Bonificados" },
  { id: "teste", label: "Em teste" },
  { id: "em_dia", label: "Em dia" },
  { id: "vencendo", label: "Vencendo" },
  { id: "atrasado", label: "Atrasados" },
  { id: "bloqueado", label: "Bloqueados" },
  { id: "suspenso", label: "Suspensos" },
  { id: "aguardando", label: "Aguardando" },
  { id: "lixeira", label: "Lixeira" },
];
const TRASH_DAYS = 30;

const BADGE: Record<AccessState, string> = {
  em_dia: "bg-brand-50 text-brand-700",
  vencendo: "bg-amber-50 text-amber-800",
  atrasado: "bg-orange-50 text-orange-800",
  bloqueado: "bg-red-50 text-red-800",
  suspenso: "bg-zinc-100 text-zinc-700",
  teste: "bg-teal-50 text-teal-800",
  aguardando: "bg-sky-50 text-sky-800",
};

const money = (cents: number) => (cents / 100).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

export default async function GestaoPage({ searchParams }: { searchParams: Promise<{ f?: string; q?: string; p?: string }> }) {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) notFound();
  const access = await loadAccess(supabase, user.id);
  if (!access.isAdmin) notFound(); // só a conta do gestor

  const { f = "todos", q = "", p: pParam } = await searchParams;
  const period: 6 | 12 = pParam === "6" ? 6 : 12;
  // contas na lixeira há mais de 30 dias são apagadas de vez
  await supabase.rpc("admin_purge_trash");
  const [{ data, error }, { data: changes }, { data: orgData }, { data: orgMembers }, { data: freeInvites }, { data: orgPayments }] = await Promise.all([
    supabase.from("subscriptions").select("*").order("created_at", { ascending: false }),
    supabase.from("subscription_changes").select("user_id, action, at, before").eq("undone", false).order("at", { ascending: false }),
    supabase.from("organizations").select("*").order("created_at", { ascending: false }),
    supabase.from("organization_members").select("id, org_id, user_id, full_name, email, phone, role, free").order("full_name"),
    supabase.from("free_access_invites").select("email, created_at").order("created_at", { ascending: false }),
    // pagamentos das escolas (migração 0029); sem a tabela, o painel só não soma as escolas
    supabase.from("organization_payments").select("at, cents"),
  ]);
  const lastChange = new Map<string, { action: string; at: string }>();
  for (const c of changes ?? []) if (!lastChange.has(c.user_id)) lastChange.set(c.user_id, c);
  const ACTION_NAME: Record<string, string> = { pagou: "+30 dias", suspender: "suspensão", reativar: "reativação", plano: "troca de plano", data: "mudança de vencimento", gratis: "bonificação", tirar_gratis: "fim da bonificação" };
  const today = todayISO();
  const all = ((data ?? []) as Subscription[]).filter((s) => s.user_id !== user.id).map((s) => ({ ...s, state: accessState(s, today) }));
  const trash = all.filter((s) => s.deleted_at);
  const rows = all.filter((s) => !s.deleted_at);

  // escolas de cada pessoa (pela conta ligada ou pelo e-mail cadastrado pela escola)
  const orgName = new Map(((orgData ?? []) as { id: string; name: string; owner_id: string }[]).map((o) => [o.id, o]));
  const memberships = (r: Subscription) => [
    ...((orgData ?? []) as { name: string; owner_id: string }[]).filter((o) => o.owner_id === r.user_id).map((o) => `Direção · ${o.name}`),
    ...((orgMembers ?? []) as { org_id: string; user_id: string | null; email: string; role?: string }[])
      .filter((m) => m.user_id === r.user_id || (!!r.email && m.email.toLowerCase() === r.email.toLowerCase()))
      .map((m) => `${m.role === "coordenador" ? "Coordenador" : "Professor"} · ${orgName.get(m.org_id)?.name ?? "escola"}`),
  ];
  const nowMs = Date.now();
  const isOnline = (r: { last_seen_at?: string | null }) => !!r.last_seen_at && nowMs - new Date(r.last_seen_at).getTime() < ONLINE_MS;
  const count = (id: string) =>
    id === "lixeira"
      ? trash.length
      : id === "todos"
        ? rows.length
        : id === "online"
          ? rows.filter(isOnline).length
          : id === "sem_whats"
            ? rows.filter((r) => !r.phone).length
            : id === "gratis"
              ? rows.filter((r) => r.free).length
              : rows.filter((r) => r.state === id).length;
  const term = q.trim().toLowerCase();
  const shown = (f === "lixeira" ? trash : rows)
    .filter((r) => f === "todos" || f === "lixeira" || (f === "online" ? isOnline(r) : f === "sem_whats" ? !r.phone : f === "gratis" ? !!r.free : r.state === f))
    .filter((r) => !term || `${r.full_name ?? ""} ${r.email ?? ""}`.toLowerCase().includes(term));

  const paying = rows.filter((r) => !r.free && (r.state === "em_dia" || r.state === "vencendo" || r.state === "atrasado"));
  const mrr = paying.reduce((sum, r) => sum + PLANS[r.plan].cents, 0);

  // ---------- painel de vendas ----------
  type OrgRow = { id: string; owner_id: string; name: string; seat_cents: number; status: string; paid_until: string | null };
  type OrgSeat = { org_id: string; free?: boolean };
  const orgs = (orgData ?? []) as OrgRow[];
  const seatsOf = (id: string) => ((orgMembers ?? []) as OrgSeat[]).filter((m) => m.org_id === id && !m.free).length;
  const activeOrgs = orgs.filter((o) => o.status === "active" && (!o.paid_until || daysBetween(today, o.paid_until) >= -14));
  const schoolsMrr = activeOrgs.reduce((sum, o) => sum + seatsOf(o.id) * o.seat_cents, 0);
  const schoolSeats = activeOrgs.reduce((sum, o) => sum + seatsOf(o.id), 0);
  const schoolFree = ((orgMembers ?? []) as OrgSeat[]).filter((m) => m.free && activeOrgs.some((o) => o.id === m.org_id)).length;
  const series = monthlySeries(
    (changes ?? []) as PaymentChange[],
    all.map((s) => s.created_at).filter((d): d is string => !!d),
    lastMonths(12),
    (orgPayments ?? []) as { at: string; cents: number }[],
  );
  const due: DueItem[] = [
    ...rows
      .filter((r) => !r.free && r.status === "active" && r.paid_until && daysBetween(today, r.paid_until) <= 7 && daysBetween(today, r.paid_until) >= -14)
      .map((r) => ({
        key: r.user_id,
        name: r.full_name || r.email || "(sem nome)",
        detail: `Plano ${PLANS[r.plan].name}`,
        cents: PLANS[r.plan].cents,
        days: daysBetween(today, r.paid_until!),
        href: `/gestao?f=todos&q=${encodeURIComponent(r.email ?? r.full_name ?? "")}`,
      })),
    ...orgs
      .filter((o) => o.status === "active" && o.paid_until && daysBetween(today, o.paid_until) <= 7 && daysBetween(today, o.paid_until) >= -14)
      .map((o) => ({
        key: o.id,
        name: o.name,
        detail: `Escola · ${seatsOf(o.id)} professores`,
        cents: seatsOf(o.id) * o.seat_cents,
        days: daysBetween(today, o.paid_until!),
        href: "/gestao",
      })),
  ].sort((a, b) => a.days - b.days);

  return (
    <>
      <PageHeader
        eyebrow="Só você vê esta aba"
        title="Gestão de assinantes"
        description="Confirme os pagamentos que chegaram na InfinitePay. Cada confirmação libera mais 30 dias. Quem passa 14 dias do vencimento é bloqueado sozinho."
      />
      {error && <p className="mb-4 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-800">Rode a migração 0010_assinaturas.sql no Supabase. ({error.message})</p>}

      <SalesDashboard
        series={series}
        period={period}
        periodHref={(n) => `/gestao?p=${n}&f=${f}${q ? `&q=${encodeURIComponent(q)}` : ""}`}
        monthCents={series[series.length - 1].cents}
        monthPct={pctChange(series[series.length - 1].cents, series[series.length - 2].cents)}
        mrrCents={mrr + schoolsMrr}
        mrrSchoolsCents={schoolsMrr}
        payingPeople={paying.length}
        schoolsActive={activeOrgs.length}
        attention={count("atrasado") + count("bloqueado") + rows.filter((r) => r.state === "aguardando" && !r.guest).length}
        onTimeRate={paying.length ? Math.round((paying.filter((r) => r.state !== "atrasado").length / paying.length) * 100) : null}
        due={due}
        mix={[
          { label: "Professor", value: paying.filter((r) => r.plan === "professor").length, color: "#9be03a" },
          { label: "Direção", value: paying.filter((r) => r.plan === "direcao").length, color: "#2dd4bf" },
          { label: "Escolas", value: schoolSeats, color: "#e8f5dc" },
          { label: "Bonificados", value: count("gratis") + schoolFree, color: "#a78bfa" },
        ]}
      />

      <details className="mb-6 rounded-2xl border border-violet-200 bg-violet-50/50" open={(freeInvites ?? []).length > 0}>
        <summary className="flex cursor-pointer list-none items-center gap-2 px-4 py-3 text-[15px] font-extrabold text-violet-900">
          <Gift size={18} /> Bonificar por e-mail (antes do cadastro)
          {(freeInvites ?? []).length > 0 && (
            <span className="rounded-full bg-violet-600 px-2 py-0.5 text-[11px] font-bold text-white">{(freeInvites ?? []).length} aguardando conta</span>
          )}
        </summary>
        <div className="border-t border-violet-200 px-4 py-4">
          <p className="mb-3 text-[13px] text-violet-900">
            Bonificado = acesso completo, sem vencimento e sem cobrança. Se estiver em alguma escola, sai da mensalidade dela. Quem já tem conta é bonificado na
            hora; quem ainda não tem fica reservado e libera sozinho ao criar a conta com este e-mail. Para quem já aparece na lista abaixo, use o botão{" "}
            <b>Bonificar</b> no cartão da pessoa.
          </p>
          <ActionForm action={adminGrantFree} submitLabel="Bonificar" resetOnSuccess className="max-w-md">
            <label className="label" htmlFor="free-email">
              E-mail da pessoa
            </label>
            <input className="field" id="free-email" name="email" type="email" placeholder="nome@exemplo.com" required />
          </ActionForm>
          {(freeInvites ?? []).length > 0 && (
            <ul className="mt-4 divide-y divide-violet-100 rounded-xl border border-violet-200 bg-white">
              {(freeInvites as { email: string; created_at: string }[]).map((i) => (
                <li key={i.email} className="flex items-center gap-3 px-3 py-2 text-[14px]">
                  <span className="min-w-0 flex-1 truncate font-semibold text-ink">{i.email}</span>
                  <span className="text-[12px] text-muted">ainda não criou a conta</span>
                  <ConfirmButton variant="secondary" action={adminRemoveFreeInvite.bind(null, i.email)} message={`Cancelar a bonificação reservada para ${i.email}?`}>
                    <Trash2 size={14} />
                  </ConfirmButton>
                </li>
              ))}
            </ul>
          )}
        </div>
      </details>

      {(orgData ?? []).length > 0 && (
        <section className="mb-7">
          <h2 className="mb-2 text-[16px] font-extrabold text-brand-900">Organizações (plano escola)</h2>
          <div className="space-y-3">
            {(orgData as { id: string; owner_id: string; name: string; seat_cents: number; status: string; paid_until: string | null }[]).map((o) => {
              type OrgMember = { id: string; org_id: string; user_id: string | null; full_name: string; email: string; phone?: string | null; role?: string; free?: boolean };
              const people = ((orgMembers ?? []) as OrgMember[]).filter((m) => m.org_id === o.id);
              const seats = people.filter((m) => !m.free);
              const bonus = people.length - seats.length;
              const owner = all.find((x) => x.user_id === o.owner_id);
              const total = seats.length * o.seat_cents;
              const msg = `Olá, ${(owner?.full_name ?? "").split(/\s+/)[0] || "tudo bem"}! Aqui é o Fillipe, do Deixa que eu Corrijo. A mensalidade da ${o.name} (${seats.length} ${
                seats.length === 1 ? "professor" : "professores"
              } × ${money(o.seat_cents)}${bonus ? `, mais ${bonus} ${bonus === 1 ? "bonificado" : "bonificados"} por nossa conta` : ""}) fica em ${money(total)}${o.paid_until ? `, com vencimento em ${brDate(o.paid_until)}` : ""}. Posso te enviar a chave Pix?`;
              const wa = whatsappLink(owner?.phone, msg);
              return (
                <Card key={o.id} className="p-4">
                  <div className="flex flex-wrap items-start gap-3">
                    <div className="min-w-0 flex-1">
                      <p className="text-[16px] font-extrabold text-brand-900">{o.name}</p>
                      <p className="text-[13px] text-muted">
                        Direção: {owner?.full_name || "?"} · {owner?.email ?? ""}
                      </p>
                    </div>
                    <span
                      className={`rounded-full px-2.5 py-1 text-[12px] font-bold ${
                        o.status === "active" ? "bg-brand-50 text-brand-700" : o.status === "suspended" ? "bg-zinc-100 text-zinc-700" : "bg-sky-50 text-sky-800"
                      }`}
                    >
                      {o.status === "active" ? `Ativa · até ${brDate(o.paid_until)}` : o.status === "suspended" ? "Suspensa" : "Aguardando"}
                    </span>
                  </div>
                  <p className="mt-2 text-[14px] text-ink">
                    {seats.length} {seats.length === 1 ? "pagante" : "pagantes"} × {money(o.seat_cents)} = <b>{money(total)}</b>/mês
                    {bonus > 0 && <span className="font-semibold text-violet-800"> · {bonus} {bonus === 1 ? "bonificado" : "bonificados"}</span>} ·{" "}
                    {people.filter((m) => m.user_id).length} já entraram
                  </p>
                  {people.length > 0 && (
                    <details className="mt-2">
                      <summary className="cursor-pointer text-[13px] font-bold text-brand-700">
                        Professores e coordenadores ({people.length}) · bonificar
                      </summary>
                      <ul className="mt-2 divide-y divide-line rounded-xl border border-line">
                        {[...people]
                          .sort((a, b) => (a.role === "coordenador" ? 0 : 1) - (b.role === "coordenador" ? 0 : 1) || a.full_name.localeCompare(b.full_name))
                          .map((m) => (
                            <li key={m.id} className={`flex flex-wrap items-center gap-2 px-3 py-2 ${m.free ? "bg-violet-50/60" : ""}`}>
                              <div className="min-w-0 flex-1">
                                <p className="flex items-center gap-1.5 truncate text-[14px] font-semibold text-brand-900">
                                  <span className="truncate">{m.full_name}</span>
                                  <span
                                    className={`shrink-0 rounded-full px-2 py-0.5 text-[11px] font-bold ${
                                      m.role === "coordenador" ? "bg-violet-100 text-violet-800" : "bg-gray-100 text-gray-700"
                                    }`}
                                  >
                                    {m.role === "coordenador" ? "Coordenador" : "Professor"}
                                  </span>
                                  {m.free && (
                                    <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-violet-600 px-2 py-0.5 text-[11px] font-bold text-white">
                                      <Gift size={11} /> Bonificado
                                    </span>
                                  )}
                                </p>
                                <p className="truncate text-[12px] text-muted">
                                  {m.email}
                                  {m.phone ? ` · ${m.phone}` : ""} · {m.user_id ? "conta ativa" : "ainda não criou a conta"}
                                </p>
                              </div>
                              <form action={adminOrgMemberFree.bind(null, m.id, !m.free)}>
                                <button className={`${buttonClass("secondary")} gap-1.5 text-[13px]`}>
                                  <Gift size={14} /> {m.free ? "Tirar bonificação" : "Bonificar (grátis)"}
                                </button>
                              </form>
                            </li>
                          ))}
                      </ul>
                      <p className="mt-1.5 text-[12px] text-muted">
                        Bonificado usa o app completo de graça, mesmo antes de a escola pagar, e sai da conta da mensalidade da escola.
                      </p>
                    </details>
                  )}
                  <div className="mt-3 flex flex-wrap items-center gap-2">
                    <form action={adminOrg.bind(null, o.id, "pagou")}>
                      <button className={buttonClass("primary")}>Confirmar pagamento (+30 dias)</button>
                    </form>
                    <form action={adminOrg.bind(null, o.id, o.status === "suspended" ? "reativar" : "suspender")}>
                      <button className={buttonClass("secondary")}>{o.status === "suspended" ? "Reativar" : "Suspender"}</button>
                    </form>
                    {wa && (
                      <a href={wa} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1.5 rounded-xl bg-[#25D366] px-3 py-2 text-[13px] font-bold text-white">
                        <MessageCircle size={15} /> Cobrar a escola
                      </a>
                    )}
                    <form action={adminOrgPrice.bind(null, o.id)} className="flex items-center gap-1.5 text-[13px]">
                      R$ <input name="price" defaultValue={(o.seat_cents / 100).toFixed(2).replace(".", ",")} className="field w-20! py-1.5!" /> por professor
                      <button className="font-bold text-brand-700">ok</button>
                    </form>
                  </div>
                </Card>
              );
            })}
          </div>
        </section>
      )}

      <div className="mb-4 flex flex-wrap gap-2">
        {FILTERS.map((x) => (
          <Link
            key={x.id}
            href={`/gestao?f=${x.id}${q ? `&q=${encodeURIComponent(q)}` : ""}`}
            className={`rounded-full px-3 py-1.5 text-[13px] font-bold ${f === x.id ? "bg-brand-900 text-white" : "bg-white text-brand-900 ring-1 ring-line"}`}
          >
            {x.label} <span className="opacity-60">{count(x.id)}</span>
          </Link>
        ))}
      </div>
      <form className="mb-5 flex gap-2" action="/gestao">
        <input type="hidden" name="f" value={f} />
        <div className="relative flex-1">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-muted" />
          <input className="field pl-9" name="q" defaultValue={q} placeholder="Buscar por nome ou e-mail" />
        </div>
        <button className={buttonClass("secondary")}>Buscar</button>
      </form>

      {shown.length === 0 ? (
        <EmptyState title="Ninguém aqui" text="Nenhum assinante neste filtro." />
      ) : (
        <div className="space-y-3">
          {shown.map((r) => {
            const left = r.paid_until ? daysBetween(today, r.paid_until) : null;
            if (r.deleted_at) {
              const since = r.deleted_at.slice(0, 10);
              const remaining = Math.max(0, TRASH_DAYS - daysBetween(since, today));
              return (
                <Card key={r.user_id} className="border-dashed bg-gray-50 p-4">
                  <div className="flex flex-wrap items-start gap-3">
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-[16px] font-extrabold text-gray-600">{r.full_name || "(sem nome)"}</p>
                      <p className="truncate text-[13px] text-muted">{r.email}</p>
                    </div>
                    <span className="rounded-full bg-gray-200 px-2.5 py-1 text-[12px] font-bold text-gray-700">Na lixeira</span>
                  </div>
                  <p className="mt-2 text-[13px] text-muted">
                    Desde {brDate(since)} · apagada de vez em <b className="text-ink">{remaining} {remaining === 1 ? "dia" : "dias"}</b>. Até lá, turmas, provas,
                    notas e arquivos continuam guardados, e a pessoa não consegue entrar.
                  </p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    <form action={adminRestoreUser.bind(null, r.user_id)}>
                      <button className={buttonClass("primary")}>
                        <ArchiveRestore size={16} /> Restaurar conta
                      </button>
                    </form>
                    <ConfirmButton
                      action={adminPurgeUser.bind(null, r.user_id)}
                      message={`Apagar DE VEZ a conta de ${r.full_name || r.email}? Turmas, provas, notas e arquivos serão perdidos para sempre e não dá para desfazer.`}
                    >
                      <Trash2 size={15} /> Apagar de vez agora
                    </ConfirmButton>
                  </div>
                </Card>
              );
            }
            return (
              <Card key={r.user_id} className="p-4">
                <div className="flex flex-wrap items-start gap-3">
                  <div className="min-w-0 flex-1">
                    <p className="flex items-center gap-2 truncate text-[16px] font-extrabold text-brand-900">
                      <span
                        className={`inline-block h-2.5 w-2.5 shrink-0 rounded-full ${isOnline(r) ? "bg-green-500 ring-4 ring-green-100" : "bg-gray-300"}`}
                        title={isOnline(r) ? "Online agora" : "Offline"}
                      />
                      <span className="truncate">{r.full_name || "(sem nome)"}</span>
                    </p>
                    <p className="truncate text-[13px] text-muted">{r.email}</p>
                    {memberships(r).length > 0 && (
                      <p className="truncate text-[12px] font-semibold text-brand-700">{memberships(r).join(" · ")}</p>
                    )}
                    <p className={`text-[12px] font-semibold ${isOnline(r) ? "text-green-700" : "text-muted"}`}>
                      {isOnline(r)
                        ? "Online agora"
                        : `Último acesso: ${lastSeenLabel(r.last_seen_at, nowMs)}${
                            r.last_seen_at
                              ? ` (${new Date(r.last_seen_at).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short", timeZone: "America/Sao_Paulo" })})`
                              : ""
                          }`}
                    </p>
                  </div>
                  {r.free && r.status === "active" ? (
                    <span className="inline-flex items-center gap-1 rounded-full bg-violet-100 px-2.5 py-1 text-[12px] font-bold text-violet-800">
                      <Gift size={12} /> Bonificado
                    </span>
                  ) : (
                    <span className={`rounded-full px-2.5 py-1 text-[12px] font-bold ${BADGE[r.state]}`}>
                      {r.guest && (r.state === "aguardando" || r.state === "teste")
                        ? "Convidado · Prova Multi"
                        : r.state === "teste"
                          ? `Teste até ${brDate(r.trial_until ?? null)}`
                          : STATE_LABEL[r.state]}
                    </span>
                  )}
                </div>
                <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-[13px] text-muted">
                  <form action={adminChangePlan.bind(null, r.user_id)} className="flex items-center gap-1.5">
                    <select name="plan" defaultValue={r.plan} className="rounded-md border border-line bg-white px-1.5 py-1 text-[13px] font-semibold text-ink">
                      <option value="professor">Professor · {PLANS.professor.price}</option>
                      <option value="direcao">Direção · {PLANS.direcao.price}</option>
                    </select>
                    <button className="font-bold text-brand-700">ok</button>
                  </form>
                  {r.free ? (
                    <span className="font-semibold text-violet-800">Bonificado · grátis, sem vencimento</span>
                  ) : (
                  <span>
                    Pago até <b className="text-ink">{brDate(r.paid_until)}</b>
                    {left !== null && left >= 0 && ` (faltam ${left} dias)`}
                    {left !== null && left < 0 && r.paid_until && ` (bloqueio em ${brDate(blockDate(r.paid_until))})`}
                  </span>
                  )}
                </div>
                <WhatsRow r={r} />
                <details className="mt-2">
                  <summary className="cursor-pointer text-[13px] font-bold text-brand-700">Mudar o vencimento</summary>
                  <form action={adminSetPaidUntil.bind(null, r.user_id)} className="mt-2 flex flex-wrap items-center gap-2">
                    <input type="date" name="paid_until" defaultValue={r.paid_until ?? ""} className="field w-auto! py-1.5!" required />
                    <button className={buttonClass("secondary")}>Salvar data</button>
                  </form>
                </details>
                {lastChange.get(r.user_id) && (
                  <p className="mt-1 text-[12px] text-muted">
                    Último lançamento: {ACTION_NAME[lastChange.get(r.user_id)!.action] ?? lastChange.get(r.user_id)!.action} em{" "}
                    {new Date(lastChange.get(r.user_id)!.at).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short", timeZone: "America/Sao_Paulo" })}
                  </p>
                )}
                <div className="mt-3 flex flex-wrap gap-2">
                  <form action={adminSubscription.bind(null, r.user_id, "pagou", undefined)}>
                    <button className={buttonClass("primary")}>Confirmar pagamento (+30 dias)</button>
                  </form>
                  {r.free ? (
                    <ConfirmButton
                      variant="secondary"
                      action={adminSubscription.bind(null, r.user_id, "tirar_gratis", undefined)}
                      message={`Tirar a bonificação de ${r.full_name || r.email}? Volta a ser assinante comum, vencendo hoje (bloqueia em 14 dias se não pagar), e volta a contar na mensalidade da escola, se estiver em uma.`}
                    >
                      <Gift size={15} /> Tirar bonificação
                    </ConfirmButton>
                  ) : (
                    <ConfirmButton
                      variant="secondary"
                      action={adminSubscription.bind(null, r.user_id, "gratis", undefined)}
                      message={`Bonificar ${r.full_name || r.email}? Acesso completo, sem vencimento e sem cobrança, até você tirar. Se estiver em alguma escola, sai da mensalidade dela.`}
                    >
                      <Gift size={15} /> Bonificar (grátis)
                    </ConfirmButton>
                  )}
                  {r.status === "suspended" ? (
                    <form action={adminSubscription.bind(null, r.user_id, "reativar", undefined)}>
                      <button className={buttonClass("secondary")}>Reativar</button>
                    </form>
                  ) : (
                    <ConfirmButton
                      variant="secondary"
                      action={adminSubscription.bind(null, r.user_id, "suspender", undefined)}
                      message={`Suspender o acesso de ${r.full_name || r.email}?`}
                    >
                      Suspender
                    </ConfirmButton>
                  )}
                  <ConfirmButton
                    variant="secondary"
                    action={adminSubscription.bind(null, r.user_id, "desfazer", undefined)}
                    message={
                      lastChange.get(r.user_id)
                        ? `Desfazer o último lançamento de ${r.full_name || r.email} (${ACTION_NAME[lastChange.get(r.user_id)!.action] ?? lastChange.get(r.user_id)!.action})? Volta exatamente como estava antes.`
                        : `Desfazer um "+30 dias" de ${r.full_name || r.email}? O vencimento volta 30 dias (${brDate(r.paid_until)} → 30 dias antes).`
                    }
                  >
                    <Undo2 size={15} /> Desfazer
                  </ConfirmButton>
                  <ConfirmButton
                    action={adminDeleteUser.bind(null, r.user_id)}
                    message={`Tem certeza que você deseja excluir ${r.full_name || r.email}? A conta vai para a lixeira: a pessoa não consegue mais entrar, mas turmas, provas, notas e arquivos ficam guardados por ${TRASH_DAYS} dias. Até lá, dá para restaurar tudo; depois disso, é apagada automaticamente.`}
                  >
                    <Trash2 size={15} /> Excluir
                  </ConfirmButton>
                </div>
              </Card>
            );
          })}
        </div>
      )}
    </>
  );
}

/** WhatsApp do assinante: cobrar, pedir feedback ou anotar o número. */
function WhatsRow({ r }: { r: Subscription & { state: AccessState } }) {
  const first = (r.full_name ?? "").trim().split(/\s+/)[0] || "professor(a)";
  const plan = PLANS[r.plan];
  const venc = r.paid_until ? brDate(r.paid_until) : null;
  const charge =
    r.state === "teste"
      ? `Olá, ${first}! Tudo bem? Aqui é o Fillipe, do Deixa que eu Corrijo. Seu teste grátis vai até ${brDate(r.trial_until ?? null)}. Conseguiu montar a primeira prova? Se quiser, eu te ajudo. Para continuar depois do teste, são ${plan.price} por mês, sem fidelidade: ${plan.link}`
      : r.state === "aguardando"
      ? `Olá, ${first}! Tudo bem? Aqui é o Fillipe, do Deixa que eu Corrijo. Vi que você criou sua conta, mas o pagamento ainda não foi confirmado. Para liberar o app (plano ${plan.name}, ${plan.price}/mês), é só pagar por este link: ${plan.link}`
      : `Olá, ${first}! Tudo bem? Aqui é o Fillipe, do Deixa que eu Corrijo. Passando para lembrar da sua mensalidade (plano ${plan.name}, ${plan.price})${
          venc ? `, com vencimento em ${venc}` : ""
        }. Para pagar, é só usar este link: ${plan.link}. Qualquer dúvida, estou à disposição!`;
  const feedback = `Olá, ${first}! Aqui é o Fillipe, do Deixa que eu Corrijo. Queria saber como está sendo a sua experiência com o app: o que mais tem ajudado e o que podemos melhorar? Sua opinião é muito importante para nós! 💚`;
  const chargeUrl = whatsappLink(r.phone, charge);
  const fbUrl = whatsappLink(r.phone, feedback);
  const btn = "inline-flex items-center gap-1.5 rounded-xl bg-[#25D366] px-3 py-2 text-[13px] font-bold text-white shadow-sm active:scale-[0.98]";
  return (
    <div className="mt-2 flex flex-wrap items-center gap-2">
      {chargeUrl && fbUrl ? (
        <>
          <a href={chargeUrl} target="_blank" rel="noopener noreferrer" className={btn}>
            <MessageCircle size={15} /> {r.state === "teste" ? "Falar do teste" : "Cobrar no WhatsApp"}
          </a>
          <a href={fbUrl} target="_blank" rel="noopener noreferrer" className={`${btn} bg-[#128C7E]!`}>
            <MessageCircle size={15} /> Pedir feedback
          </a>
          <span className="text-[12px] text-muted">{r.phone}</span>
        </>
      ) : (
        <span className="text-[12px] font-semibold text-amber-800">Sem WhatsApp cadastrado</span>
      )}
      <details className="w-full text-[13px] sm:w-auto">
        <summary
          className={`inline-flex cursor-pointer list-none items-center gap-1.5 rounded-xl px-3 py-2 font-bold ${
            r.phone ? "text-brand-700 ring-1 ring-line" : "bg-amber-50 text-amber-900 ring-1 ring-amber-300"
          }`}
        >
          <MessageCircle size={15} /> {r.phone ? "Trocar número" : "+ Adicionar WhatsApp"}
        </summary>
        <form action={adminSetPhone.bind(null, r.user_id)} className="mt-2 flex flex-wrap items-center gap-2">
          <input type="tel" name="phone" inputMode="tel" defaultValue={r.phone ?? ""} placeholder="(61) 99999-9999" className="field w-52! py-2!" required />
          <button className={buttonClass("primary")}>Salvar número</button>
        </form>
      </details>
    </div>
  );
}
