"use client";

import { useEffect, useRef, useState } from "react";

type Ev = { t: number; what: string };

/**
 * Registra tudo o que o navegador sinaliza ao sair da tela (troca de apps, tela dividida,
 * central de controle…): eventos, foco, visibilidade, e pausas do relógio e do desenho da tela.
 */
export function LeaveProbe() {
  const [log, setLog] = useState<Ev[]>([]);
  const [live, setLive] = useState({ vis: "", focus: true, w: 0, h: 0, frameAgo: 0, maxTimerGap: 0, maxFrameGap: 0 });
  const t0 = useRef(Date.now());
  const add = (what: string) => setLog((l) => [{ t: Date.now(), what }, ...l].slice(0, 80));

  useEffect(() => {
    const evs: [EventTarget, string][] = [
      [document, "visibilitychange"],
      [document, "freeze"],
      [document, "resume"],
      [window, "blur"],
      [window, "focus"],
      [window, "pagehide"],
      [window, "pageshow"],
      [window, "resize"],
      [window, "orientationchange"],
      [document, "touchcancel"],
      [document, "pointercancel"],
    ];
    const hs = evs.map(([el, name]) => {
      const h = () => add(`${name} (vis=${document.visibilityState}, foco=${document.hasFocus() ? "sim" : "não"}, ${window.innerWidth}×${window.innerHeight})`);
      el.addEventListener(name, h, { passive: true } as AddEventListenerOptions);
      return () => el.removeEventListener(name, h);
    });
    const vv = window.visualViewport;
    const onVV = () => add(`visualViewport ${Math.round(vv!.width)}×${Math.round(vv!.height)}`);
    vv?.addEventListener("resize", onVV);

    let lastFrame = Date.now();
    let maxFrameGap = 0;
    let raf = 0;
    const frame = () => {
      const n = Date.now();
      const g = n - lastFrame;
      if (g > 300) add(`desenho da tela parou ${g} ms`);
      maxFrameGap = Math.max(maxFrameGap, g);
      lastFrame = n;
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);

    let last = Date.now();
    let maxTimerGap = 0;
    let wasFocus = document.hasFocus();
    const tick = setInterval(() => {
      const n = Date.now();
      const g = n - last;
      if (g > 600) add(`relógio parou ${g} ms`);
      maxTimerGap = Math.max(maxTimerGap, g);
      last = n;
      const f = document.hasFocus();
      if (f !== wasFocus) add(`foco mudou → ${f ? "sim" : "não"}`);
      wasFocus = f;
      setLive({ vis: document.visibilityState, focus: f, w: window.innerWidth, h: window.innerHeight, frameAgo: n - lastFrame, maxTimerGap, maxFrameGap });
    }, 200);
    add("teste iniciado");
    return () => {
      hs.forEach((r) => r());
      vv?.removeEventListener("resize", onVV);
      cancelAnimationFrame(raf);
      clearInterval(tick);
    };
  }, []);

  const s = (t: number) => ((t - t0.current) / 1000).toFixed(1) + " s";
  return (
    <main className="min-h-dvh bg-[#0b3b29] p-4 text-white">
      <h1 className="text-[22px] font-black">Teste de saída da tela</h1>
      <p className="mt-1 text-[14px] text-white/80">
        Faça o que o aluno faria (troca de apps, tela dividida, central de controle), volte para esta tela e mande um print.
      </p>
      <div className="mt-3 grid grid-cols-2 gap-2 rounded-xl bg-white/10 p-3 text-[13px] font-semibold">
        <span>Visível: {live.vis}</span>
        <span>Foco: {live.focus ? "sim" : "não"}</span>
        <span>
          Tela: {live.w}×{live.h}
        </span>
        <span>Último quadro: {live.frameAgo} ms</span>
        <span>Maior pausa relógio: {live.maxTimerGap} ms</span>
        <span>Maior pausa desenho: {live.maxFrameGap} ms</span>
      </div>
      <p className="mt-2 text-[12px] text-white/70">{typeof navigator !== "undefined" ? navigator.userAgent : ""}</p>
      <ol className="mt-3 space-y-1 font-mono text-[12px]">
        {log.map((e, i) => (
          <li key={i} className="rounded bg-black/25 px-2 py-1">
            {s(e.t)} · {e.what}
          </li>
        ))}
      </ol>
    </main>
  );
}
