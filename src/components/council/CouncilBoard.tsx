"use client";

import { useState, useTransition } from "react";
import { ArrowLeft, Brain, Check, CheckCircle2, ChevronRight, Copy, FileDown, Hourglass, ListChecks, Loader2, MessageCircle, NotebookPen, Table2, UserMinus, X, XCircle } from "lucide-react";
import { COUNCIL_FLAGS, NEURO_SUGGESTIONS, cleanPeriods, periodActive, periodLabel, type FlagPeriods } from "@/lib/council/flags";
import { saveFinalStatus as saveSituacao, saveNeuroFast as saveNeuro, saveRecord as saveCouncilRecord } from "@/lib/council/save";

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
  /** Período do atestado médico / gestante: { atestado_medico: { from, to } }. */
  periods: FlagPeriods;
  /** Conselho final: aprovado (liberado), retido ou null (ainda em recuperação). */
  situacao?: "aprovado" | "retido" | null;
}

type Situacao = "aprovado" | "retido" | null;
const SITUACAO = {
  aprovado: { label: "Aprovado", icon: CheckCircle2, pill: "bg-brand-700 text-white", on: "bg-brand-700 text-white" },
  retido: { label: "Retido", icon: XCircle, pill: "bg-red-600 text-white", on: "bg-red-600 text-white" },
  pendente: { label: "Em recuperação", icon: Hourglass, pill: "bg-orange-500 text-white", on: "bg-orange-500 text-white" },
} as const;

type Assessment = { id: string; title: string; max: number; kind?: "prova" | "atividade" };

const todayISO = () => new Date(Date.now() - 3 * 3600_000).toISOString().slice(0, 10);
const num = (v: number) => v.toLocaleString("pt-BR", { maximumFractionDigits: 1 });
const short = (t: string) => (t.length > 18 ? `${t.slice(0, 17)}…` : t);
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
  schoolName = null,
  schoolLogoUrl = null,
}: {
  period: string;
  className: string;
  termLabel: string;
  assessments: Assessment[];
  students: CouncilStudent[];
  /** Escola da turma: nome e link temporário da logo (vão no PDF do conselho final). */
  schoolName?: string | null;
  schoolLogoUrl?: string | null;
}) {
  const [students, setStudents] = useState(initial);
  const [filter, setFilter] = useState<"todos" | "neuro" | "registros" | "abaixo" | "aprovados" | "pendentes">("todos");
  const [openId, setOpenId] = useState<string | null>(null);
  const [mode, setMode] = useState<"lista" | "neuro" | "registros" | "notas" | "situacao">("lista");
  const update = (id: string, patch: Partial<CouncilStudent>) => setStudents((list) => list.map((s) => (s.id === id ? { ...s, ...patch } : s)));

  const active = students.filter((s) => !s.inactive);
  const neuroCount = students.filter((s) => s.neuro).length;
  const withFlags = students.filter((s) => s.flags.length || s.note).length;
  const below = students.filter((s) => s.average !== null && s.average < 6).length;
  const approved = active.filter((s) => s.situacao === "aprovado").length;
  const pendingCount = active.filter((s) => !s.situacao).length;
  const anyStatus = students.some((s) => s.situacao);
  // conselho final (4º bimestre) ou turma com alguém já marcado: todo aluno mostra a situação
  const showStatus = anyStatus || period.endsWith("-4");
  const graded = active.filter((s) => s.average !== null);
  const classAvg = graded.length ? graded.reduce((a, s) => a + (s.average as number), 0) / graded.length : null;
  const shown = students.filter((s) =>
    filter === "neuro" ? !!s.neuro : filter === "registros" ? s.flags.length > 0 || !!s.note : filter === "abaixo"
            ? s.average !== null && s.average < 6
            : filter === "aprovados"
              ? s.situacao === "aprovado"
              : filter === "pendentes"
                ? !s.inactive && !s.situacao
                : true,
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

  const action = (id: Exclude<typeof mode, "lista">, label: string, Icon: typeof Table2, iconTone: string) => {
    const on = mode === id;
    return (
      <button
        type="button"
        onClick={() => setMode(on ? "lista" : id)}
        aria-pressed={on}
        className={`inline-flex items-center gap-2 rounded-xl py-1.5 pr-3.5 pl-1.5 text-[14px] font-bold transition ${
          on ? "bg-brand-900 text-white shadow-sm" : "bg-white text-brand-900 ring-1 ring-line hover:ring-brand-200"
        }`}
      >
        <span className={`grid h-7 w-7 place-items-center rounded-lg ${on ? "bg-white/15 text-white" : iconTone}`}>
          <Icon size={16} />
        </span>
        {label}
      </button>
    );
  };

  return (
    <section>
      <div className="mb-3 flex flex-wrap items-end justify-between gap-3">
        <div className="min-w-0">
          <h2 className="text-[19px] font-extrabold text-brand-900">
            {className} · {termLabel}
          </h2>
          <p className="text-[13px] text-muted">
            {assessments.length
              ? [
                  `${assessments.filter((a) => a.kind !== "atividade").length} avaliações`,
                  assessments.some((a) => a.kind === "atividade") ? `${assessments.filter((a) => a.kind === "atividade").length} controle(s) de atividades` : "",
                ]
                  .filter(Boolean)
                  .join(" · ")
              : "Nenhuma nota neste bimestre ainda"}
            {classAvg !== null && ` · nota final média da turma ${num(classAvg)}`}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {mode !== "lista" && (
            <button
              type="button"
              onClick={() => setMode("lista")}
              className="inline-flex items-center gap-1.5 rounded-xl bg-brand-900 px-3.5 py-2 text-[14px] font-bold text-white"
            >
              <ArrowLeft size={16} /> Voltar à lista
            </button>
          )}
          {action("notas", "Tabela de notas", Table2, "text-brand-700 bg-brand-50")}
          {action("registros", "Marcar registros", ListChecks, "text-sky-700 bg-sky-50")}
          {action("neuro", "Neurodivergência", Brain, "text-violet-700 bg-violet-50")}
          {action("situacao", "Situação final", CheckCircle2, "text-amber-700 bg-amber-50")}
        </div>
      </div>

      {mode === "notas" ? (
        <GradesTable students={students} assessments={assessments} onOpen={setOpenId} />
      ) : mode === "neuro" ? (
        <NeuroClassifier students={students} onSaved={(id, neuro) => update(id, { neuro })} />
      ) : mode === "situacao" ? (
        <FinalStatus
          students={students}
          period={period}
          title={`${className} · ${termLabel}`}
          className={className}
          termLabel={termLabel}
          assessments={assessments}
          schoolName={schoolName}
          schoolLogoUrl={schoolLogoUrl}
          onSaved={(ids, situacao) => setStudents((list) => list.map((s) => (ids.includes(s.id) ? { ...s, situacao } : s)))}
        />
      ) : mode === "registros" ? (
        <RecordsGrid students={students} period={period} onSaved={(id, flags) => update(id, { flags })} onOpen={setOpenId} />
      ) : (
        <>
          <div className="mb-3 flex flex-wrap gap-2">
            {tab("todos", "Todos", students.length)}
            {tab("neuro", "Neurodivergentes", neuroCount)}
            {tab("registros", "Com registros", withFlags)}
            {tab("abaixo", "Nota abaixo de 6", below)}
            {showStatus && tab("aprovados", "Aprovados", approved)}
            {showStatus && tab("pendentes", "Ainda em recuperação", pendingCount)}
          </div>
          <ul className="divide-y divide-line overflow-hidden rounded-2xl border border-line bg-white">
            {shown.length === 0 && <li className="p-6 text-center text-[14px] text-muted">Ninguém neste filtro.</li>}
            {shown.map((s) => (
              <li key={s.id} className={s.neuro ? "bg-violet-50/60 shadow-[inset_3px_0_0_0_rgb(139_92_246)]" : s.inactive ? "bg-gray-50/80" : ""}>
                <button
                  type="button"
                  onClick={() => setOpenId(s.id)}
                  className="group flex w-full items-center gap-3.5 px-4 py-3 text-left transition-colors hover:bg-brand-50/40"
                >
                  <Avatar s={s} />
                  <span className="min-w-0 flex-1">
                    <span className={`block truncate text-[15px] font-bold ${s.inactive ? "text-gray-400" : "text-brand-900"}`}>{s.name}</span>
                    {assessments.length > 0 && (
                      <span className="mt-1 flex flex-wrap gap-1.5">
                        {assessments.map((a, i) => {
                          const v = s.scores[i];
                          const has = v !== null && v !== undefined;
                          return (
                            <span
                              key={a.id}
                              title={a.title}
                              className="inline-flex max-w-full items-center gap-1.5 rounded-md bg-gray-50 px-1.5 py-0.5 text-[11.5px] text-muted ring-1 ring-gray-200/70"
                            >
                              <span className="truncate">{short(a.title)}</span>
                              <span className={`shrink-0 font-bold tabular-nums ${has ? "text-ink" : "text-gray-300"}`}>
                                {has ? num(v as number) : "–"}
                                <span className="font-medium text-gray-400">/{num(a.max)}</span>
                              </span>
                            </span>
                          );
                        })}
                      </span>
                    )}
                    {(s.neuro || s.inactive || s.flags.length > 0 || s.note || (showStatus && !s.inactive)) && (
                      <span className="mt-1.5 flex flex-wrap items-center gap-1">
                        {showStatus && !s.inactive && <StatusPill situacao={s.situacao ?? null} />}
                        {s.neuro && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-violet-600 px-2 py-0.5 text-[11px] font-bold text-white">
                            <Brain size={11} /> {s.neuro}
                          </span>
                        )}
                        {s.inactive && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-gray-200/80 px-2 py-0.5 text-[11px] font-bold text-gray-600">
                            <UserMinus size={11} /> {s.inactiveReason || "Não frequenta"}
                          </span>
                        )}
                        {s.flags.map((f) =>
                          FLAG[f] ? (
                            <span
                              key={f}
                              className={`rounded-full px-2 py-0.5 text-[11px] font-bold ${
                                FLAG[f].dated && periodActive(s.periods[f], todayISO()) ? "bg-sky-600 text-white" : TONE[FLAG[f].tone].dot
                              }`}
                            >
                              {FLAG[f].label}
                              {FLAG[f].dated && periodLabel(s.periods[f]) && ` · ${periodLabel(s.periods[f])}`}
                            </span>
                          ) : null,
                        )}
                        {s.note && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-gray-100 px-2 py-0.5 text-[11px] font-bold text-gray-600">
                            <NotebookPen size={11} /> Observação
                          </span>
                        )}
                      </span>
                    )}
                  </span>
                  <GradeBadge value={s.average} />
                  <ChevronRight size={18} className="shrink-0 text-gray-300 transition group-hover:translate-x-0.5 group-hover:text-brand-700" aria-hidden />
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

const initials = (name: string) => {
  const parts = name.trim().split(/\s+/).filter((w) => w.length > 2 || /^[A-ZÀ-Ú]/.test(w));
  const first = parts[0]?.[0] ?? "";
  const last = parts.length > 1 ? parts[parts.length - 1][0] : "";
  return (first + last).toUpperCase();
};

/** Bolinha com as iniciais (ou o nº de chamada, se houver). */
function Avatar({ s }: { s: CouncilStudent }) {
  const tone = s.inactive ? "bg-gray-100 text-gray-400" : s.neuro ? "bg-violet-100 text-violet-700" : "bg-brand-50 text-brand-700 ring-1 ring-brand-100";
  return (
    <span className="relative shrink-0">
      <span className={`grid h-10 w-10 place-items-center rounded-full text-[13px] font-extrabold tracking-wide ${tone}`}>{initials(s.name)}</span>
      {s.roll !== null && (
        <span className="absolute -right-1 -bottom-1 grid h-[18px] min-w-[18px] place-items-center rounded-full bg-white px-1 text-[10px] font-bold tabular-nums text-muted ring-1 ring-line">
          {s.roll}
        </span>
      )}
    </span>
  );
}

/** Nota final em selo: verde se 6 ou mais, vermelho abaixo de 6, cinza sem nota. */
function GradeBadge({ value }: { value: number | null }) {
  const tone =
    value === null ? "bg-gray-50 text-gray-300 ring-gray-200" : value < 6 ? "bg-red-50 text-red-600 ring-red-200" : "bg-brand-50 text-brand-700 ring-brand-200";
  return (
    <span className={`flex h-11 w-14 shrink-0 flex-col items-center justify-center rounded-xl ring-1 ${tone}`} aria-label="Nota final">
      <span className="text-[17px] leading-none font-extrabold tabular-nums">{value === null ? "–" : num(value)}</span>
      <span className="mt-0.5 text-[9px] leading-none font-bold tracking-wide uppercase opacity-70">nota</span>
    </span>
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
  const [periods, setPeriods] = useState<FlagPeriods>(s.periods ?? {});
  const [situacao, setSituacao] = useState<Situacao>(s.situacao ?? null);
  const [error, setError] = useState("");
  const [pending, start] = useTransition();

  const save = (nextFlags: string[], nextNote: string, nextPeriods: FlagPeriods = periods) => {
    const clean = cleanPeriods(nextFlags, nextPeriods);
    // a lista atrás já mostra na hora; o banco salva em segundo plano
    onSaved({ flags: nextFlags, note: nextNote.trim(), periods: clean });
    start(async () => {
      const r = await saveCouncilRecord(s.id, period, nextFlags, nextNote, clean);
      setError("error" in r ? r.error : "");
    });
  };
  const toggle = (id: string) => {
    const next = flags.includes(id) ? flags.filter((f) => f !== id) : [...flags, id];
    setFlags(next);
    save(next, note);
  };
  const setDate = (id: string, key: "from" | "to", value: string) => {
    const next = { ...periods, [id]: { ...periods[id], [key]: value || undefined } };
    setPeriods(next);
    save(flags, note, next);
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
            <p className="text-[13px] font-bold text-brand-900">Nota final {s.average === null ? "—" : num(s.average)}</p>
          </div>
          {assessments.length ? (
            <ul className="mt-1.5 space-y-1">
              {assessments.map((a, i) => (
                <li key={a.id} className="flex justify-between gap-3 text-[13px]">
                  <span className="truncate text-ink">
                    {a.kind === "atividade" && <span className="mr-1 rounded bg-brand-100 px-1 text-[10px] font-bold text-brand-800">ATIVIDADES</span>}
                    {a.title}
                  </span>
                  <b className="shrink-0">{s.scores[i] === null || s.scores[i] === undefined ? "—" : `${num(s.scores[i] as number)} / ${num(a.max)}`}</b>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-1 text-[13px] text-muted">Sem notas neste bimestre.</p>
          )}
        </div>

        <p className="mb-2 text-[12px] font-bold uppercase text-muted">Situação final</p>
        <StatusPicker
          value={situacao}
          onChange={(v) => {
            const prev = situacao;
            setSituacao(v);
            onSaved({ situacao: v });
            start(async () => {
              const r = await saveSituacao([s.id], period, v);
              if ("error" in r) {
                setSituacao(prev);
                onSaved({ situacao: prev });
                setError(r.error);
              } else setError("");
            });
          }}
        />

        <p className="mt-4 mb-2 text-[12px] font-bold uppercase text-muted">Registros (toque para marcar)</p>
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

        {COUNCIL_FLAGS.filter((f) => f.dated && flags.includes(f.id)).map((f) => (
          <div key={f.id} className="mt-3 rounded-xl border border-sky-200 bg-sky-50/60 p-3">
            <p className="mb-2 text-[13px] font-bold text-sky-900">
              Período · {f.label}
              {periodLabel(periods[f.id]) && <span className="font-semibold text-sky-700"> ({periodLabel(periods[f.id])})</span>}
            </p>
            <div className="grid grid-cols-2 gap-2">
              <label className="text-[12px] font-semibold text-muted">
                De
                <input type="date" value={periods[f.id]?.from ?? ""} onChange={(e) => setDate(f.id, "from", e.target.value)} className="field mt-0.5 py-2! text-[14px]" />
              </label>
              <label className="text-[12px] font-semibold text-muted">
                Até
                <input
                  type="date"
                  value={periods[f.id]?.to ?? ""}
                  min={periods[f.id]?.from}
                  onChange={(e) => setDate(f.id, "to", e.target.value)}
                  className="field mt-0.5 py-2! text-[14px]"
                />
              </label>
            </div>
          </div>
        ))}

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

function StatusPill({ situacao }: { situacao: Situacao }) {
  const t = SITUACAO[situacao ?? "pendente"];
  const Icon = t.icon;
  return (
    <span className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-bold ${t.pill}`}>
      <Icon size={11} /> {t.label}
    </span>
  );
}

/** Em recuperação / Aprovado / Retido, lado a lado. */
function StatusPicker({ value, onChange, compact }: { value: Situacao; onChange: (v: Situacao) => void; compact?: boolean }) {
  const opts: { v: Situacao; key: keyof typeof SITUACAO }[] = [
    { v: null, key: "pendente" },
    { v: "aprovado", key: "aprovado" },
    { v: "retido", key: "retido" },
  ];
  return (
    <div className="inline-flex rounded-xl bg-gray-100 p-1">
      {opts.map(({ v, key }) => {
        const t = SITUACAO[key];
        const Icon = t.icon;
        const on = value === v;
        return (
          <button
            key={key}
            type="button"
            aria-pressed={on}
            onClick={() => !on && onChange(v)}
            className={`inline-flex items-center gap-1.5 rounded-lg font-bold transition ${compact ? "px-2.5 py-1.5 text-[12.5px]" : "px-3 py-2 text-[13px]"} ${
              on ? `${t.on} shadow-sm` : "text-gray-600 hover:text-brand-900"
            }`}
          >
            <Icon size={compact ? 14 : 15} />
            {compact && key === "pendente" ? "Recuperação" : t.label}
          </button>
        );
      })}
    </div>
  );
}

/** Conselho final: quem já foi liberado e quem ainda está em recuperação, com o resumo para a gestão. */
function FinalStatus({
  students,
  period,
  title,
  className,
  termLabel,
  assessments,
  schoolName,
  schoolLogoUrl,
  onSaved,
}: {
  students: CouncilStudent[];
  period: string;
  title: string;
  className: string;
  termLabel: string;
  assessments: Assessment[];
  schoolName: string | null;
  schoolLogoUrl: string | null;
  onSaved: (ids: string[], situacao: Situacao) => void;
}) {
  const [busy, setBusy] = useState<Record<string, boolean>>({});
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);
  const [making, setMaking] = useState(false);
  const downloadPdf = async () => {
    setMaking(true);
    setError("");
    try {
      const [{ generateFinalStatusPdf }, ...files] = await Promise.all([
        import("@/lib/pdf/final-status-pdf"),
        ...["/fonts/Carlito-Regular.ttf", "/fonts/Carlito-Bold.ttf", "/brand/logo.png", schoolLogoUrl].map((u) =>
          (u ? fetch(u) : Promise.reject(new Error("sem logo")))
            .then((r) => (r.ok ? r.arrayBuffer() : null))
            .catch(() => null),
        ),
      ]);
      const [reg, bld, logo, schoolLogo] = files as (ArrayBuffer | null)[];
      const bytes = await generateFinalStatusPdf({
        className,
        termLabel,
        assessments,
        students: students.map((s) => ({ ...s, situacao: s.situacao ?? null })),
        fonts: reg && bld ? { regular: new Uint8Array(reg), bold: new Uint8Array(bld) } : null,
        logo: logo ? new Uint8Array(logo) : null,
        schoolLogo: schoolLogo ? new Uint8Array(schoolLogo) : null,
        schoolName,
      });
      const url = URL.createObjectURL(new Blob([bytes as BlobPart], { type: "application/pdf" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = `Conselho final - ${className} - ${termLabel}.pdf`.replace(/[|/\\:*?"<>]/g, "-").replace(/\s+/g, " ");
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 30_000);
    } catch {
      setError("Não deu para gerar o PDF. Tente de novo.");
    } finally {
      setMaking(false);
    }
  };
  const list = students.filter((s) => !s.inactive);
  const groups = {
    aprovado: list.filter((s) => s.situacao === "aprovado"),
    pendente: list.filter((s) => !s.situacao),
    retido: list.filter((s) => s.situacao === "retido"),
  };
  const canAutoApprove = groups.pendente.filter((s) => s.average !== null && s.average >= 6);

  const set = async (ids: string[], v: Situacao) => {
    const before = new Map(students.filter((s) => ids.includes(s.id)).map((s) => [s.id, s.situacao ?? null]));
    onSaved(ids, v);
    setBusy((b) => ({ ...b, ...Object.fromEntries(ids.map((id) => [id, true])) }));
    const r = await saveSituacao(ids, period, v);
    setBusy((b) => ({ ...b, ...Object.fromEntries(ids.map((id) => [id, false])) }));
    if (r && "error" in r && r.error) {
      before.forEach((old, id) => onSaved([id], old));
      setError(r.error);
    } else setError("");
  };

  const names = (arr: CouncilStudent[]) => arr.map((s) => `• ${s.name}${s.average !== null ? ` (${num(s.average)})` : ""}`).join("\n");
  const report = [
    `*Conselho final · ${title}*`,
    "",
    `✅ *Liberados (aprovados): ${groups.aprovado.length}*`,
    names(groups.aprovado) || "—",
    "",
    `⏳ *Ainda em recuperação: ${groups.pendente.length}*`,
    names(groups.pendente) || "—",
    ...(groups.retido.length ? ["", `❌ *Retidos: ${groups.retido.length}*`, names(groups.retido)] : []),
  ].join("\n");
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(report.replace(/\*/g, ""));
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setError("Não deu para copiar. Use o botão do WhatsApp.");
    }
  };

  const stat = (key: keyof typeof SITUACAO, n: number, label: string, tone: string) => {
    const Icon = SITUACAO[key].icon;
    return (
      <div className={`flex items-center gap-3 rounded-xl p-3 ring-1 ${tone}`}>
        <Icon size={22} className="shrink-0" />
        <div>
          <p className="text-[22px] leading-none font-extrabold tabular-nums">{n}</p>
          <p className="mt-1 text-[12px] font-bold">{label}</p>
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-3">
      <div className="rounded-2xl border border-line bg-white p-4">
        <div className="grid grid-cols-3 gap-2">
          {stat("aprovado", groups.aprovado.length, "Liberados", "bg-brand-50 text-brand-800 ring-brand-200")}
          {stat("pendente", groups.pendente.length, "Em recuperação", "bg-orange-50 text-orange-800 ring-orange-200")}
          {stat("retido", groups.retido.length, "Retidos", "bg-red-50 text-red-800 ring-red-200")}
        </div>
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span className="mr-auto text-[13px] font-semibold text-muted">Enviar para a gestão:</span>
          <button
            type="button"
            onClick={downloadPdf}
            disabled={making}
            className="inline-flex items-center gap-1.5 rounded-xl bg-brand-900 px-3 py-2 text-[13px] font-bold text-white disabled:opacity-70"
          >
            {making ? <Loader2 size={15} className="animate-spin" /> : <FileDown size={15} />} {making ? "Gerando…" : "Baixar PDF"}
          </button>
          <button type="button" onClick={copy} className="inline-flex items-center gap-1.5 rounded-xl bg-white px-3 py-2 text-[13px] font-bold text-brand-900 ring-1 ring-line">
            {copied ? <Check size={15} className="text-brand-700" /> : <Copy size={15} />} {copied ? "Copiado" : "Copiar lista"}
          </button>
          <a
            href={`https://wa.me/?text=${encodeURIComponent(report)}`}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#25D366] px-3 py-2 text-[13px] font-bold text-white"
          >
            <MessageCircle size={15} /> WhatsApp
          </a>
        </div>
      </div>

      <div className="overflow-hidden rounded-2xl border border-amber-200 bg-white">
        <div className="flex flex-wrap items-center gap-2 border-b border-amber-100 bg-amber-50 px-4 py-3 text-[13px] text-amber-900">
          <span className="mr-auto">Marque quem foi aprovado na recuperação. Cada toque já salva.</span>
          {canAutoApprove.length > 0 && (
            <button
              type="button"
              onClick={() => set(canAutoApprove.map((s) => s.id), "aprovado")}
              className="rounded-lg bg-white px-2.5 py-1 text-[12px] font-bold text-brand-800 ring-1 ring-brand-200"
            >
              {canAutoApprove.length === 1 ? "Aprovar o aluno com nota 6 ou mais" : `Aprovar os ${canAutoApprove.length} com nota 6 ou mais`}
            </button>
          )}
          {error && <span className="w-full font-bold text-red-700">{error}</span>}
        </div>
        <ul className="divide-y divide-line">
          {list.map((s) => (
            <li key={s.id} className="flex flex-wrap items-center gap-3 px-4 py-2.5">
              <Avatar s={s} />
              <span className="min-w-0 flex-1 truncate text-[15px] font-bold text-brand-900">{s.name}</span>
              {busy[s.id] && <Loader2 size={14} className="animate-spin text-muted" />}
              <GradeBadge value={s.average} />
              <StatusPicker compact value={s.situacao ?? null} onChange={(v) => set([s.id], v)} />
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

/** Marcar os registros da turma toda de uma vez, como na planilha do conselho (cada toque salva). */
function RecordsGrid({
  students,
  period,
  onSaved,
  onOpen,
}: {
  students: CouncilStudent[];
  period: string;
  onSaved: (id: string, flags: string[]) => void;
  onOpen: (id: string) => void;
}) {
  const [busy, setBusy] = useState<Record<string, boolean>>({});
  const [error, setError] = useState("");
  const toggle = async (s: CouncilStudent, flag: string) => {
    const next = s.flags.includes(flag) ? s.flags.filter((f) => f !== flag) : [...s.flags, flag];
    onSaved(s.id, next);
    setBusy((b) => ({ ...b, [s.id]: true }));
    const r = await saveCouncilRecord(s.id, period, next, s.note, s.periods);
    // atestado médico / gestante marcado: abre os registros para pôr o período
    if (!s.flags.includes(flag) && COUNCIL_FLAGS.find((f) => f.id === flag)?.dated) onOpen(s.id);
    setBusy((b) => ({ ...b, [s.id]: false }));
    if (r && "error" in r && r.error) {
      onSaved(s.id, s.flags);
      setError(r.error);
    } else setError("");
  };
  const HEAD: Record<string, string> = { atencao: "bg-sky-100 text-sky-900", bom: "bg-brand-100 text-brand-900", apoio: "bg-amber-100 text-amber-900" };
  const CELL: Record<string, string> = { atencao: "bg-sky-50/60", bom: "bg-brand-50/60", apoio: "bg-amber-50/60" };
  const BOX: Record<string, string> = { atencao: "bg-sky-600 border-sky-600", bom: "bg-brand-700 border-brand-700", apoio: "bg-amber-500 border-amber-500" };

  return (
    <div className="overflow-hidden rounded-2xl border border-sky-200 bg-white">
      <p className="border-b border-sky-100 bg-sky-50 px-4 py-3 text-[13px] text-sky-900">
        Toque nos quadrinhos para marcar. Cada toque já salva. No atestado médico e na gestante, abre para você pôr o período (de/até).
        {error && <span className="ml-2 font-bold text-red-700">{error}</span>}
      </p>
      <div className="overflow-x-auto">
        <table className="w-full border-collapse text-[13px]">
          <thead>
            <tr>
              <th className="sticky left-0 z-10 min-w-44 bg-white px-3 py-2 text-left text-[12px] font-bold uppercase text-muted">Aluno</th>
              {COUNCIL_FLAGS.map((f) => (
                <th key={f.id} className={`min-w-20 px-1.5 py-2 text-center text-[11px] font-extrabold uppercase leading-tight ${HEAD[f.tone]}`}>
                  {f.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            {students.map((s) => (
              <tr key={s.id} className={s.inactive ? "opacity-60" : ""}>
                <td className={`sticky left-0 z-10 px-3 py-2 ${s.neuro ? "bg-violet-50" : "bg-white"}`}>
                  <span className="flex items-center gap-2">
                    <span className="w-5 shrink-0 text-right text-[12px] font-bold tabular-nums text-muted">{s.roll ?? "–"}</span>
                    <span className="max-w-40 truncate font-semibold text-brand-900">{s.name}</span>
                    {s.neuro && <Brain size={12} className="shrink-0 text-violet-600" />}
                    {busy[s.id] && <Loader2 size={12} className="shrink-0 animate-spin text-muted" />}
                  </span>
                </td>
                {COUNCIL_FLAGS.map((f) => {
                  const on = s.flags.includes(f.id);
                  return (
                    <td key={f.id} className={`p-0 text-center ${CELL[f.tone]}`}>
                      <button
                        type="button"
                        onClick={() => toggle(s, f.id)}
                        aria-pressed={on}
                        aria-label={`${f.label}: ${s.name}`}
                        className="grid h-11 w-full place-items-center active:scale-90"
                      >
                        <span className={`grid h-6 w-6 place-items-center rounded-md border-2 ${on ? `${BOX[f.tone]} text-white` : "border-gray-300 bg-white"}`}>
                          {on && <Check size={15} strokeWidth={3} />}
                        </span>
                      </button>
                      {on && f.dated && (
                        <button type="button" onClick={() => onOpen(s.id)} className="-mt-1 mb-1 block w-full px-1 text-[10px] font-bold leading-tight text-sky-800 underline">
                          {periodLabel(s.periods[f.id]) || "pôr período"}
                        </button>
                      )}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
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

/** Todas as notas da turma lado a lado, com a nota final. */
function GradesTable({ students, assessments, onOpen }: { students: CouncilStudent[]; assessments: Assessment[]; onOpen: (id: string) => void }) {
  if (!assessments.length) return <p className="rounded-2xl border border-line bg-white p-6 text-center text-[14px] text-muted">Nenhuma nota neste bimestre ainda.</p>;
  const total = assessments.reduce((s, a) => s + a.max, 0);
  return (
    <div className="overflow-x-auto rounded-2xl border border-line bg-white">
      <table className="w-full border-collapse text-[13px]">
        <thead>
          <tr className="bg-brand-50/70 align-bottom">
            <th className="sticky left-0 z-10 bg-brand-50 px-3 py-2 text-left font-bold text-brand-900">Aluno</th>
            {assessments.map((a) => (
              <th key={a.id} className="max-w-[110px] px-2 py-2 text-center font-bold text-brand-900">
                {a.kind === "atividade" && <span className="block text-[10px] font-bold text-brand-700">ATIVIDADES</span>}
                <span className="line-clamp-2">{a.title}</span>
                <span className="block text-[11px] font-semibold text-muted">vale {num(a.max)}</span>
              </th>
            ))}
            <th className="px-3 py-2 text-right font-bold text-brand-900">
              Nota final
              <span className="block text-[11px] font-semibold text-muted">soma · vale {num(total)}</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {students.map((s) => (
            <tr key={s.id} className={`border-t border-line ${s.inactive ? "text-gray-400" : ""}`}>
              <td className="sticky left-0 z-10 max-w-[190px] truncate bg-white px-3 py-2 font-semibold text-brand-900">
                <button type="button" onClick={() => onOpen(s.id)} className="truncate text-left hover:underline">
                  <span className="mr-1.5 text-muted">{s.roll ?? ""}</span>
                  {s.name}
                </button>
              </td>
              {assessments.map((a, i) => (
                <td key={a.id} className="px-2 py-2 text-center tabular-nums">
                  {s.scores[i] === null || s.scores[i] === undefined ? <span className="text-gray-300">—</span> : num(s.scores[i] as number)}
                </td>
              ))}
              <td className={`px-3 py-2 text-right text-[15px] font-extrabold tabular-nums ${s.average === null ? "text-gray-300" : s.average < 6 ? "text-red-600" : "text-brand-700"}`}>
                {s.average === null ? "—" : num(s.average)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="px-3 py-2 text-[12px] text-muted">Nota final = soma de tudo que o aluno tirou no bimestre (provas + atividades). O que ele não fez conta zero.</p>
    </div>
  );
}
