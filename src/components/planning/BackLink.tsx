import Link from "next/link";
import { ArrowLeft } from "lucide-react";

/** "← Voltar" no topo das telas do Planejamento (no app instalado não há botão do navegador). */
export function BackLink({ href, label = "Voltar" }: { href: string; label?: string }) {
  return (
    <Link href={href} className="mb-3 inline-flex items-center gap-1.5 rounded-lg px-2 py-1.5 -ml-2 text-[15px] font-bold text-brand-700 hover:bg-brand-50">
      <ArrowLeft className="h-5 w-5" /> {label}
    </Link>
  );
}
