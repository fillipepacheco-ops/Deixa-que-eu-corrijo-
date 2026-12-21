"use client";

import { useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import { Sparkles } from "lucide-react";
import { buttonClass } from "@/components/ui/button";
import type { SetupDefaults } from "@/lib/planning/content";
import { todayBR } from "@/lib/planning/schedule";
import { createSingleDoc } from "@/services/planning";

export function SingleDocForm({
  templates,
  classes,
}: {
  templates: { id: string; name: string; defaults: SetupDefaults }[];
  classes: { id: string; name: string }[];
}) {
  const router = useRouter();
  const [templateId, setTemplateId] = useState(templates[0]?.id ?? "");
  const tpl = templates.find((t) => t.id === templateId);
  const [d, setD] = useState<SetupDefaults>(tpl!.defaults);
  const [classId, setClassId] = useState("");
  const [date, setDate] = useState(todayBR());
  const [bimestre, setBimestre] = useState("");
  const [tema, setTema] = useState("");
  const [objeto, setObjeto] = useState("");
  const [habilidades, setHabilidades] = useState("");
  const [error, setError] = useState("");
  const [pending, start] = useTransition();
  const set = (k: keyof SetupDefaults, v: string) => setD((x) => ({ ...x, [k]: v }));

  return (
    <div className="max-w-3xl space-y-5">
      <section className="space-y-4 rounded-xl border border-line bg-white p-5">
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="sm:col-span-2">
            <label className="label" htmlFor="tpl">Modelo da escola</label>
            <select
              id="tpl"
              className="field"
              value={templateId}
              onChange={(e) => {
                setTemplateId(e.target.value);
                const t = templates.find((x) => x.id === e.target.value);
                if (t) setD(t.defaults);
              }}
            >
              {templates.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name}
                </option>
              ))}
            </select>
          </div>
          {classes.length > 0 && (
            <div className="sm:col-span-2">
              <label className="label" htmlFor="turma">Turma</label>
              <select
                id="turma"
                className="field"
                value={classId}
                onChange={(e) => {
                  setClassId(e.target.value);
                  const c = classes.find((x) => x.id === e.target.value);
                  if (c) set("turma", c.name);
                }}
              >
                <option value="">—</option>
                {classes.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
          )}
          <div>
            <label className="label" htmlFor="date">Data da aula</label>
            <input id="date" type="date" className="field" value={date} onChange={(e) => setDate(e.target.value)} />
          </div>
          <div>
            <label className="label" htmlFor="bim">Bimestre</label>
            <select id="bim" className="field" value={bimestre} onChange={(e) => setBimestre(e.target.value)}>
              <option value="">—</option>
              {[1, 2, 3, 4].map((b) => (
                <option key={b} value={b}>
                  {b}º Bimestre
                </option>
              ))}
            </select>
          </div>
          {(
            [
              ["professor", "Professor(a)"],
              ["turma", "Turma"],
              ["serie", "Ano/Série"],
              ["disciplina", "Disciplina"],
              ["livro", "Livro"],
            ] as const
          ).map(([k, label]) => (
            <div key={k}>
              <label className="label" htmlFor={`d-${k}`}>{label}</label>
              <input id={`d-${k}`} className="field" value={String(d[k] ?? "")} onChange={(e) => set(k, e.target.value)} />
            </div>
          ))}
        </div>
      </section>
      <section className="space-y-4 rounded-xl border border-line bg-white p-5">
        <h2 className="font-extrabold text-brand-900">O que você vai trabalhar</h2>
        <div>
          <label className="label" htmlFor="tema">Tema da aula</label>
          <input id="tema" className="field" value={tema} onChange={(e) => setTema(e.target.value)} placeholder="Ex.: Equação do 2º grau – fórmula de Bhaskara" />
        </div>
        <div>
          <label className="label" htmlFor="obj">Conteúdos</label>
          <textarea id="obj" className="field min-h-[90px]" value={objeto} onChange={(e) => setObjeto(e.target.value)} placeholder="Ex.: discriminante; número de raízes reais; resolução de equações completas; problemas." />
        </div>
        <div>
          <label className="label" htmlFor="hab">Habilidades da BNCC (opcional)</label>
          <input id="hab" className="field" value={habilidades} onChange={(e) => setHabilidades(e.target.value)} placeholder="Ex.: EF09MA09 — se deixar em branco, a IA sugere" />
        </div>
        <p className="text-[13px] text-muted">O app completa o resto: competências, objetivos, recursos, fixação, avaliação, critérios, tarefa de casa e recado.</p>
        {error && <p className="text-[14px] font-semibold text-red-700">{error}</p>}
        <button
          type="button"
          className={buttonClass()}
          disabled={pending}
          onClick={() =>
            start(async () => {
              setError("");
              const r = await createSingleDoc({ templateId, classId: classId || null, date, tema, objeto, habilidades, bimestre, defaults: d });
              if ("error" in r && r.error) setError(r.error);
              else router.push(`/planejamento/${(r as { id: string }).id}`);
            })
          }
        >
          <Sparkles className="h-4 w-4" /> {pending ? "Montando o planejamento…" : "Montar planejamento"}
        </button>
      </section>
    </div>
  );
}
