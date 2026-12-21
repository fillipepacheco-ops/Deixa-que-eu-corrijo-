"use client";

import { useEffect, useState, useTransition } from "react";
import { ArrowLeft, ChevronDown, Download, Eye, Save, Share2, Sparkles } from "lucide-react";
import { PdfViewer } from "@/components/viewer/PdfViewer";
import { buttonClass } from "@/components/ui/button";
import { PLAN_LABELS, type PlanContent, type PlanKey } from "@/lib/planning/types";
import { fileNameFor } from "@/lib/planning/schedule";
import { improveDoc, openPeriod, saveDoc } from "@/services/planning";
import { useRouter } from "next/navigation";
import { RefreshCw } from "lucide-react";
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
}: {
  doc: { id: string; title: string; contents: PlanContent[]; routineId?: string | null; periodFrom?: string | null };
  keys: PlanKey[];
  options: { recursos: string[]; avaliacao: string[] };
}) {
  const [contents, setContents] = useState<PlanContent[]>(doc.contents);
  const [open, setOpen] = useState(doc.contents.length === 1 ? 0 : -1);
  const [dirty, setDirty] = useState(false);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [pending, start] = useTransition();
  const [busy, setBusy] = useState("");
  const [preview, setPreview] = useState<string | null>(null);
  const router = useRouter();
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
  const [canShare, setCanShare] = useState(false);
  useEffect(() => setCanShare("share" in navigator), []);

  const nameOf = (i: number) => fileNameFor(`Planejamento ${contents[i]?.data || i + 1}`);

  /** PDF de um dia (item) — um arquivo por aula. */
  async function getFiles(items: number[]) {
    if (!(await ensureSaved())) return null;
    try {
      return await Promise.all(
        items.map(async (i) => {
          const res = await fetch(`${pdfUrl}?item=${i}`, { cache: "no-store" });
          if (!res.ok) throw new Error();
          return new File([await res.blob()], nameOf(i), { type: "application/pdf" });
        }),
      );
    } catch {
      setMsg({ ok: false, text: "Não consegui gerar o PDF. Tente de novo." });
      return null;
    }
  }

  function download(file: File) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(file);
    a.download = file.name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 10000);
  }

  async function downloadAll(items: number[]) {
    const files = await getFiles(items);
    if (!files) return;
    for (const f of files) {
      download(f);
      await new Promise((r) => setTimeout(r, 700));
    }
  }

  /** Celular: abre o "Compartilhar" (WhatsApp, e-mail, Arquivos…) com os PDFs anexados, um por aula. */
  async function share(items: number[]) {
    const files = await getFiles(items);
    if (!files) return;
    const nav = navigator as Navigator & { canShare?: (d: ShareData) => boolean };
    if (nav.canShare?.({ files })) {
      try {
        // só os PDFs: com texto junto, o iPhone/iPad salva um arquivo "texto" a mais
        await nav.share({ files });
      } catch {
        /* cancelou */
      }
      return;
    }
    for (const f of files) download(f);
    setMsg({ ok: true, text: "Neste aparelho não dá para compartilhar direto, então os PDFs foram baixados." });
  }

  const all = contents.map((_, i) => i);

  if (preview) {
    // PDF dentro do app, com botão para voltar (no app instalado não há barra do navegador)
    return (
      <div className="fixed inset-0 z-50 flex flex-col bg-brand-50">
        <div className="flex items-center gap-2 border-b border-line bg-white px-3 py-2" style={{ paddingTop: "max(0.5rem, env(safe-area-inset-top))" }}>
          <button type="button" className={buttonClass()} onClick={() => setPreview(null)}>
            <ArrowLeft className="h-4 w-4" /> Voltar
          </button>
          <span className="min-w-0 flex-1 truncate text-[14px] font-bold text-brand-900">{doc.title}</span>
          <button type="button" className={buttonClass("secondary")} disabled={pending} onClick={() => act("share", () => share(preview.includes("item=") ? [Number(new URL(preview, location.href).searchParams.get("item"))] : all))}>
            <Share2 className="h-4 w-4" /> Compartilhar
          </button>
        </div>
        <div className="flex-1 overflow-auto p-2">
          <PdfViewer key={preview} src={preview} what="o planejamento" />
        </div>
      </div>
    );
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
              if (await ensureSaved()) setPreview(`${pdfUrl}?t=${Date.now()}`);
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
        {doc.routineId && doc.periodFrom && (
          <button
            type="button"
            className={buttonClass("ghost")}
            disabled={pending}
            onClick={() => {
              if (!confirm("Montar esta ficha de novo a partir do planejamento anual? As alterações feitas à mão nela serão perdidas.")) return;
              act("redo", async () => {
                const r = await openPeriod(doc.routineId!, doc.periodFrom!, true);
                if ("error" in r && r.error) setMsg({ ok: false, text: r.error });
                else {
                  router.refresh();
                  setMsg({ ok: true, text: "Ficha montada de novo." });
                  setTimeout(() => window.location.reload(), 400);
                }
              });
            }}
          >
            <RefreshCw className="h-4 w-4" /> {busy === "redo" ? "Montando…" : "Montar de novo"}
          </button>
        )}
        <DeleteButton kind="doc" id={doc.id} goTo="/planejamento" />
      </div>

      {msg && <p className={`text-[14px] font-semibold ${msg.ok ? "text-brand-700" : "text-red-700"}`}>{msg.text}</p>}

      <div className="rounded-xl border border-line bg-white p-5">
        <h2 className="mb-1 font-extrabold text-brand-900">Exportar</h2>
        <p className="mb-3 text-[13px] text-muted">
          PDF no modelo da escola{contents.length > 1 ? `, um arquivo por ficha (${contents.length} arquivos). Para mandar só uma, use os botões de cada ficha abaixo` : ""}.
        </p>
        <div className="flex flex-col gap-2 sm:flex-row">
          <button type="button" className={`${buttonClass()} py-3 text-[15px]`} disabled={pending} onClick={() => act("share", () => share(all))}>
            <Share2 className="h-5 w-5" /> {busy === "share" ? "Preparando…" : canShare ? `Compartilhar ${contents.length > 1 ? "todos" : ""} (WhatsApp, Arquivos…)` : "Compartilhar"}
          </button>
          <button type="button" className={`${buttonClass("secondary")} py-3 text-[15px]`} disabled={pending} onClick={() => act("dl", () => downloadAll(all))}>
            <Download className="h-5 w-5" /> {busy === "dl" ? "Gerando…" : contents.length > 1 ? "Baixar todos" : "Baixar PDF"}
          </button>
        </div>
      </div>

      {contents.map((c, i) => (
        <div key={i} className="overflow-hidden rounded-xl border border-line bg-white">
          <button type="button" className="flex w-full items-center gap-3 px-5 py-3 text-left" onClick={() => setOpen(open === i ? -1 : i)}>
            <span className="rounded-lg bg-brand-100 px-2 py-1 text-[13px] font-extrabold text-brand-900">{c.data || `#${i + 1}`}</span>
            <span className="min-w-0 flex-1 truncate font-semibold text-brand-900">{c.tema || "Sem tema"}</span>
            <ChevronDown className={`h-4 w-4 text-muted transition ${open === i ? "rotate-180" : ""}`} />
          </button>
          {contents.length > 1 && (
          <div className="flex flex-wrap gap-2 border-t border-line px-5 py-2.5">
            <button type="button" className={buttonClass("ghost")} disabled={pending} onClick={() => act(`s${i}`, () => share([i]))}>
              <Share2 className="h-4 w-4" /> {busy === `s${i}` ? "Preparando…" : "Compartilhar"}
            </button>
            <button type="button" className={buttonClass("ghost")} disabled={pending} onClick={() => act(`d${i}`, () => downloadAll([i]))}>
              <Download className="h-4 w-4" /> {busy === `d${i}` ? "Gerando…" : "Baixar"}
            </button>
            <button
              type="button"
              className={buttonClass("ghost")}
              disabled={pending}
              onClick={() =>
                act(`v${i}`, async () => {
                  if (await ensureSaved()) setPreview(`${pdfUrl}?item=${i}&t=${Date.now()}`);
                })
              }
            >
              <Eye className="h-4 w-4" /> Ver
            </button>
          </div>
          )}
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
