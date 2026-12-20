import { NextResponse } from "next/server";
import { toArrayBuffer } from "@/lib/bytes";
import { createClient } from "@/lib/supabase/server";
import { buildDocPdf } from "@/services/planning-data";
import { fileNameFor } from "@/lib/planning/schedule";

export const runtime = "nodejs";
export const maxDuration = 60;

/** PDF do planejamento preenchido no modelo da escola. ?baixar=1 → download. */
export async function GET(request: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const supabase = await createClient();
  const built = await buildDocPdf(supabase, id);
  if (!built) return NextResponse.json({ error: "Planejamento não encontrado." }, { status: 404 });
  const download = new URL(request.url).searchParams.has("baixar");
  const name = fileNameFor(built.title);
  return new NextResponse(toArrayBuffer(built.bytes), {
    headers: {
      "Content-Type": "application/pdf",
      "Content-Disposition": `${download ? "attachment" : "inline"}; filename="${name}"`,
      "Cache-Control": "no-store",
    },
  });
}
