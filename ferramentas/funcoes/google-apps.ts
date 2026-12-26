// "Continuar com o Google" dos outros apps (Moneta, Deixa que eu Corrijo, Academia Capita e Liberae).
// Usa o mesmo cliente Google da Mentoria (so nome e e-mail). Caminho: app -> aqui -> Google -> youtube-oauth -> entrar-google -> aqui -> app.
// O app sorteia um codigo secreto (v), guarda no aparelho e manda so o SHA-256 dele (n). O bilhete que volta (c) e cifrado,
// vale 2 minutos e so abre com o v do aparelho que comecou o pedido.
const VOLTA = "https://uhnslcxmvykrertwxpvk.supabase.co/functions/v1/youtube-oauth";
const APPS: Record<string, { sites: string[]; volta: string; erro: string }> = {
  moneta: { sites: ["https://meu-moneta.vercel.app", "https://moneta-fillipe5.vercel.app"], volta: "/auth/google/volta?c=", erro: "/auth/google/volta?erro=" },
  corrijo: { sites: ["https://deixa-que-eu-corrijo.vercel.app"], volta: "/auth/google/volta?c=", erro: "/auth/google/volta?erro=" },
  capita: { sites: ["https://academia-zaika-capita.vercel.app"], volta: "/auth/google/volta?c=", erro: "/auth/google/volta?erro=" },
  liberae: { sites: ["https://liberae.vercel.app"], volta: "/#google=", erro: "/#google-erro=" },
};
const ID = (Deno.env.get("YT_CLIENT_ID") ?? "").trim(), SECRET = (Deno.env.get("YT_CLIENT_SECRET") ?? "").trim();
const te = new TextEncoder(), td = new TextDecoder();
const b64 = (b: Uint8Array) => btoa(Array.from(b, (x) => String.fromCharCode(x)).join("")).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const de64 = (s: string) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), (x) => x.charCodeAt(0));
const sha = async (s: string) => new Uint8Array(await crypto.subtle.digest("SHA-256", te.encode(s)));
const hex = (b: Uint8Array) => Array.from(b, (x) => x.toString(16).padStart(2, "0")).join("");
const chave = async () => crypto.subtle.importKey("raw", await sha("google-apps|" + SECRET), "AES-GCM", false, ["encrypt", "decrypt"]);
async function fechar(o: unknown) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const d = new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, await chave(), te.encode(JSON.stringify(o))));
  const t = new Uint8Array(12 + d.length); t.set(iv); t.set(d, 12); return b64(t);
}
async function abrir(s: string) {
  const t = de64(s);
  return JSON.parse(td.decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv: t.slice(0, 12) }, await chave(), t.slice(12))));
}
const vai = (u: string) => new Response(null, { status: 302, headers: { Location: u, "Cache-Control": "no-store", "Referrer-Policy": "no-referrer" } });
const cors = (req: Request) => {
  const o = req.headers.get("origin") ?? "";
  return { "Cache-Control": "no-store", "Content-Type": "application/json", Vary: "Origin", ...(APPS.liberae.sites.includes(o) ? { "Access-Control-Allow-Origin": o, "Access-Control-Allow-Headers": "content-type" } : {}) };
};

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(req) });
  // o app troca o bilhete pela identidade confirmada
  if (req.method === "POST") {
    const nao = (s = 400) => new Response(JSON.stringify({ erro: "invalido" }), { status: s, headers: cors(req) });
    try {
      const { app, c, v } = await req.json();
      if (typeof c !== "string" || typeof v !== "string" || c.length > 8000 || v.length > 200) return nao();
      const b = await abrir(c);
      if (b.app !== app || b.exp < Date.now() || b.n !== hex(await sha(v))) return nao();
      return new Response(JSON.stringify({ id_token: b.t, access_token: b.a, email: b.email, nome: b.nome }), { headers: cors(req) });
    } catch { return nao(); }
  }
  const q = new URL(req.url).searchParams;
  // ida
  const app = q.get("app");
  if (app) {
    const n = q.get("n") ?? "", s = q.get("s") === "1" ? 1 : 0;
    if (!Object.hasOwn(APPS, app) || !APPS[app].sites[s] || !/^[0-9a-f]{64}$/.test(n)) return new Response("Pedido inválido.", { status: 400 });
    const u = new URL("https://accounts.google.com/o/oauth2/v2/auth");
    u.search = new URLSearchParams({ client_id: ID, redirect_uri: VOLTA, response_type: "code", scope: "openid email profile", prompt: "select_account", state: `g.app.${app}.${s}.${n}` }).toString();
    return vai(u.toString());
  }
  // volta
  const m = /^g\.app\.([a-z]+)\.([01])\.([0-9a-f]{64})$/.exec(q.get("state") ?? "");
  const a = m && Object.hasOwn(APPS, m[1]) ? APPS[m[1]] : null, site = a?.sites[+m![2]];
  if (!m || !a || !site) return new Response("Abra o app e toque em Continuar com o Google.", { status: 400, headers: { "Content-Type": "text/plain; charset=utf-8" } });
  const erro = (c: string) => vai(site + a.erro + c);
  try {
    const code = q.get("code");
    if (!code) return erro(q.get("error") === "access_denied" ? "cancelou" : "falhou");
    const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", signal: AbortSignal.timeout(12000),
      body: new URLSearchParams({ code, client_id: ID, client_secret: SECRET, redirect_uri: VOLTA, grant_type: "authorization_code" }) });
    const t = await r.json().catch(() => ({}));
    if (!r.ok || !t.id_token) { console.error("token", r.status, t.error); return erro("falhou"); }
    // o id_token veio direto do Google por HTTPS: basta ler e conferir para quem foi emitido
    const c = JSON.parse(td.decode(de64(t.id_token.split(".")[1])));
    if (c.aud !== ID || !["https://accounts.google.com", "accounts.google.com"].includes(c.iss) || c.exp * 1000 < Date.now()) { console.error("id_token recusado"); return erro("falhou"); }
    const email = String(c.email || "").toLowerCase();
    if (!email || c.email_verified !== true) return erro("email");
    return vai(site + a.volta + await fechar({ app: m[1], n: m[3], t: t.id_token, a: t.access_token, email, nome: String(c.name || "").slice(0, 80), exp: Date.now() + 120000 }));
  } catch (e) { console.error((e as Error)?.name); return erro("falhou"); }
});
