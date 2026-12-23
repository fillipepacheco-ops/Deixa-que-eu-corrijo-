"use client";

import { useEffect, useRef, useState } from "react";
import { usePathname } from "next/navigation";
import { RefreshCw } from "lucide-react";

const TRIGGER = 70; // quanto precisa descer (px) para atualizar
const MAX = 110;

/**
 * Deslizar para baixo no topo da tela = recarregar (dados novos e versão nova do app).
 * Só no app instalado no iPhone/iPad: no Safari e no Android o próprio navegador já faz isso.
 */
export function PullToRefresh() {
  const [pull, setPull] = useState(0);
  const [busy, setBusy] = useState(false);
  const typed = useRef(false); // digitou algo nesta tela: confirma antes de recarregar
  const pathname = usePathname();

  useEffect(() => {
    typed.current = false;
  }, [pathname]);

  useEffect(() => {
    if ((navigator as Navigator & { standalone?: boolean }).standalone !== true) return;
    const main = document.querySelector("main");
    if (!main) return;
    let startX = 0;
    let startY = 0;
    let state: "off" | "watch" | "pull" = "off";
    let dist = 0;
    let reloading = false;

    const blocked = (target: EventTarget | null) => {
      if (document.querySelector("video")) return true; // câmera aberta: não interrompe a correção
      for (let el = target as HTMLElement | null; el && el !== main; el = el.parentElement) {
        if (el.scrollTop > 0 || el.matches("canvas, input[type=range]") || getComputedStyle(el).position === "fixed") return true;
      }
      return false;
    };
    const reset = () => {
      state = "off";
      dist = 0;
      setPull(0);
    };
    const onStart = (e: TouchEvent) => {
      if (reloading) return;
      if (e.touches.length !== 1 || window.scrollY > 0 || blocked(e.target)) return reset();
      startX = e.touches[0].clientX;
      startY = e.touches[0].clientY;
      state = "watch";
    };
    const onMove = (e: TouchEvent) => {
      if (state === "off") return;
      if (e.touches.length !== 1) return reset();
      const dx = e.touches[0].clientX - startX;
      const dy = e.touches[0].clientY - startY;
      if (state === "watch") {
        if (Math.abs(dx) < 4 && Math.abs(dy) < 4) return;
        if (dy <= Math.abs(dx) * 1.2) {
          state = "off"; // rolagem normal ou gesto para o lado
          return;
        }
        state = "pull";
      }
      if (e.cancelable) e.preventDefault();
      dist = Math.max(0, Math.min(MAX, dy * 0.5));
      setPull(dist);
    };
    const onEnd = () => {
      if (state !== "pull") return;
      const go = dist >= TRIGGER;
      reset();
      if (!go) return;
      if (typed.current && !confirm("Atualizar a tela? O que você digitou e não salvou será perdido.")) return;
      reloading = true;
      setBusy(true);
      window.location.reload();
    };
    const onInput = () => {
      typed.current = true;
    };
    main.addEventListener("touchstart", onStart, { passive: true });
    main.addEventListener("touchmove", onMove, { passive: false });
    main.addEventListener("touchend", onEnd);
    main.addEventListener("touchcancel", reset);
    main.addEventListener("input", onInput);
    return () => {
      main.removeEventListener("touchstart", onStart);
      main.removeEventListener("touchmove", onMove);
      main.removeEventListener("touchend", onEnd);
      main.removeEventListener("touchcancel", reset);
      main.removeEventListener("input", onInput);
    };
  }, []);

  if (!busy && pull <= 0) return null;
  const ready = busy || pull >= TRIGGER;
  return (
    <div className="pointer-events-none h-0 overflow-visible" role="status">
      <div className="relative z-20 flex justify-center" style={{ transform: `translateY(${busy ? 16 : pull * 0.6 - 30}px)`, opacity: busy ? 1 : Math.min(1, pull / 40) }}>
        <span className={`flex items-center gap-2 rounded-full px-4 py-2 text-[13px] font-bold shadow-md ring-1 ring-line ${ready ? "bg-brand-900 text-white" : "bg-white text-brand-900"}`}>
          <RefreshCw size={16} className={busy ? "animate-spin" : ""} style={busy ? undefined : { transform: `rotate(${pull * 3}deg)` }} />
          {busy ? "Atualizando…" : ready ? "Solte para atualizar" : "Puxe para atualizar"}
        </span>
      </div>
    </div>
  );
}
