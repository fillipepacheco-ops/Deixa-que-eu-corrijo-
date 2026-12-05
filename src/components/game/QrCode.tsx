"use client";

import { useMemo, type CSSProperties } from "react";
import { qrMatrix } from "@/lib/qr";

/** QR Code em SVG (nítido em qualquer tamanho, inclusive no projetor). */
export function QrCode({ text, className, style, color = "#0b3b29" }: { text: string; className?: string; style?: CSSProperties; color?: string }) {
  const m = useMemo(() => qrMatrix(text), [text]);
  const q = 2; // margem branca (o cartão em volta completa a zona de silêncio)
  const n = m.length + q * 2;
  let d = "";
  m.forEach((row, y) => row.forEach((on, x) => on && (d += `M${x + q} ${y + q}h1v1h-1z`)));
  return (
    <svg viewBox={`0 0 ${n} ${n}`} className={className} style={style} shapeRendering="crispEdges" role="img" aria-label="QR Code para entrar no jogo">
      <rect width={n} height={n} fill="#fff" />
      <path d={d} fill={color} />
    </svg>
  );
}
