"use client";

import { Analytics, type BeforeSendEvent } from "@vercel/analytics/next";

const PAGES = ["/", "/planos", "/assinar", "/login"];

/** Conta visitas só nas páginas de venda. Do endereço, manda só a origem da campanha (utm), nunca e-mail ou código. */
function clean(event: BeforeSendEvent): BeforeSendEvent | null {
  const url = new URL(event.url);
  if (!PAGES.includes(url.pathname)) return null;
  const keep = new URLSearchParams();
  url.searchParams.forEach((v, k) => {
    if (/^utm_(source|medium|campaign|content|term)$/.test(k)) keep.set(k, v);
  });
  url.search = keep.toString();
  url.hash = "";
  return { ...event, url: url.toString() };
}

export function VisitCounter() {
  return <Analytics beforeSend={clean} />;
}
