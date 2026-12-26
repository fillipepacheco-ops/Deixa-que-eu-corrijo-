import type { Metadata } from "next";
import { BrandBackground } from "@/components/billing/PlanCard";
import { Logo } from "@/components/brand/Logo";
import { caminhoInterno } from "@/lib/google-login";
import { PhoneForm } from "./PhoneForm";

export const metadata: Metadata = { title: "Falta só o WhatsApp" };

/** Primeira entrada pelo Google: completa o cadastro com o WhatsApp. */
export default async function BemVindoPage({ searchParams }: { searchParams: Promise<{ next?: string }> }) {
  const { next } = await searchParams;
  return (
    <BrandBackground>
      <div className="mx-auto grid min-h-dvh max-w-md content-center gap-6 px-5 py-8">
        <span className="inline-flex w-fit rounded-2xl bg-white px-3 py-2 shadow-lg">
          <Logo height={38} />
        </span>
        <section className="rounded-3xl bg-white p-6 shadow-2xl sm:p-8">
          <h1 className="text-2xl font-extrabold tracking-tight text-brand-900">Conta criada!</h1>
          <p className="mt-1 text-sm text-muted">Falta só o seu WhatsApp, para suporte e avisos da assinatura.</p>
          <PhoneForm next={caminhoInterno(next)} />
        </section>
      </div>
    </BrandBackground>
  );
}
