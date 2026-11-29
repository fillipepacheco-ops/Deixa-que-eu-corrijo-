import Link from "next/link";

export interface SourceTile {
  id: string;
  href: string | null;
  title: string;
  sub: string;
  detail: string;
  tone: "enem" | "pas";
  mark: string;
}

/**
 * Escolha da prova antes do banco: um cartão para cada (ENEM, PAS 1, PAS 2, PAS 3).
 * Marcas próprias do app (sigla e cor); não são os logotipos oficiais.
 */
export function SourcePicker({ tiles }: { tiles: SourceTile[] }) {
  return (
    <div className="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4">
      {tiles.map((t) => {
        const badge = (
          <div
            className={`grid aspect-square w-full place-items-center rounded-[22px] shadow-sm ${
              t.href ? "" : "opacity-45 grayscale"
            } ${t.tone === "enem" ? "bg-gradient-to-br from-[#1d4ed8] to-[#0b2f7a]" : "bg-gradient-to-br from-[#1a8f3c] to-[#0b3b29]"}`}
          >
            <div className="text-center leading-none text-white">
              <div className={`font-black tracking-tight ${t.tone === "enem" ? "text-[34px] sm:text-[44px]" : "text-[30px] sm:text-[38px]"}`}>{t.mark}</div>
              {t.tone === "pas" && <div className="mt-1 text-[44px] font-black sm:text-[56px]">{t.sub}</div>}
            </div>
          </div>
        );
        const body = (
          <>
            {badge}
            <div className="mt-2.5 text-center">
              <p className="text-[15px] font-extrabold text-brand-900">{t.title}</p>
              <p className="text-[12px] font-semibold text-muted">{t.detail}</p>
            </div>
          </>
        );
        return t.href ? (
          <Link key={t.id} href={t.href} className="group rounded-3xl border border-line bg-white p-3 transition hover:-translate-y-0.5 hover:shadow-md sm:p-4">
            {body}
          </Link>
        ) : (
          <div key={t.id} className="relative rounded-3xl border border-line bg-white p-3 sm:p-4" aria-disabled>
            <span className="absolute right-3 top-3 z-10 rounded-full bg-brand-50 px-2 py-0.5 text-[10px] font-extrabold text-brand-700">EM BREVE</span>
            {body}
          </div>
        );
      })}
    </div>
  );
}
