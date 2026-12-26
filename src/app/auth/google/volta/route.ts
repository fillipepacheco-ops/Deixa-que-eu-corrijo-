import { NextResponse, type NextRequest } from "next/server";
import { createClient } from "@/lib/supabase/server";
import { caminhoInterno, GOOGLE_APP, GOOGLE_COOKIE, GOOGLE_PORTEIRO } from "@/lib/google-login";

export const dynamic = "force-dynamic";

/** Volta do Google: só vale no aparelho que começou o pedido (cookie). */
export async function GET(request: NextRequest) {
  const url = new URL(request.url);
  const ir = (caminho: string) => {
    const res = NextResponse.redirect(new URL(caminho, url.origin));
    res.cookies.set(GOOGLE_COOKIE, "", { path: "/auth/google", maxAge: 0 });
    res.headers.set("Cache-Control", "no-store");
    return res;
  };
  const [v, destino] = (request.cookies.get(GOOGLE_COOKIE)?.value ?? "").split("|");
  const c = url.searchParams.get("c");
  const erro = url.searchParams.get("erro");
  if (erro) return ir(`/login?erro=google-${/^[a-z]+$/.test(erro) ? erro : "falhou"}`);
  if (!c || !v) return ir("/login?erro=google-falhou");
  try {
    const r = await fetch(GOOGLE_PORTEIRO, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ app: GOOGLE_APP, c, v }),
      cache: "no-store",
      signal: AbortSignal.timeout(12000),
    });
    const j = (await r.json()) as { id_token?: string; access_token?: string };
    if (!r.ok || !j.id_token) return ir("/login?erro=google-falhou");
    const supabase = await createClient();
    const { data, error } = await supabase.auth.signInWithIdToken({ provider: "google", token: j.id_token, access_token: j.access_token });
    if (error || !data.user) {
      console.error("google", error?.message);
      return ir("/login?erro=google-falhou");
    }
    // conta que acabou de nascer pelo Google: falta só o WhatsApp, que o cadastro comum pede
    if (Date.now() - Date.parse(data.user.created_at) < 10 * 60 * 1000) {
      const { data: sub } = await supabase.from("subscriptions").select("phone").eq("user_id", data.user.id).maybeSingle();
      if (sub && !sub.phone) return ir(`/bem-vindo?next=${encodeURIComponent(caminhoInterno(destino))}`);
    }
    return ir(caminhoInterno(destino));
  } catch (e) {
    console.error("google", (e as Error).name);
    return ir("/login?erro=google-falhou");
  }
}
