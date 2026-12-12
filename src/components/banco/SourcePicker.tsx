import Link from "next/link";

export interface SourceTile {
  id: string;
  href: string | null;
  title: string;
  sub: string;
  detail: string;
  tone: "enem" | "pas" | "mil" | "unb";
  mark: string;
  /** logo da prova (tirada da capa do caderno oficial) */
  logo?: string;
}

/**
 * Escolha da prova antes do banco: um cartão para cada (ENEM, PAS 1, PAS 2, PAS 3, Vestibular UnB).
 * Logos do ENEM e do PAS (enviadas pelo gestor); o PAS leva a etapa num selo.
 */
export function SourcePicker({ tiles }: { tiles: SourceTile[] }) {
  return (
    <div className="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4">
      {tiles.map((t) => {
        const badge = (
          <div
            className={`relative grid aspect-square w-full place-items-center overflow-hidden rounded-[22px] border border-line p-2 shadow-sm ${t.tone === "pas" ? "bg-gradient-to-br from-[#e8e7e3] to-[#f7f7f7]" : t.logo ? "bg-white" : "bg-white"} ${
              t.href ? "" : "opacity-45 grayscale"
            }`}
          >
            {t.logo ? (
              // eslint-disable-next-line @next/next/no-img-element
              <span className="absolute inset-[7%] flex items-center justify-center">
                <img src={t.logo} alt={t.title} className="block max-h-full max-w-full object-contain" />
              </span>
            ) : t.tone === "unb" ? (
              <span className="absolute inset-2 grid place-items-center rounded-[16px] bg-gradient-to-br from-[#003a70] to-[#00703c] text-center">
                <span className="leading-none">
                  <span className="block text-[34px] font-black tracking-tight text-white sm:text-[46px]">UnB</span>
                  <span className="mt-1 block text-[10px] font-extrabold uppercase tracking-[0.18em] text-white/85 sm:text-[12px]">Vestibular</span>
                </span>
              </span>
            ) : t.tone === "mil" ? (
              <span className="absolute inset-2 grid place-items-center rounded-[16px] bg-gradient-to-br from-[#0f2a4a] to-[#1f4f82] text-center">
                <span className="text-[30px] font-black tracking-wide text-white sm:text-[40px]">{t.mark}</span>
              </span>
            ) : (
              // eslint-disable-next-line @next/next/no-img-element
              <span className={`absolute flex items-center justify-center ${t.tone === "enem" ? "inset-[9%]" : "inset-2"}`}>
                <img
                  src={t.tone === "enem" ? "/banco/logos/enem.png" : "/banco/logos/pas.jpg"}
                  alt={t.title}
                  className={t.tone === "enem" ? "block max-h-full max-w-full object-contain" : "block h-full w-full object-contain"}
                />
              </span>
            )}
            {t.tone === "pas" && (
              <span className={`absolute bottom-2 right-2 grid h-9 w-9 place-items-center rounded-full text-[20px] font-black shadow sm:h-11 sm:w-11 sm:text-[24px] ${
                  t.id === "pas2" ? "bg-[#f5c400] text-[#3a2e00]" : t.id === "pas3" ? "bg-[#1f8a4c] text-white" : "bg-[#1a5aa6] text-white"
                }`}>
                {t.sub}
              </span>
            )}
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
