"use client";

import { useTransition } from "react";
import { useRouter } from "next/navigation";
import { Trash2 } from "lucide-react";
import { deleteDoc, deleteRoutine, deleteTemplate } from "@/services/planning";

const ASK = {
  template: "Apagar este modelo? Os envios automáticos e planejamentos dele também serão apagados.",
  routine: "Apagar este envio automático? Os planejamentos já enviados dele também saem da lista.",
  doc: "Apagar este planejamento?",
};

export function DeleteButton({ kind, id, goTo }: { kind: "template" | "routine" | "doc"; id: string; goTo?: string }) {
  const [pending, start] = useTransition();
  const router = useRouter();
  return (
    <button
      type="button"
      title="Apagar"
      disabled={pending}
      onClick={(e) => {
        e.preventDefault();
        if (!confirm(ASK[kind])) return;
        start(async () => {
          const fn = kind === "template" ? deleteTemplate : kind === "routine" ? deleteRoutine : deleteDoc;
          const r = await fn(id);
          if ("error" in r && r.error) alert(r.error);
          else if (goTo) router.push(goTo);
          else router.refresh();
        });
      }}
      className="rounded-lg p-2 text-red-700 hover:bg-red-50 disabled:opacity-50"
    >
      <Trash2 className="h-4 w-4" />
    </button>
  );
}
