/** Envio da correção pelo celular: tenta de novo quando a internet oscila e traduz os erros. */

const NET = /load failed|failed to fetch|networkerror|network request failed|the network connection was lost|timed? ?out|aborted|fetch failed|ecconnreset/i;

export function friendlyError(e: unknown): string {
  const m = e instanceof Error ? e.message : String(e ?? "");
  if (NET.test(m)) return "A internet falhou ao enviar. Confira a conexão e toque em Salvar correção de novo: nada foi perdido.";
  if (/jwt|session|sessão|not authenticated|401/i.test(m)) return "Sua sessão expirou. Entre de novo e salve outra vez.";
  if (/payload too large|413|entity too large/i.test(m)) return "A foto ficou grande demais para enviar. Tente de novo.";
  return m || "Não foi possível salvar.";
}

export const isNetworkError = (e: unknown) => NET.test(e instanceof Error ? e.message : String(e ?? ""));

/** Repete a tarefa quando o erro é de rede (até 3 vezes, esperando 1 s, 2 s e 4 s). */
export async function withRetry<T>(task: () => Promise<T>, tries = 4): Promise<T> {
  let last: unknown;
  for (let i = 0; i < tries; i++) {
    try {
      return await task();
    } catch (e) {
      last = e;
      if (!isNetworkError(e) || i === tries - 1) break;
      await new Promise((r) => setTimeout(r, 1000 * 2 ** i));
    }
  }
  throw last;
}

/** Comprovante menor para o envio (até 1600 px de largura, JPEG 0,8): sobe rápido mesmo no 4G. */
export async function compactProof(dataUrl: string, maxW = 1600, quality = 0.8): Promise<Blob> {
  const img = new Image();
  img.src = dataUrl;
  await img.decode();
  const s = Math.min(1, maxW / img.naturalWidth);
  const c = document.createElement("canvas");
  c.width = Math.round(img.naturalWidth * s);
  c.height = Math.round(img.naturalHeight * s);
  c.getContext("2d")!.drawImage(img, 0, 0, c.width, c.height);
  return await new Promise<Blob>((ok, bad) => c.toBlob((b) => (b ? ok(b) : bad(new Error("Não foi possível preparar a foto."))), "image/jpeg", quality));
}

/** Grava a nota pela rota da correção. */
export async function postCorrection(assessmentId: string, body: unknown): Promise<{ ok: true; score: number } | { ok: false; error: string }> {
  const r = await fetch(`/api/correcao/${assessmentId}/salvar`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body),
    cache: "no-store",
  });
  if (r.status === 401 || r.status === 403) throw new Error("401 session");
  let j: { ok: boolean; score?: number; error?: string };
  try {
    j = await r.json();
  } catch {
    throw new Error(r.ok ? "Resposta inválida do servidor." : `Load failed (${r.status})`);
  }
  return j.ok ? { ok: true, score: j.score as number } : { ok: false, error: j.error ?? "Não foi possível salvar." };
}
