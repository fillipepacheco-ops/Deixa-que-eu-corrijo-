import type { Metadata } from "next";
import { SalesPage } from "@/components/sales/SalesPage";

export const metadata: Metadata = {
  title: "Planos",
  description: "Monte a prova, corrija o cartão-resposta pela câmera e organize as notas. Teste 14 dias grátis, sem cartão.",
};

export default function PlanosPage() {
  return <SalesPage />;
}
