// Liga "Entrar com Google" no Supabase dos apps que a chave SUPABASE_ACCESS_TOKEN alcança (autorizado pelo Fillipe em 25/12/2026).
// Só mexe no provedor Google; não mostra chaves nem dados (o registro deste repositório é público).
const TOKEN = process.env.SUPABASE_ACCESS_TOKEN;
const CLIENTE = "660411378863-b5qdtomdrgufdqtoc6957noidelfh2so.apps.googleusercontent.com";
const APPS = { zmppqzcngtoukzydexbp: "Deixa que eu Corrijo", wwvtprykdduxqagppadz: "Academia Capita", wmwthrxlamdwgervkiir: "Liberaê" };
if (!TOKEN) { console.log("Sem SUPABASE_ACCESS_TOKEN."); process.exit(1); }
for (const [ref, nome] of Object.entries(APPS)) {
  const url = `https://api.supabase.com/v1/projects/${ref}/config/auth`;
  const h = { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" };
  const antes = await fetch(url, { headers: h });
  if (!antes.ok) { console.log(`${nome}: a chave não alcança (${antes.status})`); continue; }
  const a = await antes.json();
  if (a.external_google_enabled) { console.log(`${nome}: já estava ligado`); continue; }
  if (a.external_google_client_id && a.external_google_client_id !== CLIENTE) { console.log(`${nome}: já tem outro cliente Google; não mexi`); continue; }
  const r = await fetch(url, { method: "PATCH", headers: h, body: JSON.stringify({ external_google_enabled: true, external_google_client_id: CLIENTE }) });
  const j = await r.json().catch(() => ({}));
  console.log(`${nome}: ${r.ok && j.external_google_enabled ? "LIGADO" : `não ligou (${r.status}) ${String(j.message ?? "").slice(0, 200)}`}`);
}
