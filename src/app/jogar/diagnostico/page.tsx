import type { Metadata, Viewport } from "next";
import { LeaveProbe } from "./LeaveProbe";

export const metadata: Metadata = { title: "Modo Game — teste de saída" };
export const viewport: Viewport = { themeColor: "#0b3b29", width: "device-width", initialScale: 1, maximumScale: 1 };

/** Página de teste: mostra o que o celular "percebe" quando o aluno sai da tela. */
export default function Page() {
  return <LeaveProbe />;
}
