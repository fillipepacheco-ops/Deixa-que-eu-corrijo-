"use client";

import { useEffect, useRef, useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import { CheckCircle2, Loader2, Upload } from "lucide-react";
import { loadPdfJs } from "@/components/viewer/render-pdf";
import { buttonClass } from "@/components/ui/button";
import { readPdfItems } from "@/lib/planning/pdf-items";
import { detectTemplate, keysOf } from "@/lib/planning/template";
import { fillTemplate } from "@/lib/planning/fill";
import { PLAN_LABELS, type TemplateInfo } from "@/lib/planning/types";
import { createTemplate } from "@/services/planning";
import { sampleContent } from "./sample";

/**
 * Mede a cor do fundo atrás das linhas de cada campo (ex.: quadro cinza da BNCC),
 * para o app apagar as linhas na mesma cor quando o texto precisar de mais espaço.
 */
async function sampleBackgrounds(pdfjs: Awaited<ReturnType<typeof loadPdfJs>>, bytes: Uint8Array, info: TemplateInfo) {
  const task = pdfjs.getDocument({ data: bytes.slice() });
  try {
    const doc = await task.promise;
    const scale = 1.5;
    for (let p = 1; p <= doc.numPages; p++) {
      const fields = info.fields.filter((f) => f.type === "lines" && f.page === p);
      if (!fields.length) continue;
      const page = await doc.getPage(p);
      const vp = page.getViewport({ scale });
      const canvas = document.createElement("canvas");
      canvas.width = Math.ceil(vp.width);
      canvas.height = Math.ceil(vp.height);
      const ctx = canvas.getContext("2d", { willReadFrequently: true })!;
      await page.render({ canvas, canvasContext: ctx, viewport: vp }).promise;
      for (const f of fields) {
        if (f.type !== "lines") continue;
        const l = f.lines[0];
        const x = Math.round((l.x + Math.min(20, l.w / 3)) * scale);
        const y = Math.round((vp.height / scale - (l.y + 5)) * scale);
        const d = ctx.getImageData(x, y, 1, 1).data;
        f.bg = [d[0] / 255, d[1] / 255, d[2] / 255];
      }
      page.cleanup();
    }
  } catch {
    /* sem a cor, o app usa branco */
  } finally {
    await task.destroy();
  }
}

function toBase64(bytes: Uint8Array) {
  let s = "";
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

export function TemplateUpload({ schools, defaultSchool }: { schools: { id: string; name: string }[]; defaultSchool: string | null }) {
  const router = useRouter();
  const input = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [file, setFile] = useState<{ name: string; bytes: Uint8Array } | null>(null);
  const [info, setInfo] = useState<TemplateInfo | null>(null);
  const [preview, setPreview] = useState("");
  const [name, setName] = useState("");
  const [school, setSchool] = useState(defaultSchool ?? "");
  const [saving, start] = useTransition();

  useEffect(() => () => void (preview && URL.revokeObjectURL(preview)), [preview]);

  async function onFile(f: File) {
    setError("");
    setInfo(null);
    setPreview("");
    if (!/\.pdf$/i.test(f.name)) {
      setError("Envie o modelo em PDF. (No Word: Arquivo → Salvar como → PDF.)");
      return;
    }
    if (f.size > 4 * 1024 * 1024) {
      setError("Arquivo grande demais (máx. 4 MB).");
      return;
    }
    setBusy(true);
    try {
      const bytes = new Uint8Array(await f.arrayBuffer());
      const pdfjs = await loadPdfJs(new URL("pdfjs-dist/legacy/build/pdf.worker.min.mjs", import.meta.url).toString());
      const { items, pages } = await readPdfItems(pdfjs, bytes);
      if (!items.length) throw new Error("Este PDF não tem texto (parece uma imagem escaneada). Envie o arquivo original do modelo.");
      const found = detectTemplate(items, pages);
      if (found.fields.length < 3) throw new Error("Não encontrei campos para preencher neste arquivo. Ele tem linhas “____” ou rótulos como “Professor(a):”?");
      await sampleBackgrounds(pdfjs, bytes, found);
      setFile({ name: f.name, bytes });
      setInfo(found);
      setName((n) => n || f.name.replace(/\.pdf$/i, "").replace(/[_-]+/g, " ").trim());
      const sample = await fillTemplate(bytes, found, [sampleContent()]);
      setPreview(URL.createObjectURL(new Blob([sample as BlobPart], { type: "application/pdf" })));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Não consegui ler o arquivo.");
    } finally {
      setBusy(false);
    }
  }

  const keys = info ? keysOf(info) : [];
  const checks = info ? info.fields.filter((f) => f.type === "check").length : 0;

  return (
    <div className="space-y-5">
      <div className="rounded-xl border border-line bg-white p-5">
        <input ref={input} type="file" accept="application/pdf,.pdf" className="hidden" onChange={(e) => e.target.files?.[0] && onFile(e.target.files[0])} />
        <button type="button" className={buttonClass(file ? "secondary" : "primary")} onClick={() => input.current?.click()} disabled={busy}>
          {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}
          {busy ? "Lendo o modelo…" : file ? "Trocar arquivo" : "Escolher o modelo (PDF)"}
        </button>
        {file && <span className="ml-3 text-[14px] text-muted">{file.name}</span>}
        <p className="mt-3 text-[13px] text-muted">
          Use o modelo em branco da escola (com a logo). Campos já preenchidos, como o seu nome, também servem: o app escreve por cima.
        </p>
        {error && <p className="mt-3 text-[14px] font-semibold text-red-700">{error}</p>}
      </div>

      {info && (
        <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.3fr)]">
          <div className="space-y-4 rounded-xl border border-line bg-white p-5">
            <div>
              <label className="label" htmlFor="tname">Nome do modelo</label>
              <input id="tname" className="field" value={name} onChange={(e) => setName(e.target.value)} placeholder="Ex.: Planejamento de aula – Escola Master" />
            </div>
            {schools.length > 0 && (
              <div>
                <label className="label" htmlFor="tschool">Escola</label>
                <select id="tschool" className="field" value={school} onChange={(e) => setSchool(e.target.value)}>
                  <option value="">—</option>
                  {schools.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>
            )}
            <div>
              <p className="label">O app vai preencher</p>
              <ul className="grid grid-cols-1 gap-1 text-[14px] sm:grid-cols-2">
                {keys.map((k) => (
                  <li key={k} className="flex items-center gap-1.5 text-brand-900">
                    <CheckCircle2 className="h-4 w-4 text-brand-500" /> {PLAN_LABELS[k]}
                  </li>
                ))}
              </ul>
              {checks > 0 && <p className="mt-2 text-[13px] text-muted">{checks} caixinhas para marcar (recursos e instrumentos de avaliação).</p>}
              <p className="mt-2 text-[13px] text-muted">Partes da coordenação, reflexão do professor e fotos ficam em branco.</p>
            </div>
            <button
              type="button"
              className={buttonClass()}
              disabled={saving}
              onClick={() =>
                start(async () => {
                  const r = await createTemplate({ name, schoolId: school || null, pdfBase64: toBase64(file!.bytes), info });
                  if ("error" in r && r.error) setError(r.error);
                  else router.push("/planejamento");
                })
              }
            >
              {saving ? "Salvando…" : "Salvar modelo"}
            </button>
            {error && <p className="text-[14px] font-semibold text-red-700">{error}</p>}
          </div>
          <div className="overflow-hidden rounded-xl border border-line bg-white">
            <p className="border-b border-line px-4 py-2 text-[13px] font-bold text-muted">Prévia com um exemplo</p>
            {preview && <iframe src={preview} title="Prévia do modelo" className="h-[70vh] w-full" />}
          </div>
        </div>
      )}
    </div>
  );
}
