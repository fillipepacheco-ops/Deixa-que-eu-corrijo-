"use client";

import { useState } from "react";
import { ListChecks } from "lucide-react";

/**
 * Marca (ou desmarca) de uma vez todos os itens do PAS ligados ao mesmo texto-base.
 * Itens que estão em outra página da lista entram como campos ocultos do formulário.
 */
export function SelectContextButton({ ids, label }: { ids: string[]; label: string }) {
  const [on, setOn] = useState(false);
  const toggle = (e: { currentTarget: HTMLButtonElement }) => {
    const form = e.currentTarget.closest("form");
    if (!form) return;
    const next = !on;
    for (const id of ids) {
      const box = form.querySelector<HTMLInputElement>(`input[type="checkbox"][name="ids"][value="${id}"]`);
      if (box) {
        box.checked = next;
        continue;
      }
      const hidden = form.querySelector<HTMLInputElement>(`input[type="hidden"][name="ids"][value="${id}"]`);
      if (next && !hidden) {
        const h = document.createElement("input");
        h.type = "hidden";
        h.name = "ids";
        h.value = id;
        form.appendChild(h);
      } else if (!next && hidden) {
        hidden.remove();
      }
    }
    setOn(next);
    form.dispatchEvent(new Event("change", { bubbles: true }));
  };
  return (
    <button
      type="button"
      onClick={toggle}
      className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[12px] font-bold ${on ? "border-brand-500 bg-brand-50 text-brand-900" : "border-line bg-white text-brand-700"}`}
    >
      <ListChecks size={14} /> {on ? "Desmarcar os itens deste texto" : label}
    </button>
  );
}
