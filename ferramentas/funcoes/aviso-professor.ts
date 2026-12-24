// Aviso no iPad do professor (Web Push), mesmo com o app fechado.
// verify_jwt desligado: "avisar" vem do banco com um segredo; o resto confere login e papel de professor aqui dentro.
import { createClient } from "npm:@supabase/supabase-js@2";
import webpush from "npm:web-push@3.6.7";

const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false, autoRefreshToken: false } });
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const j = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json", "Cache-Control": "no-store" } });

// as chaves nascem aqui no primeiro uso e ficam em aviso_config, que ninguem le pelo app
async function config() {
  const ler = async () => { const { data, error } = await db.from("aviso_config").select("*").eq("id", 1).single(); if (error) throw error; return data; };
  let c = await ler();
  if (!c.publica) {
    const k = webpush.generateVAPIDKeys();
    const { error } = await db.from("aviso_config").update({ publica: k.publicKey, privada: k.privateKey }).eq("id", 1).is("publica", null);
    if (error) throw error;
    c = await ler();
  }
  return c;
}

async function enviar(c: any, msg: { titulo: string; texto: string }, so?: string) {
  let q = db.from("aviso_aparelhos").select("endpoint,p256dh,auth");
  if (so) q = q.eq("endpoint", so);
  const { data, error } = await q;
  if (error) throw error;
  const r = await Promise.all((data || []).map(async (a) => {
    try {
      const d = webpush.generateRequestDetails({ endpoint: a.endpoint, keys: { p256dh: a.p256dh, auth: a.auth } }, JSON.stringify(msg),
        { TTL: 86400, urgency: "high", vapidDetails: { subject: "https://mentoria-pas.vercel.app", publicKey: c.publica, privateKey: c.privada } });
      const h = { ...d.headers } as Record<string, any>; delete h["Content-Length"];
      const x = await fetch(d.endpoint, { method: "POST", headers: h, body: d.body as any, signal: AbortSignal.timeout(10000) });
      if (x.status === 404 || x.status === 410) await db.from("aviso_aparelhos").delete().eq("endpoint", a.endpoint);
      else if (!x.ok) console.error("push", x.status, (await x.text()).slice(0, 200));
      return x.status;
    } catch (e) { console.error("push", e); return 0; }
  }));
  return { enviados: r.filter((s) => s >= 200 && s < 300).length, respostas: r };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return j({ erro: "Método não aceito." }, 405);
  try {
    const b: any = await req.json().catch(() => ({}));
    const c = await config();
    if (b.acao === "avisar") {
      if (req.headers.get("x-segredo") !== c.segredo) return j({ erro: "Não autorizado." }, 401);
      const { data: p, error } = await db.from("perfis").select("nome").eq("id", String(b.aluno || "")).maybeSingle();
      if (error) throw error;
      const nome = (p?.nome || "").trim().slice(0, 60) || "Um aluno";
      return j(await enviar(c, { titulo: "Pedido de nova senha", texto: nome + " esqueceu a senha. Toque para enviar outra." }));
    }
    const { data: u } = await db.auth.getUser((req.headers.get("Authorization") || "").replace(/^Bearer /i, ""));
    if (!u?.user) return j({ erro: "Entre na sua conta." }, 401);
    const { data: eu, error: e0 } = await db.from("perfis").select("papel").eq("id", u.user.id).maybeSingle();
    if (e0) throw e0;
    if (eu?.papel !== "professor") return j({ erro: "Somente o professor pode fazer isso." }, 403);
    if (b.acao === "chave") return j({ chave: c.publica });
    const s = b.aparelho || {}, fim = String(s.endpoint || "");
    if (!fim.startsWith("https://") || fim.length > 1000) return j({ erro: "Aparelho não reconhecido." }, 400);
    if (b.acao === "ligar") {
      const { error } = await db.from("aviso_aparelhos").upsert({ endpoint: fim, p256dh: String(s.keys?.p256dh || ""), auth: String(s.keys?.auth || ""), user_id: u.user.id });
      if (error) throw error;
      return j({ ok: true });
    }
    if (b.acao === "desligar") {
      const { error } = await db.from("aviso_aparelhos").delete().eq("endpoint", fim);
      if (error) throw error;
      return j({ ok: true });
    }
    if (b.acao === "testar") {
      const r = await enviar(c, { titulo: "Avisos ligados", texto: "É assim que você vai saber quando um aluno pedir nova senha." }, fim);
      return r.enviados ? j({ ok: true }) : j({ erro: "O aviso não saiu. Desligue e ligue os avisos de novo." }, 502);
    }
    return j({ erro: "Ação desconhecida." }, 400);
  } catch (e) { console.error(e); return j({ erro: "Não foi possível concluir agora. Tente de novo." }, 500); }
});
