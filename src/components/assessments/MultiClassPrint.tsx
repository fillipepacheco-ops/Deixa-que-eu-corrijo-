"use client";

import { useState } from "react";
import { Check, FileStack, Layers, Loader2, ScanLine, Share2 } from "lucide-react";
import { prepareClassPrint } from "@/services/assessments";
import { canShareFiles, download, share } from "./FileButton";
import { fileTitle } from "@/lib/assessment/header";

type Kind = "kit" | "cartao";
type Status = { s: "idle" } | { s: "busy"; msg: string } | { s: "ready"; kind: Kind; file: File; note: string } | { s: "error"; msg: string };

/**
 * VÁRIAS TURMAS NUM PDF SÓ.
 * Marca as turmas e o app faz o resto: cria/atualiza a cópia da prova em cada turma,
 * gera turma por turma (cada uma é um pedido curto ao servidor) e junta tudo aqui,
 * na ordem das turmas e da chamada. Um arquivo, uma impressão.
 */
export function MultiClassPrint({
  assessmentId,
  title,
  classes,
  preselected,
  duplex,
  perSheet,
  hasObjective,
  hasQuestions,
}: {
  assessmentId: string;
  title: string;
  classes: { id: string; name: string }[];
  preselected: string[];
  duplex: boolean;
  perSheet: 1 | 2;
  hasObjective: boolean;
  hasQuestions: boolean;
}) {
  const [picked, setPicked] = useState<string[]>(preselected);
  const [st, setSt] = useState<Status>({ s: "idle" });
  const toggle = (id: string) => {
    setPicked((p) => (p.includes(id) ? p.filter((x) => x !== id) : [...p, id]));
    setSt({ s: "idle" });
  };

  async function generate(kind: Kind) {
    setSt({ s: "busy", msg: "Preparando as turmas…" });
    try {
      const prep = await prepareClassPrint(assessmentId, picked);
      if ("error" in prep) throw new Error(prep.error);
      const { PDFDocument } = await import("pdf-lib");
      const merged = await PDFDocument.create();
      merged.setTitle(title);
      merged.setCreator("Deixa que eu Corrijo");
      const extra = `${duplex ? "&fv=1" : ""}${kind === "cartao" && perSheet === 2 ? "&porfolha=2" : ""}`;
      for (const [i, t] of prep.targets.entries()) {
        setSt({ s: "busy", msg: `Gerando ${t.className} (${i + 1} de ${prep.targets.length})…` });
        const res = await fetch(`/api/avaliacoes/${t.assessmentId}/imprimir?doc=${kind}${extra}`, { cache: "no-store" });
        if (!res.ok) {
          const body = await res.json().catch(() => null);
          throw new Error(`${t.className}: ${body?.error ?? `erro ${res.status}`}`);
        }
        const src = await PDFDocument.load(await res.arrayBuffer());
        (await merged.copyPages(src, src.getPageIndices())).forEach((p) => merged.addPage(p));
        // frente e verso: a próxima turma começa em folha nova
        if (duplex && merged.getPageCount() % 2) {
          const { width, height } = merged.getPage(merged.getPageCount() - 1).getSize();
          merged.addPage([width, height]);
        }
      }
      const names = prep.targets.map((t) => t.className).join(", ");
      const fname = `${fileTitle(title, null, `${kind === "kit" ? "Prova + cartão" : "Cartões"} - ${prep.targets.length > 3 ? `${prep.targets.length} turmas` : names}`)}.pdf`;
      const bytes = await merged.save();
      const file = new File([bytes as BlobPart], fname, { type: "application/pdf" });
      const locked = prep.targets.filter((t) => t.locked).map((t) => t.className);
      const note =
        `${merged.getPageCount()} páginas · ${names}` +
        (locked.length ? ` · Atenção: ${locked.join(", ")} já tem correções e saiu com a versão da prova que estava lá.` : "");
      if (canShareFiles(file)) setSt({ s: "ready", kind, file, note });
      else {
        download(file);
        setSt({ s: "ready", kind, file, note: `Baixado! ${note}` });
      }
    } catch (e) {
      setSt({ s: "error", msg: e instanceof Error ? e.message : "Não foi possível gerar o arquivo." });
    }
  }

  const busy = st.s === "busy";
  const none = picked.length === 0 ? "Marque as turmas acima" : undefined;
  const noQ = hasQuestions ? undefined : "Adicione questões primeiro";
  const noObj = hasObjective ? undefined : "Precisa de questão objetiva";

  const btn = (kind: Kind, icon: React.ReactNode, t: string, sub: string, disabled?: string) => {
    const ready = st.s === "ready" && st.kind === kind;
    return (
      <button
        type="button"
        disabled={Boolean(disabled) || busy}
        onClick={() => (ready ? share(st.file) : generate(kind))}
        className={`flex w-full items-center gap-3 rounded-2xl border bg-white p-3.5 text-left transition ${
          disabled ? "cursor-not-allowed border-line opacity-70" : ready ? "border-brand-500 shadow-md" : "border-line hover:border-brand-200 hover:shadow-md active:scale-[0.98]"
        }`}
      >
        <span
          className={`grid h-12 w-12 shrink-0 place-items-center rounded-2xl ${
            disabled ? "bg-brand-50 text-brand-700/40" : ready ? "bg-brand-500 text-white" : "bg-linear-to-br from-brand-700 to-brand-900 text-white"
          }`}
        >
          {ready ? <Share2 size={22} /> : icon}
        </span>
        <span className="min-w-0">
          <span className="flex items-center gap-1.5 font-bold text-brand-900">
            {t} {ready && <Check size={16} className="text-brand-500" />}
          </span>
          <span className="block text-[12px] text-muted">{disabled ?? (ready ? "Pronto! Toque para imprimir, salvar ou enviar" : sub)}</span>
        </span>
      </button>
    );
  };

  return (
    <div className="mt-5 rounded-2xl border-2 border-brand-200 bg-brand-50/40 p-3 sm:p-4">
      <p className="flex items-center gap-2 text-[15px] font-bold text-brand-900">
        <Layers size={18} /> Várias turmas num PDF só
      </p>
      <p className="mb-3 mt-1 text-[12px] text-muted">
        Marque as turmas e gere tudo de uma vez, em ordem de turma e de chamada. Nas outras turmas o app cria (ou atualiza) a cópia desta prova sozinho.
      </p>
      <div className="mb-3 flex flex-wrap gap-2">
        {classes.map((c) => (
          <label
            key={c.id}
            className="flex cursor-pointer items-center gap-2 rounded-xl border border-line bg-white px-3 py-2 text-[14px] font-semibold text-brand-900 has-checked:border-brand-500 has-checked:bg-brand-50"
          >
            <input type="checkbox" className="h-5 w-5 accent-brand-700" checked={picked.includes(c.id)} onChange={() => toggle(c.id)} disabled={busy} />
            {c.name}
          </label>
        ))}
        {classes.length > 1 && (
          <button
            type="button"
            className="px-2 text-[13px] font-semibold text-brand-700"
            disabled={busy}
            onClick={() => {
              setPicked(picked.length === classes.length ? [] : classes.map((c) => c.id));
              setSt({ s: "idle" });
            }}
          >
            {picked.length === classes.length ? "Limpar" : "Todas"}
          </button>
        )}
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        {btn("kit", <FileStack size={24} />, "Prova + cartão (com nome)", "Cada aluno: a prova com nome e o cartão dele. Sem xerox, sem separar.", noQ ?? noObj ?? none)}
        {btn("cartao", <ScanLine size={24} />, "Só os cartões (com nome)", `Todas as turmas, para usar com a prova xerocada${perSheet === 2 ? " · 2 por folha" : ""}`, noQ ?? noObj ?? none)}
      </div>
      {busy && (
        <p className="mt-3 flex items-center gap-2 text-[13px] font-semibold text-brand-900">
          <Loader2 size={16} className="animate-spin" /> {st.msg}
        </p>
      )}
      {st.s === "ready" && <p className="mt-3 text-[12px] text-muted">{st.note}</p>}
      {st.s === "error" && <p className="mt-3 text-[13px] font-semibold text-red-700">{st.msg}</p>}
    </div>
  );
}
