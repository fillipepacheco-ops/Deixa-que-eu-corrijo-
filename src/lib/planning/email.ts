/** Envio do planejamento por e-mail (Resend), com o PDF anexado. */

export const emailReady = () => Boolean(process.env.RESEND_API_KEY);

export function splitEmails(s: string): string[] {
  return [...new Set(s.split(/[\s,;]+/).map((e) => e.trim().toLowerCase()).filter((e) => /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e)))];
}

export async function sendPlanEmail(opts: {
  to: string[];
  replyTo?: string | null;
  teacher: string;
  title: string;
  filename: string;
  pdf: Uint8Array;
  note?: string;
}): Promise<{ ok: true } | { ok: false; error: string }> {
  const key = process.env.RESEND_API_KEY;
  if (!key) return { ok: false, error: "O envio por e-mail ainda não foi ativado no app." };
  if (!opts.to.length) return { ok: false, error: "Nenhum e-mail de destino cadastrado." };
  const from = process.env.PLAN_EMAIL_FROM || "Deixa que eu Corrijo <onboarding@resend.dev>";
  const teacher = opts.teacher || "o(a) professor(a)";
  const html = `<p>Olá!</p>
<p>Segue em anexo o <b>${escapeHtml(opts.title)}</b> de ${escapeHtml(teacher)}.</p>
${opts.note ? `<p>${escapeHtml(opts.note)}</p>` : ""}
<p style="color:#667">Enviado pelo app Deixa que eu Corrijo.</p>`;
  let pdfB64 = "";
  for (let i = 0; i < opts.pdf.length; i += 0x8000) pdfB64 += String.fromCharCode(...opts.pdf.subarray(i, i + 0x8000));
  pdfB64 = btoa(pdfB64);
  try {
    const res = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        from,
        to: opts.to,
        reply_to: opts.replyTo || undefined,
        subject: `${opts.title} – ${teacher}`,
        html,
        attachments: [{ filename: opts.filename, content: pdfB64 }],
      }),
      signal: AbortSignal.timeout(30000),
    });
    if (!res.ok) {
      const t = await res.text();
      return { ok: false, error: `O e-mail não foi enviado (${res.status}): ${t.slice(0, 200)}` };
    }
    return { ok: true };
  } catch (e) {
    return { ok: false, error: e instanceof Error ? e.message : "Falha ao enviar o e-mail." };
  }
}

function escapeHtml(s: string) {
  return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
}

export const fileNameFor = (title: string) =>
  title
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^\w\s-]/g, " ")
    .trim()
    .replace(/\s+/g, "_") + ".pdf";
