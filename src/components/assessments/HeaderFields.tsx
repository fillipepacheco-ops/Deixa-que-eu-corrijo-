"use client";

import { useState } from "react";
import { DEFAULT_INSTRUCTIONS } from "@/lib/assessment/header";
import { LogoUpload } from "./LogoUpload";

export interface HeaderValues {
  title?: string | null;
  school_name?: string | null;
  school_logo_path?: string | null;
  subject?: string | null;
  grade_level?: string | null;
  class_id?: string | null;
  teacher_name?: string | null;
  applied_on?: string | null;
  max_score?: number | null;
  instructions?: string | null;
  term?: number | null;
  versions?: number | null;
  template_options?: { cover?: string } | null;
}

function Group({ title, hint, children }: { title: string; hint?: string; children: React.ReactNode }) {
  return (
    <fieldset className="rounded-2xl border border-line p-4 sm:p-5">
      <legend className="px-1.5 text-[13px] font-extrabold uppercase tracking-wide text-brand-700">{title}</legend>
      {hint && <p className="-mt-1 mb-3 text-[12px] text-muted">{hint}</p>}
      <div className="grid gap-4 sm:grid-cols-2">{children}</div>
    </fieldset>
  );
}

/**
 * Cabeçalho da avaliação. Estes mesmos dados vão para a capa da prova
 * (PDF e Word) e para os cartões-resposta.
 */
export interface SchoolOption {
  id: string;
  name: string;
  logo_path: string | null;
  logo_url: string | null;
}

const fold = (x: string) => x.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
const OTHER = "__outra";

export function HeaderFields({
  value = {},
  classes,
  logoUrl,
  schools = [],
  defaultSchoolId,
}: {
  value?: HeaderValues;
  classes: { id: string; name: string; school_id?: string | null }[];
  logoUrl?: string | null;
  /** escolas já cadastradas: escolher uma puxa o nome, a logo e as turmas dela */
  schools?: SchoolOption[];
  defaultSchoolId?: string | null;
}) {
  const classSchool = (id: string | null | undefined) => classes.find((c) => c.id === id)?.school_id ?? null;
  const initialSchool =
    schools.find((s) => s.id === classSchool(value.class_id))?.id ??
    schools.find((s) => value.school_name && fold(s.name) === fold(value.school_name))?.id ??
    (!value.school_name ? schools.find((s) => s.id === defaultSchoolId)?.id : undefined) ??
    (schools.length && !value.school_name ? schools[0].id : OTHER);
  const [schoolId, setSchoolId] = useState<string>(schools.length ? initialSchool : OTHER);
  const [classId, setClassId] = useState(value.class_id ?? "");
  const school = schools.find((s) => s.id === schoolId) ?? null;
  // ao trocar de escola: a logo dela (ou a que já estava, se for "outra")
  // (na escola que já estava, vale a logo que a avaliação já tinha; se não tinha, a da escola)
  const keepOwn = schoolId === initialSchool && !!value.school_logo_path;
  const logoPath = school && !keepOwn ? school.logo_path : (value.school_logo_path ?? null);
  const logoPreview = school && !keepOwn ? school.logo_url : (logoUrl ?? null);
  const shownClasses = school ? classes.filter((c) => !c.school_id || c.school_id === school.id) : classes;

  function pickSchool(id: string) {
    setSchoolId(id);
    const s = schools.find((x) => x.id === id);
    if (s && classId && classSchool(classId) && classSchool(classId) !== s.id) setClassId("");
  }
  function pickClass(id: string) {
    setClassId(id);
    const sid = classSchool(id);
    if (sid && schools.some((s) => s.id === sid)) setSchoolId(sid);
  }

  return (
    <div className="space-y-5">
      <Group title="Escola" hint={schools.length ? "Escolha a escola: o nome, a logo e as turmas dela vêm juntos." : "Preencha uma vez: fica salvo como padrão para as próximas avaliações."}>
        {schools.length > 0 && (
          <div className="sm:col-span-2">
            <label className="label" htmlFor="school_pick">Escola</label>
            <select className="field" id="school_pick" value={schoolId} onChange={(e) => pickSchool(e.target.value)}>
              {schools.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))}
              <option value={OTHER}>Outra escola (digitar o nome)</option>
            </select>
          </div>
        )}
        <div className="sm:col-span-2">
          <label className="label">Logo da escola</label>
          <LogoUpload key={schoolId} initialPath={logoPath} initialUrl={logoPreview} />
        </div>
        {school ? (
          <input type="hidden" name="school_name" value={school.name} />
        ) : (
          <div className="sm:col-span-2">
            <label className="label" htmlFor="school_name">Nome da escola</label>
            <input className="field" id="school_name" name="school_name" placeholder="Ex.: Centro Educacional São Francisco" defaultValue={value.school_name ?? ""} />
          </div>
        )}
        <div>
          <label className="label" htmlFor="applied_on">Data de aplicação</label>
          <input className="field" id="applied_on" name="applied_on" type="date" defaultValue={value.applied_on ?? ""} />
        </div>
        <div>
          <label className="label" htmlFor="term">Bimestre</label>
          <select className="field" id="term" name="term" defaultValue={value.term ? String(value.term) : ""}>
            <option value="">Automático (pelo título ou pela data)</option>
            {[1, 2, 3, 4].map((t) => (
              <option key={t} value={t}>
                {t}º bimestre
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="label" htmlFor="versions">Tipos de prova (versões)</label>
          <select className="field" id="versions" name="versions" defaultValue={String(value.versions ?? 1)}>
            <option value="1">Só uma (todos iguais)</option>
            <option value="2">2 tipos (A e B)</option>
            <option value="3">3 tipos (A, B e C)</option>
            <option value="4">4 tipos (A, B, C e D)</option>
          </select>
        </div>
        <div>
          <label className="label" htmlFor="teacher_name">Professor(a)</label>
          <input className="field" id="teacher_name" name="teacher_name" defaultValue={value.teacher_name ?? ""} />
        </div>
      </Group>

      <Group title="Turma" hint="O nome e o nº de cada aluno saem preenchidos automaticamente na capa e no cartão-resposta.">
        <div className="sm:col-span-2">
          <label className="label" htmlFor="class_id">Turma</label>
          <select className="field" id="class_id" name="class_id" value={classId} onChange={(e) => pickClass(e.target.value)}>
            <option value="">Sem turma (provas e cartões em branco)</option>
            {shownClasses.map((c) => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </select>
        </div>
      </Group>

      <Group title="Prova">
        <div className="sm:col-span-2">
          <label className="label" htmlFor="title">Título da avaliação *</label>
          <input className="field" id="title" name="title" required placeholder="Ex.: Avaliação Bimestral de Matemática" defaultValue={value.title ?? ""} />
        </div>
        <div>
          <label className="label" htmlFor="subject">Disciplina</label>
          <input className="field" id="subject" name="subject" placeholder="Ex.: Matemática (vazio = da turma)" defaultValue={value.subject ?? ""} />
        </div>
        <div>
          <label className="label" htmlFor="grade_level">Série</label>
          <input className="field" id="grade_level" name="grade_level" placeholder="Ex.: 9º ano (vazio = da turma)" defaultValue={value.grade_level ?? ""} />
        </div>
        <div className="sm:col-span-2">
          <label className="label" htmlFor="cover">Capa da prova</label>
          <select className="field" id="cover" name="cover" defaultValue={value.template_options?.cover === "economica" ? "economica" : "completa"}>
            <option value="completa">Capa completa (1ª página só com cabeçalho e instruções)</option>
            <option value="economica">Econômica (cabeçalho no topo e questões já na 1ª página)</option>
          </select>
        </div>
        <div>
          <label className="label" htmlFor="max_score">Nota máxima</label>
          <input className="field" id="max_score" name="max_score" inputMode="decimal" defaultValue={String(value.max_score ?? 10).replace(".", ",")} />
        </div>
        <div className="sm:col-span-2">
          <label className="label" htmlFor="instructions">Instruções da capa (uma por linha — numeração automática)</label>
          <textarea
            className="field min-h-44 text-[14px] leading-relaxed"
            id="instructions"
            name="instructions"
            defaultValue={value.instructions ?? DEFAULT_INSTRUCTIONS.join("\n")}
          />
        </div>
      </Group>
    </div>
  );
}
