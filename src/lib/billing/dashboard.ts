/** Números do painel da aba Gestão (lógica pura, testável). */
import { PLANS, type PlanId } from "./plans";

export interface PaymentChange {
  action: string;
  at: string;
  undone?: boolean;
  before?: { plan?: string } | null;
}

export interface MonthPoint {
  key: string; // yyyy-mm
  label: string; // "dez"
  cents: number;
  payments: number;
  signups: number;
}

const MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];

/** "2026-12" no fuso de Brasília. */
export function monthKey(iso: string | Date): string {
  const d = typeof iso === "string" ? new Date(iso) : iso;
  const p = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Sao_Paulo", year: "numeric", month: "2-digit" }).formatToParts(d);
  return `${p.find((x) => x.type === "year")!.value}-${p.find((x) => x.type === "month")!.value}`;
}

/** Últimos `n` meses terminando no mês de `now` (mais antigo primeiro). */
export function lastMonths(n: number, now = new Date()): string[] {
  const [y, m] = monthKey(now).split("-").map(Number);
  const out: string[] = [];
  for (let i = n - 1; i >= 0; i--) {
    const t = y * 12 + (m - 1) - i;
    out.push(`${Math.floor(t / 12)}-${String((t % 12) + 1).padStart(2, "0")}`);
  }
  return out;
}

/** Valor de um "+30 dias": o preço do plano que a pessoa tinha na hora. */
export function paymentCents(c: PaymentChange): number {
  const plan = c.before?.plan as PlanId | undefined;
  return plan && PLANS[plan] ? PLANS[plan].cents : PLANS.professor.cents;
}

/** `extra` = pagamentos com valor já conhecido (ex.: escolas). */
export function monthlySeries(changes: PaymentChange[], signups: string[], months: string[], extra: { at: string; cents: number }[] = []): MonthPoint[] {
  const map = new Map(months.map((k) => [k, { key: k, label: MESES[Number(k.slice(5)) - 1], cents: 0, payments: 0, signups: 0 }]));
  for (const c of changes) {
    if (c.action !== "pagou" || c.undone) continue;
    const p = map.get(monthKey(c.at));
    if (p) {
      p.cents += paymentCents(c);
      p.payments += 1;
    }
  }
  for (const e of extra) {
    const p = map.get(monthKey(e.at));
    if (p) {
      p.cents += e.cents;
      p.payments += 1;
    }
  }
  for (const s of signups) {
    const p = map.get(monthKey(s));
    if (p) p.signups += 1;
  }
  return [...map.values()];
}

/** Variação em % (null quando o mês anterior foi zero). */
export function pctChange(now: number, before: number): number | null {
  if (!before) return null;
  return Math.round(((now - before) / before) * 100);
}

/** Caminho SVG suave (curva) passando pelos pontos. */
export function smoothPath(pts: [number, number][]): string {
  if (!pts.length) return "";
  let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
  for (let i = 1; i < pts.length; i++) {
    const [x0, y0] = pts[i - 1];
    const [x1, y1] = pts[i];
    const cx = (x0 + x1) / 2;
    d += ` C${cx.toFixed(1)},${y0.toFixed(1)} ${cx.toFixed(1)},${y1.toFixed(1)} ${x1.toFixed(1)},${y1.toFixed(1)}`;
  }
  return d;
}

/** Topo "redondo" do eixo (ex.: 137 → 150; 2300 → 2500). */
export function niceMax(v: number): number {
  if (v <= 0) return 100;
  const p = 10 ** Math.floor(Math.log10(v));
  for (const s of [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10]) if (s * p >= v) return s * p;
  return 10 * p;
}
