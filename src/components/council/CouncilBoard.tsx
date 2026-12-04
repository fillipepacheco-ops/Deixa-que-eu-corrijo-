"use client";

import { useState, useTransition } from "react";
import { Brain, Check, Loader2, Moon, NotebookPen } from "lucide-react";
import { COUNCIL_FLAGS, NEURO_SUGGESTIONS } from "@/lib/council/flags";
import { saveCouncilRecord, saveNeuro } from "@/services/council";

export interface CouncilStudent {
  id: string;
  name: string;
  roll: number | null;
  inactive: boolean;
  inactiveReason: string | null;
  neuro: string | null;
  scores: (number | null)[];
  average: number | null;
  flags: string[];
  note: string;
}

const num = (v: number) => v.toLocaleString("pt-BR", { maximumFractionDigits: 1 });

const TONE: Record<string, { on: string; off: string }> = {
  bom: { on: "bg-brand-500 text-white ring-brand-500", off: "bg-white text-brand-700 ring-brand-200" },
  atencao: { on: "bg-orange-500 text-white ring-orange-500", off: "bg-white text-orange-800 ring-orange-200" },
  apoio: { on: "bg-sky-600 text-white ring-sky-600", off: "bg-white text-sky-800 ring-sky-200" },
};

/**
 * Conselho de Classe de uma turma no bimestre: cada aluno com as notas, a média,
 * os registros (um toque marca/desmarca e já salva), a observação e a neurodivergência.
 */
export function CouncilBoard({
  period,
  className,
  termLabel,
  assessments,
  students,
}: {
  period: string;
  className: string;
  termLabel: string;
  assessments: { id: string; title: string; max: number }[];
  students: CouncilStudent[];
}) {
  const [filter, setFilter] = useState<"todos" | "neuro" | "registros" | "abaixo">("todos");
  const neuroCount = students.filter((s) => s.neuro).length;
  const withFlags = students.filter((s) => s.flags.length || s.note).length;
  const below = students.filter((s) => s.average !== null && s.average < 6).length;
  const shown = students.filter((s) =>
    filter === "neuro" ? !!s.neuro : filter === "registros" ? s.flags.length > 0 || !!s.note : filter === "abaixo" ? s.average !== null && s.average < 6 : true,
  );
  const tab = (id: typeof filter, label: string, n?: number) => (
    <button
      type="button"
      onClick={() => setFilter(id)}
      className={`rounded-full px-3 py-1.5 text-[13px] font-bold ${filter === id ? "bg-brand-900 text-white" : "bg-white text-brand-900 ring-1 ring-line"}`}
    >
      {label}
      {n !== undefined && <span className="ml-1 opacity-60">{n}</span>}
    </button>
  );

  return (
    <section>
      <div className="mb-3 flex flex-wrap items-end justify-between gap-2">
        <div>
          <h2 className="text-[19px] font-extrabold text-brand-900">
            {className} · {termLabel}
          </h2>
          <p className="text-[13px] text-muted">
            {assessments.length
              ? `${assessments.length} ${assessments.length === 1 ? "avaliação" : "avaliações"} no bimestre: ${assessments.map((a) => a.title).join(" · ")}`
              : "Nenhuma avaliação com nota neste bimestre ainda."}
          </p>
        </div>
      </div>
      <div className="mb-4 flex flex-wrap gap-2">
        {tab("todos", "Todos", students.length)}
        {tab("neuro", "Neurodivergentes", neuroCount)}
        {tab("registros", "Com registros", withFlags)}
        {tab("abaixo", "Média abaixo de 6", below)}
      </div>

      {shown.length === 0 ? (
        <p className="rounded-2xl border border-line bg-white p-6 text-center text-[14px] text-muted">Ninguém neste filtro.</p>
      ) : (
        <ul className="space-y-3">
          {shown.map((s) => (
            <StudentCard key={s.id} s={s} period={period} assessments={assessments} />
          ))}
        </ul>
      )}
    </section>
  );
}

function StudentCard({ s, period, assessments }: { s: CouncilStudent; period: string; assessments: { id: string; title: string; max: number }[] }) {
  const [flags, setFlags] = useState(s.flags);
  const [note, setNote] = useState(s.note);
  const [savedNote, setSavedNote] = useState(s.note);
  const [neuro, setNeuro] = useState(s.neuro ?? "");
  const [editNeuro, setEditNeuro] = useState(false);
  const [error, setError] = useState("");
  const [pending, start] = useTransition();
  const [ok, setOk] = useState(false);

  const save = (nextFlags: string[], nextNote: string) =>
    start(async () => {
      const r = await saveCouncilRecord(s.id, period, nextFlags, nextNote);
      if ("error" in r && r.error) setError(r.error);
      else {
        setError("");
        setSavedNote(nextNote);
        setOk(true);
        setTimeout(() => setOk(false), 1500);
      }
    });
  const toggle = (id: string) => {
    const next = flags.includes(id) ? flags.filter((f) => f !== id) : [...flags, id];
    setFlags(next);
    save(next, note);
  };
  const saveNeuroValue = (value: string) =>
    start(async () => {
      const r = await saveNeuro(s.id, value);
      if ("error" in r && r.error) setError(r.error);
      else {
        setError("");
        setNeuro(value.trim());
        setEditNeuro(false);
      }
    });

  const isNeuro = !!neuro.trim();
  return (
    <li
      className={`rounded-2xl border p-4 ${
        isNeuro ? "border-violet-300 bg-violet-50/70 shadow-[inset_4px_0_0_0_rgb(139_92_246)]" : s.inactive ? "border-line bg-gray-50" : "border-line bg-white"
      }`}
    >
      <div className="flex flex-wrap items-start gap-3">
        <span className="w-7 shrink-0 pt-0.5 text-right text-[14px] font-bold tabular-nums text-muted">{s.roll ?? "–"}</span>
        <div className="min-w-0 flex-1">
          <p className={`text-[16px] font-extrabold ${s.inactive ? "text-gray-400" : "text-brand-900"}`}>{s.name}</p>
          <div className="mt-1 flex flex-wrap items-center gap-1.5">
            {isNeuro && (
              <span className="inline-flex items-center gap-1 rounded-full bg-violet-600 px-2.5 py-0.5 text-[12px] font-bold text-white">
                <Brain size={13} /> Neurodivergente · {neuro}
              </span>
            )}
            {s.inactive && (
              <span className="inline-flex items-center gap-1 rounded-full bg-gray-200 px-2.5 py-0.5 text-[12px] font-bold text-gray-700">
                <Moon size={12} /> {s.inactiveReason || "Não frequenta mais"}
              </span>
            )}
            <button type="button" onClick={() => setEditNeuro(!editNeuro)} className="text-[12px] font-bold text-violet-700 underline">
              {isNeuro ? "Alterar neurodivergência" : "É neurodivergente?"}
            </button>
          </div>
        </div>
        <div className="text-right">
          <p className="text-[11px] font-bold uppercase text-muted">Média</p>
          <p className={`text-[24px] font-extrabold leading-none ${s.average === null ? "text-gray-300" : s.average < 6 ? "text-red-600" : "text-brand-700"}`}>
            {s.average === null ? "—" : num(s.average)}
          </p>
        </div>
      </div>

      {editNeuro && (
        <form
          className="mt-3 rounded-xl border border-violet-200 bg-white p-3"
          onSubmit={(e) => {
            e.preventDefault();
            saveNeuroValue(String(new FormData(e.currentTarget).get("neuro") ?? ""));
          }}
        >
          <p className="mb-2 text-[13px] text-ink">O que o aluno tem? (deixe em branco se não for neurodivergente)</p>
          <div className="mb-2 flex flex-wrap gap-1.5">
            {NEURO_SUGGESTIONS.map((n) => (
              <button
                key={n}
                type="button"
                onClick={(e) => {
                  const input = (e.currentTarget.form?.elements.namedItem("neuro") as HTMLInputElement | null) ?? null;
                  if (input) input.value = input.value.trim() ? `${input.value.trim()}, ${n}` : n;
                }}
                className="rounded-lg border border-violet-200 bg-violet-50 px-2.5 py-1 text-[12px] font-semibold text-violet-800"
              >
                + {n}
              </button>
            ))}
          </div>
          <div className="flex gap-2">
            <input name="neuro" defaultValue={neuro} placeholder="Ex.: TEA, TDAH" className="field" />
            <button className="shrink-0 rounded-xl bg-violet-700 px-4 text-[14px] font-bold text-white" disabled={pending}>
              Salvar
            </button>
          </div>
        </form>
      )}

      {assessments.length > 0 && (
        <div className="mt-3 flex flex-wrap gap-1.5">
          {assessments.map((a, i) => (
            <span key={a.id} className="rounded-lg bg-white px-2.5 py-1 text-[12px] ring-1 ring-line" title={a.title}>
              <span className="text-muted">{a.title.length > 22 ? `${a.title.slice(0, 21)}…` : a.title}: </span>
              <b className="text-ink">{s.scores[i] === null ? "—" : `${num(s.scores[i] as number)}/${num(a.max)}`}</b>
            </span>
          ))}
        </div>
      )}

      <div className="mt-3 flex flex-wrap gap-1.5">
        {COUNCIL_FLAGS.map((f) => {
          const on = flags.includes(f.id);
          return (
            <button
              key={f.id}
              type="button"
              onClick={() => toggle(f.id)}
              className={`rounded-full px-3 py-1.5 text-[13px] font-bold ring-1 transition active:scale-95 ${on ? TONE[f.tone].on : TONE[f.tone].off}`}
            >
              {on && <Check size={13} className="mr-1 inline" />}
              {f.label}
            </button>
          );
        })}
      </div>

      <div className="mt-3 flex items-start gap-2">
        <NotebookPen size={16} className="mt-2.5 shrink-0 text-muted" />
        <textarea
          value={note}
          onChange={(e) => setNote(e.target.value)}
          onBlur={() => note !== savedNote && save(flags, note)}
          rows={note ? 2 : 1}
          placeholder="Observação para o conselho"
          className="field min-h-10 py-2 text-[14px]"
        />
      </div>
      <p className="mt-1 h-4 text-right text-[12px]">
        {pending ? (
          <span className="inline-flex items-center gap-1 text-muted">
            <Loader2 size={12} className="animate-spin" /> salvando…
          </span>
        ) : error ? (
          <span className="text-red-700">{error}</span>
        ) : ok ? (
          <span className="text-brand-700">salvo ✓</span>
        ) : null}
      </p>
    </li>
  );
}
