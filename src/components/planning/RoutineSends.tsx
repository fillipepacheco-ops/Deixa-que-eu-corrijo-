"use client";

import { useState, useTransition } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Pause, Play, Send } from "lucide-react";
import { buttonClass } from "@/components/ui/button";
import { fmtDate } from "@/lib/planning/content";
import { periodLabel } from "@/lib/planning/schedule";
import { openPeriod, sendRoutineNow, updateRoutine } from "@/services/planning";
import { DeleteButton } from "./DeleteButton";

interface Send {
  from: string;
  to: string;
  days: string[];
  topics: string[];
  docId: string | null;
  status: string | null;
}

export function RoutineSends({
  routine,
  sends,
  past,
}: {
  routine: { id: string; active: boolean; autoSend: boolean; emails: string; lastError: string | null };
  sends: Send[];
  past: { id: string; period_from: string; status: string; sent_at: string | null }[];
}) {
  const router = useRouter();
  const [pending, start] = useTransition();
  const [busy, setBusy] = useState("");
  const [msg, setMsg] = useState("");

  const run = (key: string, fn: () => Promise<{ error?: string; ok?: boolean; id?: string } | Record<string, unknown>>, after?: (r: { id?: string }) => void) => {
    setBusy(key);
    setMsg("");
    start(async () => {
      const r = (await fn()) as { error?: string; id?: string };
      setBusy("");
      if (r.error) setMsg(r.error);
      else if (after) after(r);
      else router.refresh();
    });
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          className={buttonClass()}
          disabled={pending || !routine.emails}
          onClick={() => {
            if (confirm(`Enviar agora o próximo planejamento para ${routine.emails}?`)) run("now", () => sendRoutineNow(routine.id), () => {
              setMsg("Enviado!");
              router.refresh();
            });
          }}
        >
          <Send className="h-4 w-4" /> {busy === "now" ? "Enviando…" : "Enviar o próximo agora"}
        </button>
        <button type="button" className={buttonClass("secondary")} disabled={pending} onClick={() => run("pause", () => updateRoutine(routine.id, { active: !routine.active }))}>
          {routine.active ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
          {routine.active ? "Pausar" : "Retomar"}
        </button>
        <DeleteButton kind="routine" id={routine.id} goTo="/planejamento" />
      </div>
      {msg && <p className={`text-[14px] font-semibold ${msg === "Enviado!" ? "text-brand-700" : "text-red-700"}`}>{msg}</p>}
      {routine.lastError && <p className="text-[14px] font-semibold text-red-700">O último envio automático falhou: {routine.lastError}</p>}
      {!routine.active && <p className="text-[14px] font-semibold text-amber-700">Pausado: nada será enviado até você retomar.</p>}

      <div className="divide-y divide-line rounded-xl border border-line bg-white">
        {sends.map((s, i) => (
          <div key={s.from} className="flex flex-col gap-2 px-4 py-3 sm:flex-row sm:items-center">
            <div className="min-w-0 flex-1">
              <p className="font-bold text-brand-900">
                {i === 0 ? "Próximo envio: " : "Envio em "}
                {fmtDate(s.from)}
                {s.status === "enviado" && <span className="ml-2 text-[12px] text-brand-700">enviado</span>}
              </p>
              <p className="text-[13px] text-muted">
                Aulas de {periodLabel(s.from, s.to)}: {s.days.length ? s.days.join(", ") : "nenhuma (não envia)"}
              </p>
              {s.topics.length > 0 && <p className="truncate text-[13px] text-muted">{s.topics.join(" · ")}</p>}
            </div>
            {s.days.length > 0 &&
              (s.docId ? (
                <Link href={`/planejamento/${s.docId}`} className={buttonClass("secondary")}>
                  Ver e editar
                </Link>
              ) : (
                <button type="button" className={buttonClass("secondary")} disabled={pending} onClick={() => run(s.from, () => openPeriod(routine.id, s.from), (r) => r.id && router.push(`/planejamento/${r.id}`))}>
                  {busy === s.from ? "Montando…" : "Ver e editar"}
                </button>
              ))}
          </div>
        ))}
      </div>

      {past.length > 0 && (
        <div>
          <p className="mb-2 mt-6 text-[14px] font-bold text-brand-900">Já enviados</p>
          <div className="flex flex-wrap gap-2">
            {past.map((d) => (
              <Link key={d.id} href={`/planejamento/${d.id}`} className="rounded-full bg-white px-3 py-1.5 text-[13px] font-bold text-brand-900 ring-1 ring-line hover:bg-brand-50">
                {fmtDate(d.period_from)} {d.status === "erro" ? "· erro" : ""}
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
