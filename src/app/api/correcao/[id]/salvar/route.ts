import { NextResponse } from "next/server";
import { saveCorrection, type SaveCorrectionInput } from "@/services/corrections";

/**
 * Grava a correção de um aluno. Rota comum (e não ação do servidor) para não falhar quando o app
 * é atualizado com a tela de correção aberta: a ação antiga deixa de existir, a rota continua igual.
 */
export async function POST(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  let input: SaveCorrectionInput;
  try {
    input = (await req.json()) as SaveCorrectionInput;
  } catch {
    return NextResponse.json({ ok: false, error: "Dados da correção inválidos." }, { status: 400 });
  }
  if (!input?.studentId) return NextResponse.json({ ok: false, error: "Escolha o aluno." }, { status: 400 });
  try {
    const res = await saveCorrection(id, input);
    return NextResponse.json(res, { status: 200 });
  } catch (e) {
    return NextResponse.json({ ok: false, error: e instanceof Error ? e.message : "Erro ao salvar." }, { status: 500 });
  }
}
