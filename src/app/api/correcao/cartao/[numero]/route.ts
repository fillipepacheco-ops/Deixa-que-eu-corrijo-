import { NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";
import { assessmentOfSheet, loadCorrectionContext } from "@/services/correction-context";

/** Leitura contínua: a partir do número do cartão, devolve a avaliação, a turma e os alunos. */
export async function GET(_req: Request, { params }: { params: Promise<{ numero: string }> }) {
  const n = Number((await params).numero);
  if (!Number.isInteger(n) || n <= 0) return NextResponse.json({ ok: false, error: "Cartão inválido." }, { status: 400 });
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) return NextResponse.json({ ok: false, error: "401 session" }, { status: 401 });
  const id = await assessmentOfSheet(supabase, n);
  if (!id) return NextResponse.json({ ok: false, error: "Este cartão não é de nenhuma avaliação sua (ou a avaliação foi apagada)." }, { status: 404 });
  const ctx = await loadCorrectionContext(supabase, id);
  if (!ctx) return NextResponse.json({ ok: false, error: "Avaliação não encontrada." }, { status: 404 });
  return NextResponse.json({ ok: true, context: ctx }, { headers: { "Cache-Control": "no-store" } });
}
