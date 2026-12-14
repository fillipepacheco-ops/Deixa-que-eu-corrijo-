"use client";

import { useEffect, useState, useTransition } from "react";
import { setAssessmentCover } from "@/services/assessments";
import { FileDown, FileStack, FileText, Printer, ScanLine, User, Users } from "lucide-react";
import { FileButton } from "./FileButton";
import { MultiClassPrint } from "./MultiClassPrint";
import { fileTitle } from "@/lib/assessment/header";

const DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document";

/**
 * Impressão da prova e do cartão-resposta: para a turma toda ou só para os alunos escolhidos.
 * "Prova + cartão" junta, para cada aluno, a prova seguida do cartão dele.
 */
export function PrintPanel({
  assessmentId,
  title,
  students,
  className,
  hasQuestions,
  hasObjective,
  cover = "completa",
  classes = [],
  preselectedClasses = [],
}: {
  assessmentId: string;
  title: string;
  students: { id: string; name: string; roll_number: number | null }[];
  className: string | null;
  hasQuestions: boolean;
  hasObjective: boolean;
  cover?: "completa" | "economica";
  /** Turmas do professor (para imprimir várias de uma vez) e as já marcadas (esta + as que já têm cópia). */
  classes?: { id: string; name: string }[];
  preselectedClasses?: string[];
}) {
  const [capa, setCapa] = useState(cover);
  const [saving, startSave] = useTransition();
  const pickCover = (c: "completa" | "economica") => {
    setCapa(c);
    startSave(async () => {
      await setAssessmentCover(assessmentId, c);
    });
  };
  // Cartões por folha (1 = folha inteira; 2 = dois lado a lado, para recortar). Fica lembrado neste aparelho.
  const [perSheet, setPerSheet] = useState<1 | 2>(1);
  useEffect(() => {
    try {
      if (localStorage.getItem("dqec:cartoes-por-folha") === "2") setPerSheet(2);
    } catch {}
  }, []);
  const pickPerSheet = (n: 1 | 2) => {
    setPerSheet(n);
    try {
      localStorage.setItem("dqec:cartoes-por-folha", String(n));
    } catch {}
  };
  // Impressora frente e verso: cada prova fecha em número par de páginas (o cartão sai em folha própria).
  const [duplex, setDuplex] = useState(false);
  useEffect(() => {
    try {
      if (localStorage.getItem("dqec:frente-verso") === "1") setDuplex(true);
    } catch {}
  }, []);
  const pickDuplex = (on: boolean) => {
    setDuplex(on);
    try {
      localStorage.setItem("dqec:frente-verso", on ? "1" : "0");
    } catch {}
  };
  const fv = duplex ? "&fv=1" : "";
  const [scope, setScope] = useState<"turma" | "aluno">("turma");
  const [picked, setPicked] = useState<string[]>([]);
  const chosen = students.filter((s) => picked.includes(s.id)); // na ordem da chamada
  const one = chosen.length === 1 ? chosen[0] : null;
  const base = `/api/avaliacoes/${assessmentId}/imprimir`;
  const who = scope === "aluno" && chosen.length ? `&aluno=${chosen.map((s) => s.id).join(",")}` : "";
  // nome do arquivo: "1ºK - Avaliação de Recuperação - 2ºBimestre" (+ o aluno, se for de um só)
  const who1 = scope === "aluno" && chosen.length ? (one ? one.name : `${chosen.length} alunos`) : "";
  const name = (kind: string, ext = "pdf") => `${fileTitle(title, className, [kind, who1].filter(Boolean).join(" - "))}.${ext}`;
  const toggle = (id: string) => setPicked((p) => (p.includes(id) ? p.filter((x) => x !== id) : [...p, id]));

  const noQ = hasQuestions ? undefined : "Adicione questões primeiro";
  const needStudent = scope === "aluno" && !chosen.length ? "Marque os alunos acima" : undefined;
  const noStudents = students.length === 0 ? "A turma não tem alunos" : undefined;
  const noObj = hasObjective ? undefined : "Precisa de questão objetiva";

  const tab = (active: boolean) =>
    `flex flex-1 items-center justify-center gap-1.5 rounded-lg px-3 py-2.5 text-[14px] font-semibold transition ${
      active ? "bg-white text-brand-900 shadow-sm" : "text-brand-700"
    }`;

  return (
    <section id="imprimir" className="mb-7 scroll-mt-20 rounded-2xl border border-line bg-white p-4 sm:p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <h2 className="flex items-center gap-2 text-[16px] font-bold text-brand-900">
          <Printer size={19} /> Imprimir
        </h2>
        <div className="flex w-full rounded-xl bg-brand-50 p-1 sm:w-auto">
          <button type="button" className={tab(scope === "turma")} onClick={() => setScope("turma")}>
            <Users size={16} /> Turma toda{students.length ? ` (${students.length})` : ""}
          </button>
          <button type="button" className={tab(scope === "aluno")} onClick={() => setScope("aluno")} disabled={!students.length}>
            <User size={16} /> Escolher alunos{chosen.length ? ` (${chosen.length})` : ""}
          </button>
        </div>
      </div>

      <div className="mb-4 rounded-xl border border-line p-3">
        <p className="mb-2 text-[13px] font-bold text-brand-900">
          Capa da prova {saving && <span className="font-semibold text-muted">· salvando…</span>}
        </p>
        <div className="grid gap-2 sm:grid-cols-2">
          {(
            [
              ["completa", "Capa completa", "1ª página só com cabeçalho e instruções"],
              ["economica", "Capa econômica", "Cabeçalho no topo e questões já na 1ª página (gasta menos papel)"],
            ] as const
          ).map(([v, t, d]) => (
            <button
              key={v}
              type="button"
              onClick={() => pickCover(v)}
              aria-pressed={capa === v}
              className={`rounded-xl border-2 px-3 py-2.5 text-left transition ${capa === v ? "border-brand-700 bg-brand-50" : "border-line bg-white"}`}
            >
              <span className="block text-[14px] font-bold text-brand-900">{t}</span>
              <span className="block text-[12px] text-muted">{d}</span>
            </button>
          ))}
        </div>
      </div>

      {hasObjective && (
        <div className="mb-4 rounded-xl border border-line p-3">
          <p className="mb-2 text-[13px] font-bold text-brand-900">Cartões-resposta por folha</p>
          <div className="grid gap-2 sm:grid-cols-2">
            {(
              [
                [1, "1 por folha", "Cada cartão numa folha A4 inteira"],
                [2, "2 por folha", "Metade do papel: corte na linha tracejada e entregue um para cada aluno"],
              ] as const
            ).map(([v, t, d]) => (
              <button
                key={v}
                type="button"
                onClick={() => pickPerSheet(v)}
                aria-pressed={perSheet === v}
                className={`rounded-xl border-2 px-3 py-2.5 text-left transition ${perSheet === v ? "border-brand-700 bg-brand-50" : "border-line bg-white"}`}
              >
                <span className="block text-[14px] font-bold text-brand-900">{t}</span>
                <span className="block text-[12px] text-muted">{d}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      <label className="mb-4 flex cursor-pointer items-center gap-3 rounded-xl border border-line p-3">
        <input type="checkbox" className="h-5 w-5 shrink-0 accent-brand-700" checked={duplex} onChange={(e) => pickDuplex(e.target.checked)} />
        <span>
          <span className="block text-[14px] font-bold text-brand-900">Impressora frente e verso</span>
          <span className="block text-[12px] text-muted">O cartão de cada aluno sai sempre numa folha separada (não cai no verso da prova)</span>
        </span>
      </label>

      {scope === "aluno" && (
        <div className="mb-4 rounded-xl border border-line">
          <div className="flex items-center justify-between gap-2 border-b border-line px-3 py-2">
            <span className="text-[13px] font-semibold text-brand-900">
              {chosen.length ? `${chosen.length} de ${students.length} marcados` : "Marque de quem você quer imprimir"}
            </span>
            <span className="flex gap-3 text-[13px] font-semibold text-brand-700">
              <button type="button" onClick={() => setPicked(students.map((s) => s.id))}>
                Todos
              </button>
              <button type="button" onClick={() => setPicked([])}>
                Limpar
              </button>
            </span>
          </div>
          <div className="grid max-h-72 overflow-y-auto sm:grid-cols-2">
            {students.map((s) => (
              <label key={s.id} className="flex cursor-pointer items-center gap-3 px-3 py-2.5 text-[14px] has-checked:bg-brand-50/70">
                <input type="checkbox" className="h-5 w-5 shrink-0 accent-brand-700" checked={picked.includes(s.id)} onChange={() => toggle(s.id)} />
                <span className="w-6 shrink-0 text-right text-[13px] font-bold tabular-nums text-muted">{s.roll_number ?? "–"}</span>
                <span className="min-w-0 truncate text-brand-900">{s.name}</span>
              </label>
            ))}
          </div>
        </div>
      )}

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        <FileButton
          key={`kit${who}${fv}`}
          href={`${base}?doc=kit${who}${fv}`}
          filename={name("")}
          mime="application/pdf"
          icon={<FileStack size={24} />}
          title="Prova + cartão"
          subtitle={scope === "turma" ? "Para cada aluno: a prova e o cartão dele, em ordem" : one ? "A prova e o cartão deste aluno" : "Para cada aluno marcado: a prova e o cartão dele"}
          disabled={noQ ?? needStudent ?? noStudents ?? noObj}
        />
        <FileButton
          key={`prova${who}${fv}`}
          href={`${base}?doc=prova${who}${fv}`}
          filename={name("Provas")}
          mime="application/pdf"
          icon={<FileDown size={24} />}
          title={scope === "turma" ? "Provas da turma" : one ? "Prova do aluno" : "Provas dos marcados"}
          subtitle={scope === "turma" ? `Uma por aluno${className ? ` da ${className}` : ""}, com nome na capa` : "Com nome e nº na capa"}
          disabled={noQ ?? needStudent ?? (scope === "turma" ? noStudents : undefined)}
        />
        <FileButton
          key={`cartao${who}${perSheet}`}
          href={`${base}?doc=cartao${who}${perSheet === 2 ? "&porfolha=2" : ""}`}
          filename={name("Cartões")}
          mime="application/pdf"
          icon={<ScanLine size={24} />}
          title={scope === "turma" ? "Cartões da turma" : one ? "Cartão do aluno" : "Cartões dos marcados"}
          subtitle={
            (scope === "turma" ? `Um por aluno + ${students.length ? "3 em branco" : "35 em branco"}` : "Com o código e o nome de cada um") +
            (perSheet === 2 ? " · 2 por folha" : "")
          }
          disabled={noQ ?? noObj ?? needStudent}
        />
        {scope === "turma" && (
          <>
            <FileButton
              href={`${base}?doc=prova&branco=1`}
              filename={name("Em branco")}
              mime="application/pdf"
              icon={<FileDown size={24} />}
              title="Prova em branco"
              subtitle="Uma cópia sem nome (para xerox)"
              disabled={noQ}
            />
            <FileButton
              href={`/api/avaliacoes/${assessmentId}/docx`}
              filename={name("", "docx")}
              mime={DOCX}
              icon={<FileText size={24} />}
              title="Prova no Word"
              subtitle="Arquivo editável (.docx)"
              disabled={noQ}
            />
          </>
        )}
      </div>

      {classes.length > 1 && (
        <MultiClassPrint
          assessmentId={assessmentId}
          title={title}
          classes={classes}
          preselected={preselectedClasses}
          duplex={duplex}
          perSheet={perSheet}
          hasObjective={hasObjective}
          hasQuestions={hasQuestions}
        />
      )}
    </section>
  );
}
