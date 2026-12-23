import { formatRaw, tableText, toCsv } from "@/lib/results/diary";

type Student = { name: string };

/** Nome completo + nota do controle, uma linha por aluno (na ordem da tela), decimal sempre com ponto (8.2). Sem atividade lançada = em branco. */
export function gradeRows<T extends Student>(students: T[], scoreOf: (s: T) => number | null): string[][] {
  return students.map((s) => {
    const v = scoreOf(s);
    return [s.name.replace(/\s+/g, " ").trim(), v === null ? "" : formatRaw(v, ".")];
  });
}

/** Para colar no diário/automação: sem cabeçalho, nome e nota separados por tabulação. */
export const gradesToCopy = <T extends Student>(students: T[], scoreOf: (s: T) => number | null) => tableText(gradeRows(students, scoreOf));

/** Planilha: as mesmas duas colunas, com cabeçalho. */
export const gradesToCsv = <T extends Student>(students: T[], scoreOf: (s: T) => number | null) => toCsv([["Aluno", "Nota"], ...gradeRows(students, scoreOf)]);
