import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { SalesPage } from "@/components/sales/SalesPage";
import { createClient } from "@/lib/supabase/server";

export const metadata: Metadata = {
  description: "Monte a prova, corrija o cartão-resposta pela câmera e organize as notas. Teste 14 dias grátis, sem cartão.",
};

/** Quem está logado vai para o app; visitante vê a página de vendas. */
export default async function Home() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (user) redirect("/dashboard");
  return <SalesPage />;
}
