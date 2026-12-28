// "Continuar com o Google" da Mentoria PAS.
// Usa o cliente Google que ja existe (YT_CLIENT_ID), so com nome e e-mail. A volta do Google cai em youtube-oauth,
// o unico endereco cadastrado la, que repassa para ca quando o state comeca com "g.".
import { createClient } from "npm:@supabase/supabase-js@2";

const BASE = "https://uhnslcxmvykrertwxpvk.supabase.co/functions/v1/";
const VOLTA = BASE + "youtube-oauth";
const SITES = ["https://mentoria-pas.vercel.app", "https://mentoria-pas-fillipe5.vercel.app"];
const ID = (Deno.env.get("YT_CLIENT_ID") ?? "").trim(), SECRET = (Deno.env.get("YT_CLIENT_SECRET") ?? "").trim();
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false, autoRefreshToken: false } });
const vai = (u: string) => new Response(null, { status: 302, headers: { Location: u, "Cache-Control": "no-store", "Referrer-Policy": "no-referrer" } });

Deno.serve(async (req) => {
  const q = new URL(req.url).searchParams;
  // ida: n = codigo sorteado no aparelho, conferido pelo app na volta
  const n = q.get("n");
  if (n) {
    if (!/^[\w-]{20,60}$/.test(n)) return new Response("Pedido inválido.", { status: 400 });
    const u = new URL("https://accounts.google.com/o/oauth2/v2/auth");
    u.search = new URLSearchParams({ client_id: ID, redirect_uri: VOLTA, response_type: "code", scope: "openid email profile", prompt: "select_account", state: "g." + (q.get("s") === "1" ? 1 : 0) + "." + n }).toString();
    return vai(u.toString());
  }
  // volta dos outros apps (Moneta, Deixa que eu Corrijo, Academia Capita, Liberae): repassa para google-apps
  if ((q.get("state") || "").startsWith("g.app.")) {
    const p = new URLSearchParams();
    for (const c of ["state", "code", "error"]) if (q.get(c)) p.set(c, q.get(c)!);
    return vai(BASE + "google-apps?" + p);
  }
  const m = /^g\.([01])\.([\w-]{20,60})$/.exec(q.get("state") || "");
  if (!m) return new Response("Abra a Mentoria PAS e toque em Continuar com o Google.", { status: 400, headers: { "Content-Type": "text/plain; charset=utf-8" } });
  const site = SITES[+m[1]], erro = (c: string) => vai(site + "/#google-erro=" + c);
  try {
    const code = q.get("code");
    if (!code) return erro(q.get("error") === "access_denied" ? "cancelou" : "falhou");
    const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", signal: AbortSignal.timeout(12000),
      body: new URLSearchParams({ code, client_id: ID, client_secret: SECRET, redirect_uri: VOLTA, grant_type: "authorization_code" }) });
    const t: any = await r.json().catch(() => ({}));
    if (!r.ok || !t.id_token) { console.error("token", r.status, t.error); return erro("falhou"); }
    // o id_token veio direto do Google por HTTPS: basta ler e conferir para quem foi emitido
    const c = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(t.id_token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")), (x) => x.charCodeAt(0))));
    if (c.aud !== ID || !["https://accounts.google.com", "accounts.google.com"].includes(c.iss) || c.exp * 1000 < Date.now()) { console.error("id_token recusado"); return erro("falhou"); }
    const email = String(c.email || "").toLowerCase();
    if (!email || c.email_verified !== true) return erro("email");

    const novo = await db.auth.admin.createUser({ email, email_confirm: true, user_metadata: { nome: String(c.name || "").slice(0, 80) } });
    if (novo.error && novo.error.code !== "email_exists") throw novo.error;
    const { data: l, error } = await db.auth.admin.generateLink({ type: "magiclink", email });
    if (error || !l?.properties?.hashed_token) throw error || new Error("sem token");
    const { data: p, error: e2 } = await db.from("perfis").select("papel").eq("id", l.user!.id).maybeSingle();
    if (e2) throw e2;
    // na conta do professor, so e-mail que o proprio Google administra
    if (p?.papel === "professor" && !email.endsWith("@gmail.com") && !c.hd) return erro("professor");
    return vai(site + "/#google=" + l.properties.hashed_token + "." + m[2]);
  } catch (e) { console.error(e); return erro("falhou"); }
});
