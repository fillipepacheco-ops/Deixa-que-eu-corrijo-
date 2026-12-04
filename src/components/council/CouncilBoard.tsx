"use client";

import { useState, useTransition } from "react";
import { Brain, Check, ClipboardList, Loader2, Moon, NotebookPen, X } from "lucide-react";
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

type Assessment = { id: string; title: string; max: number };

const num = (v: number) => v.toLocaleString("pt-BR", { maximumFractionDigits: 1 });
const FLAG = Object.fromEntries(COUNCIL_FLAGS.map((f) => [f.id, f]));

const TONE: Record<string, { on: string; off: string; dot: string }> = {
  bom: { on: "bg-brand-500 text-white ring-brand-500", off: "bg-white text-brand-700 ring-brand-200", dot: "bg-brand-50 text-brand-800" },
  atencao: { on: "bg-orange-500 text-white ring-orange-500", off: "bg-white text-orange-800 ring-orange-200", dot: "bg-orange-50 text-orange-800" },
  apoio: { on: "bg-sky-600 text-white ring-sky-600", off: "bg-white text-sky-800 ring-sky-200", dot: "bg-sky-50 text-sky-800" },
};

/**
 * Conselho de Classe: lista limpa (nº, nome, média e um resumo dos registros).
 * O ícone de cada aluno abre os registros; "Classificar neurodivergência" passa pela turma toda.
 */
export function CouncilBoard({
  period,
  className,
  termLabel,
  assessments,
  students: initial,
}: {
  period: string;
  className: string;
  termLabel: string;
  assessments: Assessment[];
  students: CouncilStudent[];
}) {
  const [students, setStudents] = useState(initial);
  const [filter, setFilter] = useState<"todos" | "neuro" | "registros" | "abaixo">("todos");
  const [openId, setOpenId] = useState<string | null>(null);
  const [classify, setClassify] = useState(false);
  const update = (id: string, patch: Partial<CouncilStudent>) => setStudents((list) => list.map((s) => (s.id === id ? { ...s, ...patch } : s)));

  const active = students.filter((s) => !s.inactive);
  const neuroCount = students.filter((s) => s.neuro).length;
  const withFlags = students.filter((s) => s.flags.length || s.note).length;
  const below = students.filter((s) => s.average !== null && s.average < 6).length;
  const graded = active.filter((s) => s.average !== null);
  const classAvg = graded.length ? graded.reduce((a, s) => a + (s.average as number), 0) / graded.length : null;
  const shown = students.filter((s) =>
    filter === "neuro" ? !!s.neuro : filter === "registros" ? s.flags.length > 0 || !!s.note : filter === "abaixo" ? s.average !== null && s.average < 6 : true,
  );
  const open = students.find((s) => s.id === openId) ?? null;

  const tab = (id: typeof filter, label: string, n: number) => (
    <button
      type="button"
      onClick={() => setFilter(id)}
      className={`rounded-full px-3 py-1.5 text-[13px] font-bold ${filter === id ? "bg-brand-900 text-white" : "bg-white text-brand-900 ring-1 ring-line"}`}
    >
      {label} <span className="opacity-60">{n}</span>
    </button>
  );

  return (
    <section>
      <div className="mb-3 flex flex-wrap items-end justify-between gap-3">
        <div className="min-w-0">
          <h2 className="text-[19px] font-extrabold text-brand-900">
            {className} · {termLabel}
          </h2>
          <p className="text-[13px] text-muted">
            {assessments.length
              ? `${assessments.length} ${assessments.length === 1 ? "avaliação" : "avaliações"} no bimestre`
              : "Nenhuma avaliação com nota neste bimestre ainda"}
            {classAvg !== null && ` · média da turma ${num(classAvg)}`}
          </p>
        </div>
        <button
          type="button"
          onClick={() => setClassify(!classify)}
          className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-[14px] font-bold ${
            classify ? "bg-violet-700 text-white" : "bg-violet-50 text-violet-800 ring-1 ring-violet-200"
          }`}
        >
          <Brain size={16} /> {classify ? "Voltar à lista" : "Classificar neurodivergência"}
        </button>
      </div>

      {classify ? (
        <NeuroClassifier students={students} onSaved={(id, neuro) => update(id, { neuro })} />
      ) : (
        <>
          <div className="mb-3 flex flex-wrap gap-2">
            {tab("todos", "Todos", students.length)}
            {tab("neuro", "Neurodivergentes", neuroCount)}
            {tab("registros", "Com registros", withFlags)}
            {tab("abaixo", "Média abaixo de 6", below)}
          </div>
          <ul className="divide-y divide-line overflow-hidden rounded-2xl border border-line bg-white">
            {shown.length === 0 && <li className="p-6 text-center text-[14px] text-muted">Ninguém neste filtro.</li>}
            {shown.map((s) => (
              <li key={s.id} className={s.neuro ? "bg-violet-50/70 shadow-[inset_4px_0_0_0_rgb(139_92_246)]" : s.inactive ? "bg-gray-50" : ""}>
                <button type="button" onClick={() => setOpenId(s.id)} className="flex w-full items-center gap-3 px-4 py-3 text-left hover:bg-brand-50/40">
                  <span className="w-6 shrink-0 text-right text-[13px] font-bold tabular-nums text-muted">{s.roll ?? "–"}</span>
                  <span className="min-w-0 flex-1">
                    <span className={`block truncate text-[15px] font-semibold ${s.inactive ? "text-gray-400" : "text-brand-900"}`}>{s.name}</span>
                    {(s.neuro || s.inactive || s.flags.length > 0 || s.note) && (
                      <span className="mt-0.5 flex flex-wrap items-center gap-1">
                        {s.neuro && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-violet-600 px-2 py-0.5 text-[11px] font-bold text-white">
                            <Brain size={11} /> {s.neuro}
                          </span>
                        )}
                        {s.inactive && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-gray-200 px-2 py-0.5 text-[11px] font-bold text-gray-700">
                            <Moon size={11} /> {s.inactiveReason || "Não frequenta"}
                          </span>
                        )}
                        {s.flags.map((f) =>
                          FLAG[f] ? (
                            <span key={f} className={`rounded-full px-2 py-0.5 text-[11px] font-bold ${TONE[FLAG[f].tone].dot}`}>
                              {FLAG[f].label}
                            </span>
                          ) : null,
                        )}
                        {s.note && <NotebookPen size={13} className="text-muted" aria-label="tem observação" />}
                      </span>
                    )}
                  </span>
                  <span
                    className={`w-11 shrink-0 text-right text-[18px] font-extrabold tabular-nums ${
                      s.average === null ? "text-gray-300" : s.average < 6 ? "text-red-600" : "text-brand-700"
                    }`}
                  >
                    {s.average === null ? "—" : num(s.average)}
                  </span>
                  <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-brand-50 text-brand-700" aria-label="Abrir registros">
                    <ClipboardList size={18} />
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </>
      )}

      {open && (
        <RecordSheet key={open.id} s={open} period={period} assessments={assessments} onClose={() => setOpenId(null)} onSaved={(patch) => update(open.id, patch)} />
      )}
    </section>
  );
}

/** Registros de um aluno: notas do bimestre, marcações e observação (salva sozinho). */
function RecordSheet({
  s,
  period,
  assessments,
  onClose,
  onSaved,
}: {
  s: CouncilStudent;
  period: string;
  assessments: Assessment[];
  onClose: () => void;
  onSaved: (patch: Partial<CouncilStudent>) => void;
}) {
  const [flags, setFlags] = useState(s.flags);
  const [note, setNote] = useState(s.note);
  const [error, setError] = useState("");
  const [pending, start] = useTransition();

  const save = (nextFlags: string[], nextNote: string) =>
    start(async () => {
      const r = await saveCouncilRecord(s.id, period, nextFlags, nextNote);
      if (r && "error" in r && r.error) setError(r.error);
      else {
        setError("");
        onSaved({ flags: nextFlags, note: nextNote.trim() });
      }
    });
  const toggle = (id: string) => {
    const next = flags.includes(id) ? flags.filter((f) => f !== id) : [...flags, id];
    setFlags(next);
    save(next, note);
  };
  const close = () => {
    if (note.trim() !== s.note.trim()) save(flags, note);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-black/40 sm:items-center" onClick={close}>
      <div
        className="max-h-[90dvh] w-full max-w-lg overflow-y-auto rounded-t-3xl bg-white p-5 pb-[max(1.25rem,env(safe-area-inset-bottom))] shadow-2xl sm:rounded-3xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-3 flex items-start gap-3">
          <div className="min-w-0 flex-1">
            <p className="text-[18px] font-extrabold text-brand-900">{s.name}</p>
            {s.neuro && (
              <span className="mt-1 inline-flex items-center gap-1 rounded-full bg-violet-600 px-2.5 py-0.5 text-[12px] font-bold text-white">
                <Brain size={12} /> {s.neuro}
              </span>
            )}
          </div>
          <button type="button" onClick={close} className="grid h-9 w-9 place-items-center rounded-xl bg-gray-100 text-gray-700" aria-label="Fechar">
            <X size={18} />
          </button>
        </div>

        <div className="mb-4 rounded-xl bg-brand-50/60 p-3">
          <div className="flex items-center justify-between">
            <p className="text-[12px] font-bold uppercase text-muted">Notas do bimestre</p>
            <p className="text-[13px] font-bold text-brand-900">Média {s.average === null ? "—" : num(s.average)}</p>
          </div>
          {assessments.length ? (
            <ul className="mt-1.5 space-y-1">
              {assessments.map((a, i) => (
                <li key={a.id} className="flex justify-between gap-3 text-[13px]">
                  <span className="truncate text-ink">{a.title}</span>
                  <b className="shrink-0">{s.scores[i] === null || s.scores[i] === undefined ? "—" : `${num(s.scores[i] as number)} / ${num(a.max)}`}</b>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-1 text-[13px] text-muted">Sem avaliações com nota neste bimestre.</p>
          )}
        </div>

        <p className="mb-2 text-[12px] font-bold uppercase text-muted">Registros (toque para marcar)</p>
        <div className="flex flex-wrap gap-1.5">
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

        <label className="mt-4 mb-1 block text-[12px] font-bold uppercase text-muted" htmlFor="obs">
          Observação
        </label>
        <textarea
          id="obs"
          value={note}
          onChange={(e) => setNote(e.target.value)}
          onBlur={() => note.trim() !== s.note.trim() && save(flags, note)}
          rows={3}
          placeholder="Ex.: melhorou a participação; precisa de reforço em frações."
          className="field text-[14px]"
        />
        <div className="mt-3 flex items-center justify-between">
          <span className="text-[12px]">
            {pending ? (
              <span className="inline-flex items-center gap-1 text-muted">
                <Loader2 size={12} className="animate-spin" /> salvando…
              </span>
            ) : error ? (
              <span className="text-red-700">{error}</span>
            ) : (
              <span className="text-muted">Salva sozinho</span>
            )}
          </span>
          <button type="button" onClick={close} className="rounded-xl bg-brand-900 px-5 py-2.5 text-[14px] font-bold text-white">
            Pronto
          </button>
        </div>
      </div>
    </div>
  );
}

/** Classificar a turma toda: Não / Sim e, se sim, o que o aluno tem. */
function NeuroClassifier({ students, onSaved }: { students: CouncilStudent[]; onSaved: (id: string, neuro: string | null) => void }) {
  return (
    <div className="overflow-hidden rounded-2xl border border-violet-200 bg-white">
      <p className="border-b border-violet-100 bg-violet-50 px-4 py-3 text-[13px] text-violet-900">
        Marque <b>Sim</b> para quem é neurodivergente e escreva o que o aluno tem (TEA, TDAH, dislexia…). Salva sozinho.
      </p>
      <ul className="divide-y divide-line">
        {students.map((s) => (
          <NeuroRow key={s.id} s={s} onSaved={onSaved} />
        ))}
      </ul>
    </div>
  );
}

function NeuroRow({ s, onSaved }: { s: CouncilStudent; onSaved: (id: string, neuro: string | null) => void }) {
  const [yes, setYes] = useState(!!s.neuro);
  const [text, setText] = useState(s.neuro ?? "");
  const [saved, setSaved] = useState(s.neuro ?? "");
  const [error, setError] = useState("");
  const [pending, start] = useTransition();

  const save = (value: string) =>
    start(async () => {
      const r = await saveNeuro(s.id, value);
      if (r && "error" in r && r.error) setError(r.error);
      else {
        setError("");
        setSaved(value.trim());
        onSaved(s.id, value.trim() || null);
      }
    });
  const pill = (on: boolean, tone: string) => `rounded-lg px-3 py-1.5 text-[13px] font-bold ${on ? tone : "bg-white text-gray-600 ring-1 ring-line"}`;

  return (
    <li className={`px-4 py-3 ${yes ? "bg-violet-50/60" : ""}`}>
      <div className="flex flex-wrap items-center gap-2">
        <span className="w-6 text-right text-[13px] font-bold tabular-nums text-muted">{s.roll ?? "–"}</span>
        <span className="min-w-0 flex-1 truncate text-[15px] font-semibold text-brand-900">{s.name}</span>
        {pending && <Loader2 size={14} className="animate-spin text-muted" />}
        <span className="flex gap-1">
          <button
            type="button"
            className={pill(!yes, "bg-gray-700 text-white")}
            onClick={() => {
              setYes(false);
              setText("");
              if (saved) save("");
            }}
          >
            Não
          </button>
          <button type="button" className={pill(yes, "bg-violet-600 text-white")} onClick={() => setYes(true)}>
            Sim
          </button>
        </span>
      </div>
      {yes && (
        <div className="mt-2 pl-8">
          <input
            value={text}
            onChange={(e) => setText(e.target.value)}
            onBlur={() => text.trim() !== saved && save(text)}
            placeholder="O que o aluno tem? Ex.: TEA, TDAH"
            className="field py-2! text-[14px]"
          />
          <div className="mt-1.5 flex flex-wrap gap-1">
            {NEURO_SUGGESTIONS.map((n) => (
              <button
                key={n}
                type="button"
                onClick={() => {
                  const v = text.trim() ? (text.includes(n) ? text : `${text.trim()}, ${n}`) : n;
                  setText(v);
                  save(v);
                }}
                className="rounded-lg border border-violet-200 bg-white px-2 py-0.5 text-[12px] font-semibold text-violet-800"
              >
                + {n}
              </button>
            ))}
          </div>
        </div>
      )}
      {error && <p className="mt-1 pl-8 text-[12px] text-red-700">{error}</p>}
    </li>
  );
}
