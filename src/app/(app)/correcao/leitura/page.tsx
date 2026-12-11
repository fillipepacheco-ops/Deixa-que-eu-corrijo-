import type { Metadata } from "next";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { ScanStation } from "@/components/correction/ScanStation";

export const metadata: Metadata = { title: "Ler cartões de todas as turmas" };

/** Leitura contínua: a câmera reconhece a avaliação, a turma e o aluno de cada cartão. */
export default function LeituraContinuaPage() {
  return (
    <>
      <Link href="/correcao" className="mb-4 inline-flex items-center gap-1.5 text-sm font-semibold text-brand-700 hover:underline">
        <ArrowLeft size={16} /> Correção
      </Link>
      <h1 className="mb-1 text-[24px] font-extrabold tracking-tight text-brand-900 sm:text-[28px]">Ler cartões de todas as turmas</h1>
      <p className="mb-5 text-[14px] text-muted">
        Passe os cartões um atrás do outro, de qualquer turma ou prova. O app descobre de quem é cada cartão, corrige e guarda a nota na turma certa.
      </p>
      <ScanStation contexts={[]} />
    </>
  );
}
