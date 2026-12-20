"use client";

import { useState, useTransition } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { FileText } from "lucide-react";
import { buttonClass } from "@/components/ui/button";
import { periodLabel } from "@/lib/planning/schedule";
import { openPeriod } from "@/services/planning";
import { DeleteButton } from "./DeleteButton";

interface Period {
  from: string;
  to: string;
  days: string[];
  topics: string[];
  docId: string | null;
  current: boolean;
}

export function RoutinePeriods({ routineId, periods }: { routineId: string; periods: Period[] }) {
  const router = useRouter();
  const [pending, start] = useTransition();
  const [busy, setBusy] = useState("");
  const [msg, setMsg] = useState("");

  return (
    <div className="space-y-4">
      {msg && <p className="text-[14px] font-semibold text-red-700">{msg}</p>}
      <div className="divide-y divide-line rounded-xl border border-line bg-white">
        {periods.map((p) => (
          <div key={p.from} className={`flex flex-col gap-2 px-4 py-3 sm:flex-row sm:items-center ${p.current ? "bg-brand-50/70" : ""}`}>
            <div className="min-w-0 flex-1">
              <p className="font-bold text-brand-900">
                {periodLabel(p.from, p.to)}
                {p.current && <span className="ml-2 rounded-full bg-brand-900 px-2 py-0.5 text-[11px] font-bold text-white">agora</span>}
              </p>
              <p className="text-[13px] text-muted">{p.days.length ? `Aulas: ${p.days.join(", ")}` : "Sem aulas"}</p>
              {p.topics.length > 0 && <p className="truncate text-[13px] text-muted">{p.topics.join(" · ")}</p>}
            </div>
            {p.days.length > 0 &&
              (p.docId ? (
                <Link href={`/planejamento/${p.docId}`} className={buttonClass("secondary")}>
                  <FileText className="h-4 w-4" /> Abrir
                </Link>
              ) : (
                <button
                  type="button"
                  className={buttonClass(p.current ? "primary" : "secondary")}
                  disabled={pending}
                  onClick={() => {
                    setBusy(p.from);
                    setMsg("");
                    start(async () => {
                      const r = await openPeriod(routineId, p.from);
                      setBusy("");
                      if ("error" in r && r.error) setMsg(r.error);
                      else router.push(`/planejamento/${(r as unknown as { id: string }).id}`);
                    });
                  }}
                >
                  {busy === p.from ? "Montando…" : "Montar planejamento"}
                </button>
              ))}
          </div>
        ))}
      </div>
      <DeleteButton kind="routine" id={routineId} goTo="/planejamento" />
    </div>
  );
}
