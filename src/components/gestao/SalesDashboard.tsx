import Link from "next/link";
import { AlertTriangle, ArrowDownRight, ArrowUpRight, CalendarClock, Repeat, Users, Wallet } from "lucide-react";
import { niceMax, smoothPath, type MonthPoint } from "@/lib/billing/dashboard";

export interface DueItem {
  key: string;
  name: string;
  detail: string;
  cents: number;
  days: number; // dias até o vencimento (negativo = atrasado)
  href: string;
}

export interface MixItem {
  label: string;
  value: number;
  color: string;
}

const money = (cents: number, compact = false) =>
  (cents / 100).toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
    maximumFractionDigits: compact ? 0 : 2,
    minimumFractionDigits: compact ? 0 : 2,
  });

const glass = "rounded-2xl bg-white/[0.06] ring-1 ring-white/10 backdrop-blur-md";

export function SalesDashboard({
  series,
  period,
  periodHref,
  monthCents,
  monthPct,
  mrrCents,
  mrrSchoolsCents,
  payingPeople,
  schoolsActive,
  attention,
  onTimeRate,
  due,
  mix,
}: {
  series: MonthPoint[];
  period: 6 | 12;
  periodHref: (p: 6 | 12) => string;
  monthCents: number;
  monthPct: number | null;
  mrrCents: number;
  mrrSchoolsCents: number;
  payingPeople: number;
  schoolsActive: number;
  attention: number;
  onTimeRate: number | null;
  due: DueItem[];
  mix: MixItem[];
}) {
  const shown = series.slice(-period);
  const total = shown.reduce((s, p) => s + p.cents, 0);
  const avg = shown.length ? total / shown.length : 0;
  const aboveAvg = shown.filter((p) => p.cents > avg).length;
  const top = niceMax(Math.max(...shown.map((p) => p.cents), 1) / 100) * 100;
  const W = 600;
  const H = 200;
  const pts: [number, number][] = shown.map((p, i) => [shown.length === 1 ? W / 2 : (i / (shown.length - 1)) * W, H - (p.cents / top) * H]);
  const line = smoothPath(pts);
  const area = pts.length ? `${line} L${W},${H} L0,${H} Z` : "";
  const avgY = H - (avg / top) * H;
  const last = pts[pts.length - 1];
  const maxSignups = Math.max(...shown.map((p) => p.signups), 1);
  const signupsTotal = shown.reduce((s, p) => s + p.signups, 0);
  const mixTotal = mix.reduce((s, m) => s + m.value, 0);

  return (
    <section className="relative mb-7 overflow-hidden rounded-3xl bg-brand-950 p-4 text-white shadow-xl shadow-brand-950/20 sm:p-6">
      {/* brilho de fundo na identidade (verde-limão e verde vivo) */}
      <div className="pointer-events-none absolute -left-24 -top-32 h-80 w-80 rounded-full bg-brand-700/50 blur-3xl" />
      <div className="pointer-events-none absolute -right-20 top-10 h-72 w-72 rounded-full bg-lime/20 blur-3xl" />
      <div className="pointer-events-none absolute bottom-0 left-1/3 h-64 w-96 rounded-full bg-brand-800/70 blur-3xl" />

      <div className="relative">
        <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="text-[12px] font-bold uppercase tracking-wider text-lime">Seu negócio</p>
            <h2 className="text-[24px] font-extrabold leading-tight tracking-tight sm:text-[28px]">Painel de vendas</h2>
          </div>
          <div className="flex rounded-full bg-white/10 p-1 text-[13px] font-bold ring-1 ring-white/10">
            {([6, 12] as const).map((p) => (
              <Link key={p} href={periodHref(p)} scroll={false} className={`rounded-full px-3.5 py-1.5 transition ${period === p ? "bg-lime text-brand-950" : "text-white/70 hover:text-white"}`}>
                {p} meses
              </Link>
            ))}
          </div>
        </div>

        {/* números principais */}
        <div className="mb-4 grid grid-cols-2 gap-3 lg:grid-cols-4">
          <Kpi icon={<Wallet size={16} />} label="Recebido este mês" value={money(monthCents)}>
            {monthPct !== null && (
              <span className={`inline-flex items-center gap-0.5 rounded-full px-1.5 py-0.5 text-[11px] font-bold ${monthPct >= 0 ? "bg-lime/20 text-lime" : "bg-red-400/20 text-red-200"}`}>
                {monthPct >= 0 ? <ArrowUpRight size={12} /> : <ArrowDownRight size={12} />}
                {monthPct >= 0 ? "+" : ""}
                {monthPct}%<span className="hidden sm:inline">&nbsp;vs mês passado</span>
              </span>
            )}
          </Kpi>
          <Kpi icon={<Repeat size={16} />} label="Receita recorrente / mês" value={money(mrrCents)}>
            {mrrSchoolsCents > 0 && <span className="text-[11px] text-white/60">{money(mrrSchoolsCents)} de escolas</span>}
          </Kpi>
          <Kpi icon={<Users size={16} />} label="Assinantes pagantes" value={String(payingPeople)}>
            {schoolsActive > 0 && (
              <span className="text-[11px] text-white/60">
                + {schoolsActive} {schoolsActive === 1 ? "escola" : "escolas"}
              </span>
            )}
          </Kpi>
          <Kpi icon={<AlertTriangle size={16} />} label="Precisam de atenção" value={String(attention)} alert={attention > 0}>
            <span className="text-[11px] text-white/60">atrasados, bloqueados ou aguardando</span>
          </Kpi>
        </div>

        <div className="grid gap-3 lg:grid-cols-3">
          {/* receita por mês */}
          <div className={`${glass} p-4 lg:col-span-2`}>
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <p className="text-[14px] font-bold text-white/80">Receita</p>
              <div className="flex items-center gap-3 text-[11px] text-white/60">
                <span className="inline-flex items-center gap-1">
                  <span className="h-2 w-2 rounded-full bg-lime" /> Recebido
                </span>
                <span className="inline-flex items-center gap-1">
                  <span className="w-3 border-t border-dashed border-white/60" /> Média {money(avg, true)}
                </span>
              </div>
            </div>
            <p className="mt-1 text-[30px] font-extrabold leading-none tracking-tight sm:text-[36px]">{money(total)}</p>
            <p className="mt-1 text-[12px] text-white/60">
              recebido em {period} meses · {aboveAvg} de {shown.length} acima da média
            </p>

            <div className="relative mt-4 h-44 sm:h-52">
              {/* linhas de grade */}
              {[1, 0.5, 0].map((f) => (
                <div key={f} className="absolute inset-x-0 flex items-center gap-2" style={{ top: `${(1 - f) * 100}%` }}>
                  <span className="w-12 shrink-0 -translate-y-1/2 text-right text-[10px] text-white/40">{money(top * f, true)}</span>
                  <span className="h-px flex-1 -translate-y-1/2 bg-white/[0.07]" />
                </div>
              ))}
              <div className="absolute inset-y-0 left-14 right-0">
                <svg viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" className="h-full w-full overflow-visible">
                  <defs>
                    <linearGradient id="dqec-area" x1="0" x2="0" y1="0" y2="1">
                      <stop offset="0%" stopColor="#7cc520" stopOpacity="0.45" />
                      <stop offset="100%" stopColor="#7cc520" stopOpacity="0" />
                    </linearGradient>
                  </defs>
                  {area && <path d={area} fill="url(#dqec-area)" />}
                  {avg > 0 && <line x1="0" x2={W} y1={avgY} y2={avgY} stroke="white" strokeOpacity="0.5" strokeDasharray="6 6" vectorEffect="non-scaling-stroke" />}
                  {line && <path d={line} fill="none" stroke="#9be03a" strokeWidth="2.5" strokeLinecap="round" vectorEffect="non-scaling-stroke" />}
                </svg>
                {last && (
                  <span
                    className="absolute h-3 w-3 -translate-x-1/2 -translate-y-1/2 rounded-full bg-lime ring-4 ring-lime/25"
                    style={{ left: `${(last[0] / W) * 100}%`, top: `${(last[1] / H) * 100}%` }}
                  />
                )}
              </div>
            </div>
            <div className="ml-14 mt-2 flex justify-between text-[10px] font-semibold capitalize text-white/50">
              {shown.map((p) => (
                <span key={p.key}>
                  <span className="sm:hidden">{period === 12 ? p.label.slice(0, 1) : p.label}</span>
                  <span className="hidden sm:inline">{p.label}</span>
                </span>
              ))}
            </div>
          </div>

          {/* vencimentos */}
          <div className={`${glass} p-4`}>
            <div className="mb-3 flex items-center justify-between">
              <p className="text-[14px] font-bold text-white/80">Próximos vencimentos</p>
              <span className="text-[11px] text-white/50">7 dias</span>
            </div>
            {due.length === 0 ? (
              <p className="rounded-xl bg-white/5 px-3 py-6 text-center text-[13px] text-white/60">Ninguém vence nos próximos 7 dias. 🎉</p>
            ) : (
              <div className="grid grid-cols-2 gap-2 lg:grid-cols-1 xl:grid-cols-2">
                {due.slice(0, 6).map((d) => (
                  <Link key={d.key} href={d.href} className="group rounded-xl bg-white/[0.07] p-3 ring-1 ring-white/10 transition hover:bg-white/[0.12]">
                    <p className={`flex items-center gap-1 text-[11px] font-semibold ${d.days < 0 ? "text-red-200" : d.days <= 2 ? "text-amber-200" : "text-white/60"}`}>
                      <CalendarClock size={11} />
                      {d.days < 0 ? `Venceu há ${-d.days} ${d.days === -1 ? "dia" : "dias"}` : d.days === 0 ? "Vence hoje" : `Vence em ${d.days} ${d.days === 1 ? "dia" : "dias"}`}
                    </p>
                    <p className="mt-1.5 truncate text-[14px] font-bold leading-tight">{d.name}</p>
                    <p className="truncate text-[11px] text-white/50">{d.detail}</p>
                    <p className="mt-2 text-[16px] font-extrabold">{money(d.cents)}</p>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="mt-3 grid gap-3 sm:grid-cols-3">
          {/* pagamentos em dia */}
          <div className={`${glass} flex items-center gap-4 p-4`}>
            <Ring value={onTimeRate} />
            <div>
              <p className="text-[14px] font-bold text-white/80">Pagamentos em dia</p>
              <p className="text-[12px] text-white/55">dos assinantes pagantes, quantos não estão atrasados</p>
            </div>
          </div>

          {/* mix de assinaturas */}
          <div className={`${glass} p-4`}>
            <p className="text-[14px] font-bold text-white/80">Mix de assinaturas</p>
            <p className="mt-1 text-[22px] font-extrabold leading-none">
              {mixTotal} <span className="text-[12px] font-semibold text-white/55">com acesso</span>
            </p>
            <div className="mt-3 flex h-3 gap-1 overflow-hidden rounded-full">
              {mixTotal === 0 ? (
                <span className="flex-1 bg-white/10" />
              ) : (
                mix.filter((m) => m.value > 0).map((m) => <span key={m.label} style={{ flexGrow: m.value, background: m.color }} className="rounded-sm" />)
              )}
            </div>
            <div className="mt-2.5 flex flex-wrap gap-x-3 gap-y-1 text-[11px] text-white/70">
              {mix.map((m) => (
                <span key={m.label} className="inline-flex items-center gap-1">
                  <span className="h-2 w-2 rounded-full" style={{ background: m.color }} />
                  {m.label} <b className="text-white">{m.value}</b>
                </span>
              ))}
            </div>
          </div>

          {/* novos cadastros */}
          <div className={`${glass} p-4`}>
            <div className="flex items-baseline justify-between">
              <p className="text-[14px] font-bold text-white/80">Novos cadastros</p>
              <p className="text-[22px] font-extrabold leading-none">{signupsTotal}</p>
            </div>
            <div className="mt-3 flex h-16 items-end gap-1">
              {shown.map((p) => (
                <div key={p.key} className="flex flex-1 flex-col items-center gap-1" title={`${p.label}: ${p.signups}`}>
                  <span
                    className={`w-full rounded-t-md ${p.key === shown[shown.length - 1]?.key ? "bg-lime" : "bg-white/25"}`}
                    style={{ height: `${Math.max(4, (p.signups / maxSignups) * 52)}px` }}
                  />
                </div>
              ))}
            </div>
            <div className="mt-1 flex gap-1 text-[9px] font-semibold capitalize text-white/45">
              {shown.map((p) => (
                <span key={p.key} className="flex-1 text-center">
                  {period === 12 ? p.label.slice(0, 1) : p.label}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

function Kpi({ icon, label, value, alert, children }: { icon: React.ReactNode; label: string; value: string; alert?: boolean; children?: React.ReactNode }) {
  return (
    <div className={`${glass} flex flex-col gap-1 p-3.5`}>
      <div className="flex items-center gap-2">
        <span className={`grid h-7 w-7 place-items-center rounded-full ${alert ? "bg-red-400/20 text-red-200" : "bg-lime/15 text-lime"}`}>{icon}</span>
        <p className="text-[12px] font-semibold leading-tight text-white/65">{label}</p>
      </div>
      <p className={`text-[22px] font-extrabold leading-tight tracking-tight sm:text-[24px] ${alert ? "text-red-200" : ""}`}>{value}</p>
      <div className="min-h-[18px]">{children}</div>
    </div>
  );
}

function Ring({ value }: { value: number | null }) {
  const r = 30;
  const c = 2 * Math.PI * r;
  const v = value ?? 0;
  return (
    <div className="relative h-20 w-20 shrink-0">
      <svg viewBox="0 0 80 80" className="h-full w-full -rotate-90">
        <circle cx="40" cy="40" r={r} fill="none" stroke="white" strokeOpacity="0.1" strokeWidth="8" />
        <circle cx="40" cy="40" r={r} fill="none" stroke="#7cc520" strokeWidth="8" strokeLinecap="round" strokeDasharray={`${(v / 100) * c} ${c}`} />
      </svg>
      <span className="absolute inset-0 grid place-items-center text-[18px] font-extrabold">{value === null ? "—" : `${value}%`}</span>
    </div>
  );
}
