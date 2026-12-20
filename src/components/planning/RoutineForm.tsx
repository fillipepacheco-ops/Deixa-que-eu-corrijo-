"use client";

import { useMemo, useRef, useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import { CalendarDays, Loader2, Upload } from "lucide-react";
import { loadPdfJs } from "@/components/viewer/render-pdf";
import { buttonClass } from "@/components/ui/button";
import { readPdfItems } from "@/lib/planning/pdf-items";
import { parseAnnualItems } from "@/lib/planning/annual";
import { DEFAULTS, fmtDate, lessonsBetween, type SetupDefaults } from "@/lib/planning/content";
import { addDays, periodLabel, todayBR, upcoming } from "@/lib/planning/schedule";
import type { AnnualLesson } from "@/lib/planning/types";
import { createRoutine, readAnnualWithAI, updateRoutine } from "@/services/planning";

export interface RoutineInitial {
  id?: string;
  templateId: string;
  name: string;
  annualName: string;
  defaults: SetupDefaults;
  lessons: AnnualLesson[];
  groupMode: "dia" | "periodo";
  firstSend: string;
  nextSend?: string;
  intervalDays: number;
  emails: string;
  whatsapp: string;
  autoSend: boolean;
  useAi: boolean;
}

export function RoutineForm({
  templates,
  initial,
}: {
  templates: { id: string; name: string; school: string }[];
  initial?: RoutineInitial;
}) {
  const router = useRouter();
  const editing = Boolean(initial?.id);
  const fileInput = useRef<HTMLInputElement>(null);
  const [templateId, setTemplateId] = useState(initial?.templateId ?? templates[0]?.id ?? "");
  const [name, setName] = useState(initial?.name ?? "Planejamento quinzenal");
  const [annualName, setAnnualName] = useState(initial?.annualName ?? "");
  const [lessons, setLessons] = useState<AnnualLesson[]>(initial?.lessons ?? []);
  const [d, setD] = useState<SetupDefaults>(initial?.defaults ?? { ...DEFAULTS, escola: templates[0]?.school ?? "" });
  const [groupMode, setGroupMode] = useState<"dia" | "periodo">(initial?.groupMode ?? "dia");
  const [firstSend, setFirstSend] = useState(initial?.nextSend ?? initial?.firstSend ?? "");
  const [intervalDays, setIntervalDays] = useState(initial?.intervalDays ?? 15);
  const [emails, setEmails] = useState(initial?.emails ?? "");
  const [whatsapp, setWhatsapp] = useState(initial?.whatsapp ?? "");
  const [autoSend, setAutoSend] = useState(initial?.autoSend ?? true);
  const [useAi, setUseAi] = useState(initial?.useAi ?? true);
  const [reading, setReading] = useState("");
  const [error, setError] = useState("");
  const [saving, start] = useTransition();

  const set = (k: keyof SetupDefaults, v: string | number) => setD((x) => ({ ...x, [k]: v }));

  async function onAnnual(f: File) {
    setError("");
    setReading("Lendo o planejamento anual…");
    try {
      if (!/\.pdf$/i.test(f.name)) throw new Error("Envie o planejamento anual em PDF.");
      const bytes = new Uint8Array(await f.arrayBuffer());
      const pdfjs = await loadPdfJs(new URL("pdfjs-dist/legacy/build/pdf.worker.min.mjs", import.meta.url).toString());
      const { items } = await readPdfItems(pdfjs, bytes);
      const plan = parseAnnualItems(items);
      let ls = plan.lessons;
      if (ls.length < 3) {
        setReading("Formato diferente: lendo com a IA (pode levar até 1 minuto)…");
        const text = items.map((i) => i.str).join(" ");
        const r = await readAnnualWithAI(text, plan.year ?? Number(todayBR().slice(0, 4)) + 1);
        if ("error" in r && r.error) throw new Error(r.error);
        ls = (r as { lessons: AnnualLesson[] }).lessons;
      }
      if (!ls.length) throw new Error("Não encontrei aulas com datas neste arquivo.");
      setLessons(ls);
      setAnnualName(f.name);
      setD((x) => ({
        ...x,
        professor: x.professor || plan.professor,
        serie: x.serie || plan.serie.replace(/\s*[–-]\s*Ensino.*$/i, ""),
        disciplina: x.disciplina || plan.disciplina,
        turma: x.turma || (/_{3,}/.test(plan.turma) ? "" : plan.turma),
      }));
      if (!firstSend) {
        const firstLesson = ls[0].date;
        const t = todayBR();
        setFirstSend(firstLesson > t ? addDays(firstLesson, -3) : t);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Não consegui ler o arquivo.");
    } finally {
      setReading("");
    }
  }

  const preview = useMemo(() => {
    if (!firstSend || !lessons.length || !(intervalDays > 0)) return [];
    return upcoming(firstSend, intervalDays, 6).map((p) => ({ ...p, n: lessonsBetween(lessons, p.from, p.to).length }));
  }, [firstSend, intervalDays, lessons]);

  const range = lessons.length ? `${fmtDate(lessons[0].date)} a ${fmtDate(lessons[lessons.length - 1].date)}` : "";

  function save() {
    setError("");
    start(async () => {
      const input = { templateId, name, annualName, defaults: d, lessons, groupMode, firstSend, intervalDays, emails, whatsapp, autoSend, useAi };
      const r = editing ? await updateRoutine(initial!.id!, { ...input, nextSend: firstSend }) : await createRoutine(input);
      if ("error" in r && r.error) setError(r.error);
      else router.push(editing ? `/planejamento/rotina/${initial!.id}` : `/planejamento/rotina/${(r as unknown as { id: string }).id}`);
    });
  }

  if (!templates.length) {
    return <p className="text-[15px] text-muted">Primeiro suba o modelo de planejamento da escola.</p>;
  }

  return (
    <div className="grid gap-5 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)]">
      <div className="space-y-5">
        <section className="space-y-4 rounded-xl border border-line bg-white p-5">
          <h2 className="font-extrabold text-brand-900">1. Modelo e planejamento anual</h2>
          <div>
            <label className="label" htmlFor="tpl">Modelo da escola</label>
            <select
              id="tpl"
              className="field"
              value={templateId}
              onChange={(e) => {
                setTemplateId(e.target.value);
                const s = templates.find((t) => t.id === e.target.value)?.school;
                if (s && !d.escola) set("escola", s);
              }}
            >
              {templates.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <input ref={fileInput} type="file" accept="application/pdf,.pdf" className="hidden" onChange={(e) => e.target.files?.[0] && onAnnual(e.target.files[0])} />
            <button type="button" className={buttonClass(lessons.length ? "secondary" : "primary")} onClick={() => fileInput.current?.click()} disabled={Boolean(reading)}>
              {reading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}
              {lessons.length ? "Trocar planejamento anual" : "Subir planejamento anual (PDF)"}
            </button>
            {reading && <p className="mt-2 text-[14px] text-muted">{reading}</p>}
            {lessons.length > 0 && !reading && (
              <p className="mt-2 text-[14px] text-brand-900">
                <b>{lessons.length} dias de aula</b> encontrados ({range}){annualName ? ` em ${annualName}` : ""}.
              </p>
            )}
          </div>
        </section>

        <section className="space-y-4 rounded-xl border border-line bg-white p-5">
          <h2 className="font-extrabold text-brand-900">2. Dados que se repetem</h2>
          <div className="grid gap-3 sm:grid-cols-2">
            {(
              [
                ["professor", "Professor(a)"],
                ["escola", "Escola"],
                ["serie", "Ano/Série"],
                ["turma", "Turma(s)"],
                ["disciplina", "Disciplina"],
                ["livro", "Livro"],
              ] as const
            ).map(([k, label]) => (
              <div key={k}>
                <label className="label" htmlFor={`d-${k}`}>{label}</label>
                <input id={`d-${k}`} className="field" value={String(d[k] ?? "")} onChange={(e) => set(k, e.target.value)} />
              </div>
            ))}
            <div>
              <label className="label" htmlFor="d-min">Minutos por aula</label>
              <input id="d-min" type="number" min={20} max={120} className="field" value={d.minutosAula} onChange={(e) => set("minutosAula", Number(e.target.value) || 50)} />
            </div>
            <div>
              <label className="label" htmlFor="mode">Um planejamento por</label>
              <select id="mode" className="field" value={groupMode} onChange={(e) => setGroupMode(e.target.value as "dia" | "periodo")}>
                <option value="dia">Dia de aula (vários no mesmo arquivo)</option>
                <option value="periodo">Período inteiro (um só)</option>
              </select>
            </div>
          </div>
        </section>

        <section className="space-y-4 rounded-xl border border-line bg-white p-5">
          <h2 className="font-extrabold text-brand-900">3. Envio</h2>
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="label" htmlFor="first">{editing ? "Próximo envio" : "Primeiro envio"}</label>
              <input id="first" type="date" className="field" value={firstSend} onChange={(e) => setFirstSend(e.target.value)} />
            </div>
            <div>
              <label className="label" htmlFor="int">A cada quantos dias</label>
              <input id="int" type="number" min={1} max={120} className="field" value={intervalDays} onChange={(e) => setIntervalDays(Number(e.target.value) || 15)} />
            </div>
            <div className="sm:col-span-2">
              <label className="label" htmlFor="em">E-mail da coordenação</label>
              <input id="em" className="field" value={emails} onChange={(e) => setEmails(e.target.value)} placeholder="coordenacao@escola.com.br (separe vários com vírgula)" />
            </div>
            <div className="sm:col-span-2">
              <label className="label" htmlFor="wa">WhatsApp da coordenação (opcional)</label>
              <input id="wa" className="field" value={whatsapp} onChange={(e) => setWhatsapp(e.target.value)} placeholder="(61) 99999-9999" inputMode="tel" />
            </div>
          </div>
          <label className="flex items-start gap-2 text-[14px] text-brand-900">
            <input type="checkbox" className="mt-1" checked={autoSend} onChange={(e) => setAutoSend(e.target.checked)} />
            <span>
              <b>Enviar sozinho por e-mail</b> na data, às 7h. Até lá, você pode abrir, conferir e editar.
            </span>
          </label>
          <label className="flex items-start gap-2 text-[14px] text-brand-900">
            <input type="checkbox" className="mt-1" checked={useAi} onChange={(e) => setUseAi(e.target.checked)} />
            <span>
              <b>Escrever objetivos, critérios, tarefa e recado com IA</b> (sem isso, o app usa textos padrão).
            </span>
          </label>
          <div>
            <label className="label" htmlFor="rname">Nome deste envio</label>
            <input id="rname" className="field" value={name} onChange={(e) => setName(e.target.value)} />
          </div>
          {error && <p className="text-[14px] font-semibold text-red-700">{error}</p>}
          <button type="button" className={buttonClass()} disabled={saving || !lessons.length || !firstSend} onClick={save}>
            {saving ? "Salvando…" : editing ? "Salvar alterações" : "Ativar envio automático"}
          </button>
        </section>
      </div>

      <aside className="h-fit rounded-xl border border-line bg-white p-5">
        <h2 className="mb-3 flex items-center gap-2 font-extrabold text-brand-900">
          <CalendarDays className="h-5 w-5 text-brand-700" /> Próximos envios
        </h2>
        {preview.length === 0 ? (
          <p className="text-[14px] text-muted">Suba o planejamento anual e escolha a data do primeiro envio para ver o calendário.</p>
        ) : (
          <ul className="divide-y divide-line">
            {preview.map((p) => (
              <li key={p.from} className="py-2.5">
                <p className="font-bold text-brand-900">Envio em {fmtDate(p.from)}</p>
                <p className="text-[13px] text-muted">
                  Aulas de {periodLabel(p.from, p.to)}: {p.n === 0 ? "nenhuma (não envia)" : `${p.n} ${p.n === 1 ? "dia" : "dias"} de aula`}
                </p>
              </li>
            ))}
          </ul>
        )}
      </aside>
    </div>
  );
}
