/**
 * Aplica no Supabase as atualizações novas de supabase/migrations (roda no GitHub Actions).
 * Usa a chave de acesso da conta (secret SUPABASE_ACCESS_TOKEN) e a API do Supabase:
 * ninguém precisa abrir o SQL Editor nem reconectar nada.
 *
 * Controle: tabela public._app_migrations guarda o que já foi aplicado. Na primeira vez,
 * as atualizações até BASELINE (já rodadas à mão antes) só são registradas, sem rodar de novo.
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const TOKEN = process.env.SUPABASE_ACCESS_TOKEN;
const BASELINE = process.env.BASELINE ?? "0029";
const DIR = "supabase/migrations";
const API = "https://api.supabase.com/v1";

if (!TOKEN) {
  console.log("SUPABASE_ACCESS_TOKEN não configurado: nada a fazer.");
  process.exit(0);
}

async function api(path, init = {}) {
  const res = await fetch(API + path, {
    ...init,
    headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json", "User-Agent": "github-actions", ...(init.headers ?? {}) },
  });
  const text = await res.text();
  if (!res.ok) throw new Error(`${res.status} ${path}: ${text.slice(0, 500)}`);
  return text ? JSON.parse(text) : null;
}

async function findRef() {
  if (process.env.SUPABASE_PROJECT_REF) return process.env.SUPABASE_PROJECT_REF;
  const projects = await api("/projects");
  const ok = projects.filter((p) => p.status === "ACTIVE_HEALTHY");
  // o projeto deste app tem a tabela de avaliações; testa cada um
  const errs = [];
  for (const p of ok.length ? ok : projects) {
    try {
      const r = await api(`/projects/${p.id}/database/query`, {
        method: "POST",
        body: JSON.stringify({ query: "select to_regclass('public.assessments') is not null as ok" }),
      });
      if (r?.[0]?.ok) return p.id;
      const t = await api(`/projects/${p.id}/database/query`, {
        method: "POST",
        body: JSON.stringify({ query: "select string_agg(table_name, ',' order by table_name) as t from information_schema.tables where table_schema = 'public'" }),
      });
      errs.push(`${p.name} (${p.id}, org ${p.organization_id}): tabelas = ${String(t?.[0]?.t ?? "nenhuma").slice(0, 300)}`);
    } catch (e) {
      errs.push(`${p.name} [${p.status}]: ${String(e.message).slice(0, 200)}`);
    }
  }
  throw new Error(`Não achei o projeto do app. ${errs.join(" | ")}`);
}

try {
  const ref = await findRef();
  const sql = (query) => api(`/projects/${ref}/database/query`, { method: "POST", body: JSON.stringify({ query }) });
  console.log("Projeto:", ref);

  await sql(`create table if not exists public._app_migrations (name text primary key, applied_at timestamptz not null default now());
  alter table public._app_migrations enable row level security;
  revoke all on public._app_migrations from anon, authenticated;`);

  const files = readdirSync(DIR).filter((f) => /^\d{4}_.+\.sql$/.test(f)).sort();
  let done = new Set((await sql("select name from public._app_migrations")).map((r) => r.name));

  if (done.size === 0) {
    const base = files.filter((f) => f.slice(0, 4) <= BASELINE);
    if (base.length) {
      const values = base.map((f) => `('${f.replace(/'/g, "''")}')`).join(",");
      await sql(`insert into public._app_migrations (name) values ${values} on conflict do nothing`);
      console.log(`Registradas como já aplicadas (até ${BASELINE}): ${base.length}`);
      done = new Set(base);
    }
  }

  const pending = files.filter((f) => !done.has(f));
  if (!pending.length) console.log("Banco em dia.");
  for (const f of pending) {
    console.log("Aplicando", f, "…");
    await sql(readFileSync(join(DIR, f), "utf8"));
    await sql(`insert into public._app_migrations (name) values ('${f.replace(/'/g, "''")}') on conflict do nothing`);
    console.log("OK", f);
  }
} catch (e) {
  const msg = String(e instanceof Error ? e.message : e).replace(/\s+/g, " ").slice(0, 900);
  console.log(`::error title=Atualizar banco::${msg}`);
  process.exit(1);
}
