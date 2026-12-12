import type { Metadata } from "next";
import Link from "next/link";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { PageHeader, EmptyState } from "@/components/ui/PageHeader";
import { MathPreview } from "@/components/math/MathPreview";
import { BankFilters, type BankFilterValues } from "@/components/banco/BankFilters";
import { BankAddForm } from "@/components/banco/BankAddForm";
import {
  BANK_QUESTIONS,
  BANK_YEARS,
  ENEM_AREAS,
  ENEM_DAY_COUNTS,
  PAS_QUESTIONS,
  PAS2_QUESTIONS,
  PAS3_QUESTIONS,
  ITA_QUESTIONS,
  IME_QUESTIONS,
  AFA_QUESTIONS,
  UNB_QUESTIONS,
  TAXONOMY,
  answerLabel,
  contextItems,
  contextText,
  isPas,
  filterBank,
  numberLabel,
  parseQuery,
  searchHint,
  sourceLabel,
  tagCounts,
} from "@/lib/banco/enem";
import { SelectContextButton } from "@/components/banco/SelectContextButton";
import { SourcePicker } from "@/components/banco/SourcePicker";

export const metadata: Metadata = { title: "Banco de Questões" };

const PER_PAGE = 12;

type SP = Partial<Record<keyof BankFilterValues | "pg", string>>;

export default async function BancoPage({ searchParams }: { searchParams: Promise<SP> }) {
  const sp = await searchParams;
  const values: BankFilterValues = {
    fonte: sp.fonte ?? "",
    ano: sp.ano ?? "",
    area: sp.area ?? "",
    d: sp.d ?? "",
    t: sp.t ?? "",
    s: sp.s ?? "",
    q: sp.q ?? "",
    anuladas: sp.anuladas ?? "",
    avaliacao: sp.avaliacao ?? "",
    tipo: /^[ABCD]$/.test(sp.tipo ?? "") ? sp.tipo! : "",
  };

  // sem prova escolhida (nem busca): primeiro a escolha entre ENEM, PAS 1, PAS 2 e PAS 3
  if (!values.fonte && !values.q && !values.ano && !values.area && !values.d) {
    const keep = values.avaliacao ? `&avaliacao=${encodeURIComponent(values.avaliacao)}` : "";
    const enemYears = [...new Set(BANK_QUESTIONS.filter((q) => !q.src).map((q) => q.y))];
    const pasYears = [...new Set(PAS_QUESTIONS.map((q) => q.y))];
    const pas2Years = [...new Set(PAS2_QUESTIONS.map((q) => q.y))];
    const pas3Years = [...new Set(PAS3_QUESTIONS.map((q) => q.y))];
    const itaYears = [...new Set(ITA_QUESTIONS.map((q) => q.y))];
    const imeYears = [...new Set(IME_QUESTIONS.map((q) => q.y))];
    const afaYears = [...new Set(AFA_QUESTIONS.map((q) => q.y))];
    const unbYears = [...new Set(UNB_QUESTIONS.map((q) => q.y))];
    const span = (ys: number[]) => `${Math.min(...ys)}–${Math.max(...ys)}`;
    return (
      <>
        <PageHeader title="Banco de Questões" description="Escolha a prova. As questões vêm com texto, figuras e gabarito, prontas para entrar nas suas avaliações." />
        <h2 className="mb-3 text-[17px] font-extrabold text-brand-900">Vestibulares e ENEM</h2>
        <SourcePicker
          tiles={[
            { id: "enem", href: `/banco-de-questoes?fonte=enem${keep}`, title: "ENEM", sub: "", mark: "ENEM", tone: "enem", detail: `${ENEM_DAY_COUNTS.d1 + ENEM_DAY_COUNTS.d2} questões · ${span(enemYears)}` },
            { id: "pas1", href: `/banco-de-questoes?fonte=pas1${keep}`, title: "PAS 1 · UnB", sub: "1", mark: "PAS", tone: "pas", detail: `${PAS_QUESTIONS.length} itens · ${span(pasYears)}` },
            { id: "pas2", href: `/banco-de-questoes?fonte=pas2${keep}`, title: "PAS 2 · UnB", sub: "2", mark: "PAS", tone: "pas", detail: `${PAS2_QUESTIONS.length} itens · ${span(pas2Years)}` },
            { id: "pas3", href: `/banco-de-questoes?fonte=pas3${keep}`, title: "PAS 3 · UnB", sub: "3", mark: "PAS", tone: "pas", detail: `${PAS3_QUESTIONS.length} itens · ${span(pas3Years)}` },
            { id: "unb", href: `/banco-de-questoes?fonte=unb${keep}`, title: "Vestibular UnB", sub: "", mark: "UnB", tone: "unb", logo: "/banco/logos/unb.png", detail: `${UNB_QUESTIONS.length} itens · ${span(unbYears)}` },
          ]}
        />
        <h2 className="mt-8 mb-3 text-[17px] font-extrabold text-brand-900">Concursos militares</h2>
        <SourcePicker
          tiles={[
            { id: "ita", href: `/banco-de-questoes?fonte=ita${keep}`, title: "ITA", sub: "", mark: "ITA", tone: "mil", logo: "/banco/logos/ita.png", detail: `${ITA_QUESTIONS.length} questões · ${span(itaYears)}` },
            { id: "ime", href: `/banco-de-questoes?fonte=ime${keep}`, title: "IME", sub: "", mark: "IME", tone: "mil", logo: "/banco/logos/ime.png", detail: `${IME_QUESTIONS.length} questões · ${span(imeYears)}` },
            { id: "afa", href: `/banco-de-questoes?fonte=afa${keep}`, title: "AFA", sub: "", mark: "AFA", tone: "mil", logo: "/banco/logos/afa-oficial.png", detail: `${AFA_QUESTIONS.length} questões · ${span(afaYears)}` },
            { id: "espcex", href: null, title: "EsPCEx", sub: "", mark: "EsPCEx", tone: "mil", detail: "Escola de Cadetes do Exército" },
          ]}
        />
        <p className="mt-6 text-center text-[13px] text-muted">
          Ou{" "}
          <Link href={`/banco-de-questoes?fonte=todas${keep}`} className="font-bold text-brand-700 underline">
            veja tudo junto
          </Link>
          .
        </p>
      </>
    );
  }
  const fonte = values.fonte === "todas" ? null : values.fonte || null;

  // recorte por ano/área: base dos números que aparecem nos filtros
  const base = filterBank(BANK_QUESTIONS, { fonte, ano: Number(values.ano) || null, area: values.area || null, semAnuladas: values.anuladas === "nao", tipo: /^(pas|unb)/.test(values.fonte) ? values.tipo || null : null });
  const counts = tagCounts(base);
  const found = filterBank(base, { d: values.d || null, t: values.t || null, s: values.s || null, q: values.q || null });
  // "times de futebol de 2025": se a questão com todas as palavras é de outro ano, avisa e leva até ela
  const hint = searchHint(filterBank(base, { d: values.d || null, t: values.t || null, s: values.s || null }), { q: values.q || null });
  const hintLink = (ano: number) => {
    const nq = parseQuery(values.q);
    const p = new URLSearchParams();
    for (const [k, v] of Object.entries(values)) if (v && k !== "q") p.set(k, v);
    p.set("q", values.q.replace(String(nq.ano), String(ano)));
    return `/banco-de-questoes?${p}`;
  };
  const pages = Math.max(1, Math.ceil(found.length / PER_PAGE));
  const page = Math.min(pages, Math.max(1, Number(sp.pg) || 1));
  const shown = found.slice((page - 1) * PER_PAGE, page * PER_PAGE);

  const supabase = await createClient();
  const { data: assessments } = await supabase
    .from("assessments")
    .select("id, title, classes(name)")
    .order("created_at", { ascending: false })
    .limit(200);
  const options = (assessments ?? []).map((a) => {
    const cls = (a.classes as { name?: string } | null)?.name;
    return { id: a.id as string, label: cls ? `${a.title} · ${cls}` : (a.title as string) };
  });

  const link = (pg: number) => {
    const p = new URLSearchParams();
    for (const [k, v] of Object.entries(values)) if (v) p.set(k, v);
    if (pg > 1) p.set("pg", String(pg));
    return `/banco-de-questoes${p.size ? `?${p}` : ""}`;
  };

  return (
    <>
      <PageHeader
        title="Banco de Questões"
        description="Questões com texto, figuras e gabarito, prontas para entrar nas suas avaliações. Questões do mesmo texto-base levam o texto uma vez só. O enunciado já sai com a origem e o ano."
      />

      <div className="mb-4 flex flex-wrap items-center gap-2 text-[13px] font-bold">
        <Link
          href={`/banco-de-questoes${values.avaliacao ? `?avaliacao=${encodeURIComponent(values.avaliacao)}` : ""}`}
          className="rounded-full border border-line bg-white px-3.5 py-1.5 text-brand-700 hover:bg-brand-50"
        >
          ← Escolher a prova
        </Link>
        <span className="rounded-full bg-brand-900 px-3.5 py-1.5 text-white">
          {values.fonte === "enem" ? "ENEM" : values.fonte === "pas1" ? "PAS 1 · UnB" : values.fonte === "pas2" ? "PAS 2 · UnB" : values.fonte === "pas3" ? "PAS 3 · UnB" : values.fonte === "unb" ? "Vestibular UnB" : values.fonte === "ita" ? "ITA" : values.fonte === "ime" ? "IME" : values.fonte === "afa" ? "AFA" : "Todas as provas"}
        </span>
      </div>

      <div className="mb-5 rounded-2xl border border-line bg-white p-4">
        <BankFilters values={values} years={BANK_YEARS} areas={ENEM_AREAS} taxonomy={TAXONOMY} counts={counts} />
      </div>

      <p className="mb-3 text-[13px] font-semibold text-muted">
        {found.length} {found.length === 1 ? "questão encontrada" : "questões encontradas"}
        {pages > 1 && ` · página ${page} de ${pages}`}
      </p>
      {hint && (
        <p className="mb-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-[14px] text-amber-900">
          Nenhuma questão de {parseQuery(values.q).ano} tem todas essas palavras
          {found.length > 0 ? " (abaixo, as mais parecidas)" : ""}. Com todas elas, há {hint.total === 1 ? "1 questão" : `${hint.total} questões`} em{" "}
          {hint.anos.map((a, i) => (
            <span key={a}>
              {i > 0 && (i === hint.anos.length - 1 ? " e " : ", ")}
              <Link href={hintLink(a)} className="font-bold underline">
                {a}
              </Link>
            </span>
          ))}
          .
        </p>
      )}

      {found.length === 0 ? (
        <EmptyState title="Nenhuma questão com esses filtros" text="Tente outro conteúdo, outro ano ou uma palavra diferente na busca." />
      ) : (
        <BankAddForm assessments={options} defaultAssessment={values.avaliacao || undefined}>
          <div className="space-y-4">
            {shown.map((q, qi) => {
              const ctx = contextText(q);
              const group = ctx ? contextItems(q) : [];
              const firstOnPage = ctx && shown.findIndex((x) => x.ctx === q.ctx) === qi;
              const word = isPas(q) ? ["item", "itens"] : ["questão", "questões"];
              const range = group.length > 1 ? `${word[1]} ${group[0].n} a ${group[group.length - 1].n}` : `${word[0]} ${q.n}`;
              return (
              <article key={q.id} className="rounded-2xl border border-line bg-white has-checked:border-brand-500 has-checked:ring-2 has-checked:ring-brand-100">
                <label className="flex cursor-pointer items-start gap-3 border-b border-line px-4 py-3">
                  <input type="checkbox" name="ids" value={q.id} className="mt-0.5 h-5 w-5 shrink-0 accent-[#137a1a]" />
                  <span className="min-w-0 flex-1">
                    <span className="block text-[13px] font-extrabold text-brand-900">
                      {sourceLabel(q)} · {numberLabel(q)}
                      {q.nul && <span className="ml-2 rounded-full bg-red-50 px-2 py-0.5 text-[11px] font-bold uppercase text-red-700">Anulada</span>}
                    </span>
                    <span className="mt-1 flex flex-wrap gap-1.5">
                      {q.tags.map(([d, t, s]) => (
                        <span key={`${d}${t}${s}`} className="rounded-full bg-brand-50 px-2 py-0.5 text-[11px] font-semibold text-brand-700">
                          {d} › {t} › {s}
                        </span>
                      ))}
                    </span>
                  </span>
                </label>
                <div className="px-4 py-3 text-[14px] leading-relaxed text-ink">
                  {ctx && (
                    <details open={!!firstOnPage} className="mb-3 rounded-xl border border-brand-100 bg-brand-50/60 px-3 py-2">
                      <summary className="cursor-pointer text-[13px] font-bold text-brand-900">
                        Texto-base ({range}){!firstOnPage && " — o mesmo do item anterior"}
                      </summary>
                      <MathPreview text={ctx} className="mt-2 space-y-1.5" />
                      {group.length > 1 && (
                        <div className="mt-2">
                          <SelectContextButton ids={group.map((x) => x.id)} label={`Marcar ${isPas(q) ? "os" : "as"} ${group.length} ${word[1]} deste texto`} />
                        </div>
                      )}
                    </details>
                  )}
                  <MathPreview text={q.st} className="space-y-1.5" />
                  <div className="mt-3 space-y-1.5">
                    {q.op.map((o, i) =>
                      o.trim() ? (
                        <div key={i} className="flex gap-2">
                          <b className="w-6 shrink-0 text-brand-700">{"ABCDE"[i]}</b>
                          <MathPreview text={o} className="min-w-0 flex-1" />
                        </div>
                      ) : null,
                    )}
                  </div>
                  <details className="mt-3 text-[13px]">
                    <summary className="cursor-pointer font-semibold text-brand-700">Ver gabarito</summary>
                    <p className="mt-1 font-bold text-brand-900">{answerLabel(q)}</p>
                  </details>
                  {isPas(q) && q.type === "true_false" && <p className="mt-2 text-[12px] text-muted">Item de certo ou errado: entra na avaliação como “Certo ou errado”.</p>}
                </div>
              </article>
              );
            })}
          </div>

          {pages > 1 && (
            <nav className="mt-5 flex items-center justify-center gap-2 text-[14px] font-semibold">
              {page > 1 && (
                <Link href={link(page - 1)} className="inline-flex items-center gap-1 rounded-xl border border-line bg-white px-3 py-2 text-brand-900">
                  <ChevronLeft size={16} /> Anterior
                </Link>
              )}
              <span className="px-2 text-muted">
                {page} / {pages}
              </span>
              {page < pages && (
                <Link href={link(page + 1)} className="inline-flex items-center gap-1 rounded-xl border border-line bg-white px-3 py-2 text-brand-900">
                  Próxima <ChevronRight size={16} />
                </Link>
              )}
            </nav>
          )}
        </BankAddForm>
      )}
    </>
  );
}
