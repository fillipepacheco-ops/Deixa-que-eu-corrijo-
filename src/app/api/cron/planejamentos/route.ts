import { NextResponse } from "next/server";
import { createClient as createPlain } from "@supabase/supabase-js";
import { SUPABASE_KEY, SUPABASE_URL } from "@/lib/supabase/env";
import type { PlanContent, TemplateInfo } from "@/lib/planning/types";
import { docTitle, periodOf, todayBR } from "@/lib/planning/schedule";
import { fileNameFor, sendPlanEmail, splitEmails } from "@/lib/planning/email";
import { b64ToBytes, generateContents, renderPlanPdf, withDefaults, type DocRow, type RoutineRow } from "@/services/planning-data";

export const runtime = "nodejs";
export const maxDuration = 300;

/**
 * Envio automático (Vercel Cron, todo dia de manhã): monta e manda por e-mail
 * os planejamentos cuja data de envio chegou. Usa o rascunho editado, se houver.
 */
export async function GET(request: Request) {
  const secret = process.env.CRON_SECRET;
  if (!secret || request.headers.get("authorization") !== `Bearer ${secret}`) {
    return NextResponse.json({ error: "não autorizado" }, { status: 401 });
  }
  const supabase = createPlain(SUPABASE_URL, SUPABASE_KEY, { auth: { persistSession: false } });
  const today = todayBR();
  const { data, error } = await supabase.rpc("plan_cron_due", { p_key: secret, p_today: today });
  if (error) return NextResponse.json({ error: error.message }, { status: 500 });

  type Due = { routine: RoutineRow; template: { pdf_base64: string; info: TemplateInfo; name: string }; owner_email: string | null; doc: DocRow | null };
  const due = (data ?? []) as Due[];
  const report: { routine: string; ok: boolean; info: string }[] = [];

  for (const item of due) {
    const r = item.routine;
    const p = periodOf(r.next_send, r.interval_days);
    const title = docTitle(p.from, p.to);
    let contents: PlanContent[] = item.doc?.contents?.length ? item.doc.contents : [];
    let ok = false;
    let info = "";
    try {
      if (!contents.length) {
        contents = (await generateContents(r.lessons, p.from, p.to, withDefaults(r.defaults), r.group_mode, item.template.info, r.use_ai)).contents;
      }
      if (!contents.length) {
        ok = true; // período sem aulas (férias, provas): nada a mandar, segue para o próximo
        info = "sem aulas no período";
      } else {
        const pdf = await renderPlanPdf(b64ToBytes(item.template.pdf_base64), item.template.info, contents);
        const sent = await sendPlanEmail({
          to: splitEmails(r.emails),
          replyTo: item.owner_email,
          teacher: contents[0]?.professor ?? "",
          title,
          filename: fileNameFor(title),
          pdf,
        });
        ok = sent.ok;
        info = sent.ok ? r.emails : sent.error;
      }
    } catch (e) {
      info = e instanceof Error ? e.message : "erro";
    }
    await supabase.rpc("plan_cron_done", {
      p_key: secret,
      p_routine: r.id,
      p_from: p.from,
      p_to: p.to,
      p_title: title,
      p_contents: contents,
      p_ok: ok,
      p_sent_to: ok ? info : null,
      p_error: ok ? null : info,
    });
    report.push({ routine: r.id, ok, info });
  }
  return NextResponse.json({ today, sent: report });
}
