"use client";

import { useMemo, useState, useTransition } from "react";
import { Check, FileSpreadsheet, Loader2, Minus, Pencil, Plus, Table2, Trash2, X } from "lucide-react";
import { activityScore, valuePerActivity } from "@/lib/activities/score";
import { gradeRows, gradesToCopy, gradesToCsv } from "@/lib/activities/export";
import { columnText, formatRaw } from "@/lib/results/diary";
import { fileTitle } from "@/lib/assessment/header";
import { CopyButton } from "@/components/results/CopyButton";
import { canShareFiles, download, share } from "@/components/assessments/FileButton";
import { addActivity, createControl, deleteActivity, deleteControl, renameActivity, setDeliveries, updateControl } from "@/services/activities";
import type { ControlData } from "@/services/activities-data";

type Student = { id: string; name: string; roll_number: number | null };
const num = (v: number) => v.toLocaleString("pt-BR", { maximumFractionDigits: 2 });
const todayISO = () => new Date(Date.now() - 3 * 3600_000).toISOString().slice(0, 10);
const shortDate = (d: string | null) => (d ? `${d.slice(8, 10)}/${d.slice(5, 7)}` : "");

export function ActivitiesBoard({
  classId,
  period,
  termLabel,
  students,
  controls: initial,
}: {
  classId: string;
  period: string;
  termLabel: string;
  students: Student[];
  controls: ControlData[];
}) {
  const [controls, setControls] = useState(initial);
  const [ctrlId, setCtrlId] = useState(initial[0]?.id ?? "");
  const [creating, setCreating] = useState(initial.length === 0);
  const [error, setError] = useState("");
  const [pending, start] = useTransition();
  const ctrl = controls.find((c) => c.id === ctrlId) ?? null;
  const patchCtrl = (id: string, p: (c: ControlData) => ControlData) => setControls((list) => list.map((c) => (c.id === id ? p(c) : c)));

  return (
    <section>
      <div className="mb-3 flex flex-wrap items-center gap-2">
        {controls.map((c) => (
          <button
            key={c.id}
            type="button"
            onClick={() => {
              setCtrlId(c.id);
              setCreating(false);
            }}
            className={`rounded-xl px-3.5 py-2 text-[14px] font-bold ${c.id === ctrlId && !creating ? "bg-brand-900 text-white" : "bg-white text-brand-900 ring-1 ring-line"}`}
          >
            {c.title} <span className="opacity-70">· {num(c.points)} pts</span>
          </button>
        ))}
        <button
          type="button"
          onClick={() => setCreating(true)}
          className="inline-flex items-center gap-1.5 rounded-xl bg-brand-50 px-3.5 py-2 text-[14px] font-bold text-brand-800 ring-1 ring-brand-200"
        >
          <Plus size={16} /> Novo controle
        </button>
      </div>
      {error && <p className="mb-3 rounded-lg bg-red-50 px-3 py-2 text-[13px] text-red-800">{error}</p>}

      {creating || !ctrl ? (
        <ControlForm
          termLabel={termLabel}
          busy={pending}
          onCancel={controls.length ? () => setCreating(false) : undefined}
          onSave={(title, points) =>
            start(async () => {
              const r = await createControl(classId, period, title, points);
              if ("error" in r && r.error) return setError(r.error);
              setError("");
              const c: ControlData = { id: (r as { id: string }).id, title: title.trim(), points, activities: [], deliveries: {} };
              setControls((l) => [...l, c]);
              setCtrlId(c.id);
              setCreating(false);
            })
          }
        />
      ) : (
        <ControlView
          key={ctrl.id}
          ctrl={ctrl}
          termLabel={termLabel}
          students={students}
          onError={setError}
          onChange={(p) => patchCtrl(ctrl.id, p)}
          onDeleted={() => {
            setControls((l) => l.filter((c) => c.id !== ctrl.id));
            setCtrlId(controls.find((c) => c.id !== ctrl.id)?.id ?? "");
          }}
        />
      )}
    </section>
  );
}

function ControlForm({
  termLabel,
  busy,
  initial,
  onSave,
  onCancel,
}: {
  termLabel: string;
  busy: boolean;
  initial?: { title: string; points: number };
  onSave: (title: string, points: number) => void;
  onCancel?: () => void;
}) {
  const [title, setTitle] = useState(initial?.title ?? "");
  const [points, setPoints] = useState(initial ? String(initial.points).replace(".", ",") : "");
  const p = Number(points.replace(",", "."));
  return (
    <form
      className="rounded-2xl border border-line bg-white p-5"
      onSubmit={(e) => {
        e.preventDefault();
        onSave(title, p);
      }}
    >
      <p className="text-[16px] font-extrabold text-brand-900">{initial ? "Editar controle" : "Novo controle de atividades"}</p>
      <p className="mb-4 text-[13px] text-muted">{termLabel}. Ex.: “Caderno” valendo 2 pontos, “Listas de exercícios” valendo 3.</p>
      <div className="grid gap-3 sm:grid-cols-[1fr_160px]">
        <label className="text-[13px] font-semibold text-brand-900">
          Nome
          <input className="field mt-1" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Caderno" required maxLength={80} />
        </label>
        <label className="text-[13px] font-semibold text-brand-900">
          Vale quantos pontos?
          <input className="field mt-1" inputMode="decimal" value={points} onChange={(e) => setPoints(e.target.value.replace(/[^\d,.]/g, ""))} placeholder="2" required />
        </label>
      </div>
      <p className="mt-2 text-[12px] text-muted">O valor é dividido igualmente entre as atividades que você lançar no bimestre.</p>
      <div className="mt-4 flex gap-2">
        <button disabled={busy || !title.trim() || !(p > 0)} className="inline-flex items-center gap-2 rounded-xl bg-brand-900 px-4 py-2.5 text-[14px] font-bold text-white disabled:opacity-50">
          {busy && <Loader2 size={16} className="animate-spin" />} Salvar
        </button>
        {onCancel && (
          <button type="button" onClick={onCancel} className="rounded-xl border border-line px-4 py-2.5 text-[14px] font-semibold text-brand-900">
            Cancelar
          </button>
        )}
      </div>
    </form>
  );
}

function ControlView({
  ctrl,
  termLabel,
  students,
  onChange,
  onError,
  onDeleted,
}: {
  ctrl: ControlData;
  termLabel: string;
  students: Student[];
  onChange: (p: (c: ControlData) => ControlData) => void;
  onError: (m: string) => void;
  onDeleted: () => void;
}) {
  const [actId, setActId] = useState(ctrl.activities[ctrl.activities.length - 1]?.id ?? "");
  const [view, setView] = useState<"marcar" | "tabela">("marcar");
  const [editing, setEditing] = useState(false);
  const [pending, start] = useTransition();
  const act = ctrl.activities.find((a) => a.id === actId) ?? null;
  const total = ctrl.activities.length;

  const scoreOf = (sid: string) => activityScore(ctrl.points, ctrl.activities.map((a) => ctrl.deliveries[sid]?.[a.id]));

  /** Marca (otimista) e grava; se falhar, desfaz. */
  const mark = (activityId: string, items: { studentId: string; delivered: boolean | null }[]) => {
    const before = ctrl.deliveries;
    const apply = (c: ControlData) => {
      const d = { ...c.deliveries };
      for (const it of items) {
        const row = { ...(d[it.studentId] ?? {}) };
        if (it.delivered === null) delete row[activityId];
        else row[activityId] = it.delivered;
        d[it.studentId] = row;
      }
      return { ...c, deliveries: d };
    };
    onChange(apply);
    void setDeliveries(activityId, items).then((r) => {
      if (r && "error" in r && r.error) {
        onError(r.error);
        onChange((c) => ({ ...c, deliveries: before }));
      } else onError("");
    });
  };

  const newActivity = () =>
    start(async () => {
      const r = await addActivity(ctrl.id, "", todayISO());
      if ("error" in r && r.error) return onError(r.error);
      const a = (r as { activity: ControlData["activities"][number] }).activity;
      onChange((c) => ({ ...c, activities: [...c.activities, a] }));
      setActId(a.id);
      setView("marcar");
    });

  const stats = useMemo(() => {
    if (!act) return null;
    let yes = 0, no = 0;
    for (const s of students) {
      const v = ctrl.deliveries[s.id]?.[act.id];
      if (v === true) yes++;
      else if (v === false) no++;
    }
    return { yes, no, blank: students.length - yes - no };
  }, [act, ctrl.deliveries, students]);

  return (
    <div>
      <div className="mb-4 rounded-2xl bg-brand-900 p-4 text-white">
        {editing ? (
          <div className="text-brand-900">
            <ControlForm
              termLabel="Mudar o nome ou o valor recalcula as notas na hora"
              busy={pending}
              initial={{ title: ctrl.title, points: ctrl.points }}
              onCancel={() => setEditing(false)}
              onSave={(title, points) =>
                start(async () => {
                  const r = await updateControl(ctrl.id, title, points);
                  if ("error" in r && r.error) return onError(r.error);
                  onChange((c) => ({ ...c, title: title.trim(), points }));
                  setEditing(false);
                })
              }
            />
          </div>
        ) : (
          <div className="flex flex-wrap items-center gap-3">
            <div className="min-w-0 flex-1">
              <p className="text-[19px] font-extrabold">{ctrl.title}</p>
              <p className="text-[13px] text-brand-100/90">
                {num(ctrl.points)} {ctrl.points === 1 ? "ponto" : "pontos"} no total
                {total === 0 && ", divididos entre as atividades que você lançar"}
                {total === 1 && ` · 1 atividade até agora. Ao lançar a 2ª, cada uma passa a valer ${num(valuePerActivity(ctrl.points, 2))}`}
                {total > 1 && ` ÷ ${total} atividades = ${num(valuePerActivity(ctrl.points, total))} cada uma`}
              </p>
            </div>
            <button type="button" onClick={() => setEditing(true)} className="grid h-9 w-9 place-items-center rounded-xl bg-white/15" aria-label="Editar">
              <Pencil size={16} />
            </button>
            <button
              type="button"
              onClick={() => {
                if (!confirm(`Apagar o controle “${ctrl.title}” com todas as atividades e marcações?`)) return;
                start(async () => {
                  const r = await deleteControl(ctrl.id);
                  if ("error" in r && r.error) return onError(r.error);
                  onDeleted();
                });
              }}
              className="grid h-9 w-9 place-items-center rounded-xl bg-white/15"
              aria-label="Apagar controle"
            >
              <Trash2 size={16} />
            </button>
          </div>
        )}
      </div>

      <div className="mb-3 flex items-center gap-2 overflow-x-auto pb-1">
        {ctrl.activities.map((a, i) => (
          <button
            key={a.id}
            type="button"
            onClick={() => {
              setActId(a.id);
              setView("marcar");
            }}
            className={`shrink-0 rounded-xl px-3 py-2 text-left text-[13px] font-bold ${a.id === actId && view === "marcar" ? "bg-brand-700 text-white" : "bg-white text-brand-900 ring-1 ring-line"}`}
          >
            {a.title || `Atividade ${i + 1}`}
            {a.due_date && <span className="block text-[11px] font-semibold opacity-75">{shortDate(a.due_date)}</span>}
          </button>
        ))}
        <button
          type="button"
          onClick={newActivity}
          disabled={pending}
          className="inline-flex shrink-0 items-center gap-1.5 rounded-xl bg-brand-50 px-3 py-2.5 text-[13px] font-bold text-brand-800 ring-1 ring-brand-200 disabled:opacity-50"
        >
          {pending ? <Loader2 size={15} className="animate-spin" /> : <Plus size={15} />} Nova atividade
        </button>
        {total > 0 && (
          <button
            type="button"
            onClick={() => setView(view === "tabela" ? "marcar" : "tabela")}
            className={`ml-auto inline-flex shrink-0 items-center gap-1.5 rounded-xl px-3 py-2.5 text-[13px] font-bold ${view === "tabela" ? "bg-brand-900 text-white" : "bg-white text-brand-900 ring-1 ring-line"}`}
          >
            <Table2 size={15} /> Tabela e notas
          </button>
        )}
      </div>

      {total === 0 ? (
        <div className="rounded-2xl border border-dashed border-line bg-white p-6 text-center text-[14px] text-muted">
          Nenhuma atividade ainda. Toque em <b>Nova atividade</b> sempre que passar uma atividade para a turma.
        </div>
      ) : view === "tabela" ? (
        <>
          <ExportGrades ctrl={ctrl} termLabel={termLabel} students={students} scoreOf={scoreOf} />
          <TableView ctrl={ctrl} students={students} scoreOf={scoreOf} onMark={mark} />
        </>
      ) : act ? (
        <>
          <ActivityHeader
            key={act.id}
            act={act}
            stats={stats!}
            onAll={() => mark(act.id, students.map((s) => ({ studentId: s.id, delivered: true })))}
            onRestMissing={() =>
              mark(
                act.id,
                students.filter((s) => ctrl.deliveries[s.id]?.[act.id] === undefined).map((s) => ({ studentId: s.id, delivered: false })),
              )
            }
            onSave={(title, due) =>
              start(async () => {
                const r = await renameActivity(act.id, title, due);
                if ("error" in r && r.error) return onError(r.error);
                onChange((c) => ({ ...c, activities: c.activities.map((a) => (a.id === act.id ? { ...a, title: title.trim() || a.title, due_date: due || null } : a)) }));
              })
            }
            onDelete={() => {
              if (!confirm(`Apagar “${act.title}”? As marcações dela somem e as notas são recalculadas.`)) return;
              start(async () => {
                const r = await deleteActivity(act.id);
                if ("error" in r && r.error) return onError(r.error);
                onChange((c) => ({ ...c, activities: c.activities.filter((a) => a.id !== act.id) }));
                setActId(ctrl.activities.filter((a) => a.id !== act.id).at(-1)?.id ?? "");
              });
            }}
          />
          <ul className="divide-y divide-line overflow-hidden rounded-2xl border border-line bg-white">
            {students.map((s) => {
              const v = ctrl.deliveries[s.id]?.[act.id];
              const sc = scoreOf(s.id);
              return (
                <li key={s.id} className="flex items-center gap-3 px-3 py-2.5">
                  <span className="w-6 shrink-0 text-right text-[13px] font-bold tabular-nums text-muted">{s.roll_number ?? "–"}</span>
                  <span className="min-w-0 flex-1 truncate text-[15px] font-semibold text-brand-900">{s.name}</span>
                  <span className="w-12 shrink-0 text-right text-[13px] font-bold tabular-nums text-muted">{sc === null ? "" : num(sc)}</span>
                  <button
                    type="button"
                    aria-label="Entregou"
                    onClick={() => mark(act.id, [{ studentId: s.id, delivered: v === true ? null : true }])}
                    className={`grid h-11 w-11 shrink-0 place-items-center rounded-xl text-[20px] font-extrabold active:scale-95 ${v === true ? "bg-green-600 text-white" : "bg-green-50 text-green-700 ring-1 ring-green-200"}`}
                  >
                    <Plus size={22} strokeWidth={3} />
                  </button>
                  <button
                    type="button"
                    aria-label="Não entregou"
                    onClick={() => mark(act.id, [{ studentId: s.id, delivered: v === false ? null : false }])}
                    className={`grid h-11 w-11 shrink-0 place-items-center rounded-xl active:scale-95 ${v === false ? "bg-red-600 text-white" : "bg-red-50 text-red-700 ring-1 ring-red-200"}`}
                  >
                    <Minus size={22} strokeWidth={3} />
                  </button>
                </li>
              );
            })}
          </ul>
        </>
      ) : null}
    </div>
  );
}

function ActivityHeader({
  act,
  stats,
  onAll,
  onRestMissing,
  onSave,
  onDelete,
}: {
  act: ControlData["activities"][number];
  stats: { yes: number; no: number; blank: number };
  onAll: () => void;
  onRestMissing: () => void;
  onSave: (title: string, due: string | null) => void;
  onDelete: () => void;
}) {
  const [title, setTitle] = useState(act.title);
  const [due, setDue] = useState(act.due_date ?? "");
  const dirty = title !== act.title || due !== (act.due_date ?? "");
  return (
    <div className="mb-3 rounded-2xl border border-line bg-white p-3">
      <div className="flex flex-wrap items-center gap-2">
        <input className="field min-w-0 flex-1 py-2! text-[15px] font-bold" value={title} onChange={(e) => setTitle(e.target.value)} maxLength={80} aria-label="Nome da atividade" />
        <input type="date" className="field w-40 py-2! text-[14px]" value={due} onChange={(e) => setDue(e.target.value)} aria-label="Data" />
        {dirty && (
          <button type="button" onClick={() => onSave(title, due || null)} className="inline-flex items-center gap-1 rounded-xl bg-brand-900 px-3 py-2 text-[13px] font-bold text-white">
            <Check size={15} /> Salvar
          </button>
        )}
        <button type="button" onClick={onDelete} className="grid h-9 w-9 place-items-center rounded-xl bg-gray-100 text-gray-600" aria-label="Apagar atividade">
          <Trash2 size={16} />
        </button>
      </div>
      <div className="mt-2.5 flex flex-wrap items-center gap-2 text-[13px]">
        <span className="rounded-full bg-green-50 px-2.5 py-1 font-bold text-green-800">+ {stats.yes} entregaram</span>
        <span className="rounded-full bg-red-50 px-2.5 py-1 font-bold text-red-800">− {stats.no} não</span>
        {stats.blank > 0 && <span className="rounded-full bg-gray-100 px-2.5 py-1 font-bold text-gray-700">{stats.blank} sem marcar</span>}
        <span className="ml-auto flex gap-2">
          <button type="button" onClick={onAll} className="rounded-lg bg-green-600 px-3 py-1.5 font-bold text-white">
            Todos entregaram
          </button>
          {stats.blank > 0 && (
            <button type="button" onClick={onRestMissing} className="rounded-lg bg-red-600 px-3 py-1.5 font-bold text-white">
              Resto: não entregou
            </button>
          )}
        </span>
      </div>
      <p className="mt-2 text-[12px] text-muted">Sem marcação conta como não entregue no cálculo da nota.</p>
    </div>
  );
}

/** Nome completo e nota para lançar em outro sistema (EducaDF, sistema da escola...). */
function ExportGrades({ ctrl, termLabel, students, scoreOf }: { ctrl: ControlData; termLabel: string; students: Student[]; scoreOf: (sid: string) => number | null }) {
  const score = (s: Student) => scoreOf(s.id);
  const saveSheet = () => {
    const file = new File([gradesToCsv(students, score)], `${fileTitle(ctrl.title, termLabel, "Notas")}.csv`, { type: "text/csv" });
    if (window.matchMedia("(pointer: coarse)").matches && canShareFiles(file)) void share(file);
    else download(file);
  };
  return (
    <div className="mb-3 rounded-2xl border border-line bg-white p-3">
      <p className="text-[15px] font-extrabold text-brand-900">Lançar em outro sistema</p>
      <p className="mb-2.5 text-[12px] text-muted">Nome completo e nota de {students.length} {students.length === 1 ? "aluno" : "alunos"}, na ordem da lista. Decimal com ponto (8.2).</p>
      <div className="grid gap-2 sm:grid-cols-3">
        <CopyButton primary text={() => gradesToCopy(students, score)} label="Copiar nome e nota" hint="Um aluno por linha" />
        <CopyButton text={() => columnText(gradeRows(students, score).map((r) => r[1]))} label="Copiar só as notas" hint="Uma nota por linha" />
        <button type="button" onClick={saveSheet} className="flex w-full items-center gap-3 rounded-2xl border border-line bg-white p-3.5 text-left text-brand-900 transition hover:border-brand-200 active:scale-[0.98]">
          <span className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-linear-to-br from-brand-700 to-brand-900 text-white">
            <FileSpreadsheet size={22} />
          </span>
          <span className="min-w-0">
            <span className="block font-bold">Planilha (Excel)</span>
            <span className="block text-[12px] text-muted">Colunas Aluno e Nota</span>
          </span>
        </button>
      </div>
    </div>
  );
}

function TableView({
  ctrl,
  students,
  scoreOf,
  onMark,
}: {
  ctrl: ControlData;
  students: Student[];
  scoreOf: (sid: string) => number | null;
  onMark: (activityId: string, items: { studentId: string; delivered: boolean | null }[]) => void;
}) {
  const next = (v: boolean | undefined) => (v === undefined ? true : v === true ? false : null);
  return (
    <div className="overflow-x-auto rounded-2xl border border-line bg-white">
      <table className="w-full border-collapse text-[13px]">
        <thead>
          <tr className="bg-brand-50/70">
            <th className="sticky left-0 z-10 bg-brand-50 px-3 py-2 text-left font-bold text-brand-900">Aluno</th>
            {ctrl.activities.map((a, i) => (
              <th key={a.id} className="px-1.5 py-2 text-center font-bold text-brand-900" title={a.title}>
                {i + 1}
                {a.due_date && <span className="block text-[10px] font-semibold text-muted">{shortDate(a.due_date)}</span>}
              </th>
            ))}
            <th className="px-3 py-2 text-right font-bold text-brand-900">Nota / {num(ctrl.points)}</th>
          </tr>
        </thead>
        <tbody>
          {students.map((s) => {
            const sc = scoreOf(s.id);
            return (
              <tr key={s.id} className="border-t border-line">
                <td className="sticky left-0 z-10 min-w-[150px] max-w-[190px] break-words bg-white leading-tight px-3 py-1.5 font-semibold text-brand-900">
                  {s.roll_number != null && <span className="mr-1.5 text-muted">{s.roll_number}</span>}
                  {s.name}
                </td>
                {ctrl.activities.map((a) => {
                  const v = ctrl.deliveries[s.id]?.[a.id];
                  return (
                    <td key={a.id} className="px-1 py-1 text-center">
                      <button
                        type="button"
                        onClick={() => onMark(a.id, [{ studentId: s.id, delivered: next(v) }])}
                        className={`grid h-8 w-8 place-items-center rounded-lg ${v === true ? "bg-green-600 text-white" : v === false ? "bg-red-600 text-white" : "bg-gray-100 text-gray-400"}`}
                        aria-label={v === true ? "entregou" : v === false ? "não entregou" : "sem marcar"}
                      >
                        {v === true ? <Plus size={16} strokeWidth={3} /> : v === false ? <X size={15} strokeWidth={3} /> : "·"}
                      </button>
                    </td>
                  );
                })}
                <td className="px-3 py-1.5 text-right text-[15px] font-extrabold tabular-nums text-brand-900">{sc === null ? "—" : formatRaw(sc, ".")}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="px-3 py-2 text-[12px] text-muted">Toque numa casa para trocar: + entregou → − não entregou → sem marcar.</p>
    </div>
  );
}
