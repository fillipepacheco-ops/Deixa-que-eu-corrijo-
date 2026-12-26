import { createHash, randomBytes } from "node:crypto";
import { NextResponse, type NextRequest } from "next/server";
import { caminhoInterno, GOOGLE_APP, GOOGLE_COOKIE, GOOGLE_PORTEIRO } from "@/lib/google-login";

export const dynamic = "force-dynamic";

/** Ida: sorteia um código secreto, guarda no aparelho e segue para a tela do Google. */
export async function GET(request: NextRequest) {
  const v = randomBytes(32).toString("hex");
  const n = createHash("sha256").update(v).digest("hex");
  const res = NextResponse.redirect(`${GOOGLE_PORTEIRO}?app=${GOOGLE_APP}&n=${n}`);
  res.cookies.set(GOOGLE_COOKIE, `${v}|${caminhoInterno(request.nextUrl.searchParams.get("next"))}`, {
    httpOnly: true,
    secure: true,
    sameSite: "lax",
    path: "/auth/google",
    maxAge: 900,
  });
  res.headers.set("Cache-Control", "no-store");
  return res;
}
