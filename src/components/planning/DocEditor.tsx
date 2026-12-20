"use client";

import { useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import { ChevronDown, Download, Eye, Mail, MessageCircle, Save, Sparkles } from "lucide-react";
import { buttonClass } from "@/components/ui/button";
import { PLAN_LABELS, type PlanContent, type PlanKey } from "@/lib/planning/types";
import { fileNameFor } from "@/lib/planning/email";
import { improveDoc, markDocSent, saveDoc, sendDocEmail } from "@/services/planning";
import { DeleteButton } from "./DeleteButton";

const LISTS: PlanKey[] = ["competencias", "habilidades", "objetivos", "criterios"];
const LONG: PlanKey[] = ["objeto", "fixacao", "tarefa", "mensagem", "tema"];
const ORDER: PlanKey[] = [
  "data", "professor", "serie", "turma", "disciplina", "bimestre", "tempo", "livro", "paginas", "tema", "objeto",
  "competencias", "habilidades", "objetivos", "recursos", "recursosOutros", "fixacao", "avaliacao", "criterios", "tarefa", "mensagem", "escola",
];

export function DocEditor({
  doc,
  keys,
  options,
  defaultEmails,
  whatsapp,
  emailReady,
}: {
  doc: { id: string; title: string; status: string; sentTo: string | null; contents: PlanContent[] };
  keys: PlanKey[];
  options: { recursos: string[]; avaliacao: string[] };
  defaultEmails: string;
  whatsapp: string;
  emailReady: boolean;
}) {
  const router = useRouter();
  const [contents, setContents] = useState<PlanContent[]>(doc.contents);
  const [open, setOpen] = useState(0);
  const [dirty, setDirty] = useState(false);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [emails, setEmails] = useState(defaultEmails);
  const [pending, start] = useTransition();
  const [busy, setBusy] = useState("");
  const shown = ORDER.filter((k) => keys.includes(k) || k === "tema" || k === "objeto");

  const update = (i: number, k: PlanKey, v: string | string[]) => {
    setContents((cs) => cs.map((c, j) => (j === i ? { ...c, [k]: v } : c)));
    setDirty(true);
  };

  async function ensureSaved() {
    if (!dirty) return true;
    const r = await saveDoc(doc.id, contents);
    if ("error" in r && r.error) {
      setMsg({ ok: false, text: r.error });
      return false;
    }
    setDirty(false);
    return true;
  }

  const act = (key: string, fn: () => Promise<void>) => {
    setBusy(key);
    setMsg(null);
    start(async () => {
      try {
        await fn();
      } finally {
        setBusy("");
      }
    });
  };

  const pdfUrl = `/api/planejamento/${doc.id}/pdf`;
  const shareText = `${doc.title}${contents[0]?.professor ? ` – ${contents[0].professor}` : ""}`;

  async function shareWhatsApp() {
    if (!(await ensureSaved())) return;
    const res = await fetch(pdfUrl, { cache: "no-store" });
    if (!res.ok) {
      setMsg({ ok: false, text: "Não consegui gerar o PDF." });
      return;
    }
    const blob = await res.blob();
    const file = new File([blob], fileNameFor(doc.title), { type: "application/pdf" });
    const nav = navigator as Navigator & { canShare?: (d: ShareData) => boolean };
    if (nav.canShare?.({ files: [file] })) {
      try {
        await nav.share({ files: [file], title: doc.title, text: shareText });
        await markDocSent(doc.id, "WhatsApp");
        setMsg({ ok: true, text: "Pronto! Escolha a coordenação no WhatsApp." });
        router.refresh();
      } catch {
        /* cancelou */
      }
      return;
    }
    // computador: baixa o PDF e abre o WhatsApp para anexar
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = file.name;
    a.click();
    const phone = whatsapp.replace(/\D/g, "");
    window.open(`https://wa.me/${phone ? (phone.length <= 11 ? "55" + phone : phone) : ""}?text=${encodeURIComponent(shareText + " (PDF em anexo)")}`, "_blank");
    setMsg({ ok: true, text: "O PDF foi baixado. No WhatsApp, anexe o arquivo na conversa (clipe → Documento)." });
    await markDocSent(doc.id, "WhatsApp");
  }

  return (
    <div className="space-y-5">
      <div className="sticky top-0 z-10 -mx-1 flex flex-wrap gap-2 bg-brand-50/90 px-1 py-2 backdrop-blur">
        <button type="button" className={buttonClass("secondary")} disabled={pending || !dirty} onClick={() => act("save", async () => void ((await ensureSaved()) && setMsg({ ok: true, text: "Salvo." })))}>
          <Save className="h-4 w-4" /> {busy === "save" ? "Salvando…" : dirty ? "Salvar" : "Salvo"}
        </button>
        <button
          type="button"
          className={buttonClass("secondary")}
          disabled={pending}
          onClick={() =>
            act("preview", async () => {
              if (await ensureSaved()) window.open(pdfUrl, "_blank");
            })
          }
        >
          <Eye className="h-4 w-4" /> Ver PDF
        </button>
        <button
          type="button"
          className={buttonClass("secondary")}
          disabled={pending}
          onClick={() =>
            act("ai", async () => {
              if (!(await ensureSaved())) return;
              const r = await improveDoc(doc.id);
              if ("error" in r && r.error) setMsg({ ok: false, text: r.error });
              else {
                setContents((r as { contents: PlanContent[] }).contents);
                setMsg({ ok: true, text: "Textos reescritos pela IA. Confira e ajuste o que quiser." });
              }
            })
          }
        >
          <Sparkles className="h-4 w-4" /> {busy === "ai" ? "Escrevendo…" : "Melhorar com IA"}
        </button>
        <a href={`${pdfUrl}?baixar=1`} className={buttonClass("ghost")} onClick={async (e) => {
          if (dirty) {
            e.preventDefault();
            if (await ensureSaved()) window.location.href = `${pdfUrl}?baixar=1`;
          }
        }}>
          <Download className="h-4 w-4" /> Baixar
        </a>
        <DeleteButton kind="doc" id={doc.id} goTo="/planejamento" />
      </div>

      {msg && <p className={`text-[14px] font-semibold ${msg.ok ? "text-brand-700" : "text-red-700"}`}>{msg.text}</p>}

      <div className="rounded-xl border border-line bg-white p-5">
        <h2 className="mb-3 font-extrabold text-brand-900">Enviar</h2>
        <div className="flex flex-col gap-3 lg:flex-row lg:items-end">
          <button type="button" className={`${buttonClass()} bg-[#1f8f4e] hover:bg-[#187a41]`} disabled={pending} onClick={() => act("wa", shareWhatsApp)}>
            <MessageCircle className="h-4 w-4" /> {busy === "wa" ? "Preparando…" : "Enviar no WhatsApp"}
          </button>
          <div className="flex flex-1 flex-col gap-2 sm:flex-row sm:items-end">
            <div className="flex-1">
              <label className="label" htmlFor="to">E-mail</label>
              <input id="to" className="field" value={emails} onChange={(e) => setEmails(e.target.value)} placeholder="coordenacao@escola.com.br" />
            </div>
            <button
              type="button"
              className={buttonClass("secondary")}
              disabled={pending || !emails.trim()}
              onClick={() =>
                act("mail", async () => {
                  if (!emailReady) {
                    setMsg({ ok: false, text: "O envio por e-mail está sendo ativado no app. Por enquanto, use Baixar ou WhatsApp." });
                    return;
                  }
                  if (!(await ensureSaved())) return;
                  const r = await sendDocEmail(doc.id, emails, "");
                  if ("error" in r && r.error) setMsg({ ok: false, text: r.error });
                  else {
                    setMsg({ ok: true, text: `Enviado para ${emails}.` });
                    router.refresh();
                  }
                })
              }
            >
              <Mail className="h-4 w-4" /> {busy === "mail" ? "Enviando…" : "Enviar por e-mail"}
            </button>
          </div>
        </div>
        {doc.status === "enviado" && doc.sentTo && <p className="mt-3 text-[13px] text-muted">Já enviado: {doc.sentTo}</p>}
      </div>

      {contents.map((c, i) => (
        <div key={i} className="overflow-hidden rounded-xl border border-line bg-white">
          <button type="button" className="flex w-full items-center gap-3 px-5 py-3 text-left" onClick={() => setOpen(open === i ? -1 : i)}>
            <span className="rounded-lg bg-brand-100 px-2 py-1 text-[13px] font-extrabold text-brand-900">{c.data || `#${i + 1}`}</span>
            <span className="min-w-0 flex-1 truncate font-semibold text-brand-900">{c.tema || "Sem tema"}</span>
            <ChevronDown className={`h-4 w-4 text-muted transition ${open === i ? "rotate-180" : ""}`} />
          </button>
          {open === i && (
            <div className="grid gap-3 border-t border-line p-5 sm:grid-cols-2">
              {shown.map((k) => {
                const label = PLAN_LABELS[k];
                if (k === "recursos" || k === "avaliacao") {
                  const opts = options[k];
                  if (!opts.length) return null;
                  const val = c[k];
                  return (
                    <div key={k} className="sm:col-span-2">
                      <p className="label">{label}</p>
                      <div className="flex flex-wrap gap-2">
                        {opts.map((o) => {
                          const on = val.includes(o);
                          return (
                            <button
                              key={o}
                              type="button"
                              onClick={() => update(i, k, on ? val.filter((x) => x !== o) : [...val, o])}
                              className={`rounded-full px-3 py-1.5 text-[13px] font-bold ${on ? "bg-brand-900 text-white" : "bg-white text-brand-900 ring-1 ring-line"}`}
                            >
                              {o}
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  );
                }
                if (LISTS.includes(k)) {
                  return (
                    <div key={k} className="sm:col-span-2">
                      <label className="label">{label} <span className="font-normal text-muted">(um por linha)</span></label>
                      <textarea className="field min-h-[90px]" value={(c[k] as string[]).join("\n")} onChange={(e) => update(i, k, e.target.value.split("\n"))} onBlur={(e) => update(i, k, e.target.value.split("\n").map((x) => x.trim()).filter(Boolean))} />
                    </div>
                  );
                }
                if (LONG.includes(k)) {
                  return (
                    <div key={k} className="sm:col-span-2">
                      <label className="label">{label}</label>
                      <textarea className="field min-h-[64px]" value={c[k] as string} onChange={(e) => update(i, k, e.target.value)} />
                    </div>
                  );
                }
                return (
                  <div key={k}>
                    <label className="label">{label}</label>
                    <input className="field" value={c[k] as string} onChange={(e) => update(i, k, e.target.value)} />
                  </div>
                );
              })}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
