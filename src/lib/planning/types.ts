/** Tipos da aba Planejamento. */

/** Uma aula (ou dia de aula) tirada do planejamento anual. */
export interface AnnualLesson {
  date: string; // AAAA-MM-DD
  bimestre: number | null;
  kind: string; // "Conteúdo", "Exercícios e correção", "Revisão"...
  aulas: { titulo: string; descricao: string }[];
  bncc: string[]; // EF09MA01...
  ref: string; // "Cap. 1"
}

export interface AnnualPlan {
  year: number | null;
  serie: string;
  professor: string;
  disciplina: string;
  turma: string;
  lessons: AnnualLesson[];
}

/** O que vai escrito em UM planejamento (uma folha/modelo preenchido). */
export interface PlanContent {
  professor: string;
  serie: string;
  turma: string;
  disciplina: string;
  bimestre: string;
  data: string; // dd/mm/aaaa (ou período)
  tempo: string;
  livro: string;
  paginas: string;
  tema: string;
  objeto: string;
  competencias: string[];
  habilidades: string[];
  objetivos: string[];
  recursos: string[]; // rótulos das opções a marcar
  recursosOutros: string;
  fixacao: string;
  avaliacao: string[]; // instrumentos a marcar
  criterios: string[];
  tarefa: string;
  mensagem: string;
  escola: string;
}

export type PlanKey = keyof PlanContent;

/** Campo encontrado no modelo da escola. */
export type TemplateField =
  | {
      type: "text"; // escreve depois do rótulo (ou por cima de um valor antigo)
      key: PlanKey;
      page: number;
      x: number;
      y: number;
      w: number;
      size: number;
      cover?: { x: number; w: number }; // valor antigo a apagar
      date?: boolean; // "____/____/_____"
    }
  | {
      type: "lines"; // linhas em branco "_____" (uma ou mais)
      key: PlanKey;
      page: number;
      lines: { x: number; y: number; w: number; bx?: number }[]; // bx = onde está o "[ ]"
      size: number;
      bullets?: boolean; // linhas com "[ ]": marca e escreve um item por linha
      right?: number; // até onde o texto pode ir à direita (fim do quadro/coluna), no modo parágrafo
      bottom?: number; // até onde o texto pode descer quando não cabe nas linhas (espaço livre do quadro)
      bg?: [number, number, number]; // cor do fundo atrás das linhas (0–1), para apagá-las sem deixar faixa
    }
  | {
      type: "check";
      key: PlanKey; // recursos | avaliacao
      page: number;
      x: number; // posição do "[ ]"
      y: number;
      size: number;
      label: string;
    };

export interface TemplateInfo {
  pages: { width: number; height: number }[];
  fields: TemplateField[];
  /** Rótulos encontrados que o app não sabe preencher (mostra para o professor). */
  ignored: string[];
}

export const PLAN_LABELS: Record<PlanKey, string> = {
  professor: "Professor(a)",
  serie: "Ano/Série",
  turma: "Turma",
  disciplina: "Disciplina",
  bimestre: "Bimestre",
  data: "Data",
  tempo: "Tempo previsto",
  livro: "Livro",
  paginas: "Páginas",
  tema: "Tema da aula",
  objeto: "Objeto de conhecimento",
  competencias: "Competências (BNCC)",
  habilidades: "Habilidades (BNCC)",
  objetivos: "Objetivos",
  recursos: "Recursos didáticos",
  recursosOutros: "Outros recursos",
  fixacao: "Fixação da aprendizagem",
  avaliacao: "Instrumentos de avaliação",
  criterios: "Critérios observados",
  tarefa: "Tarefa de casa",
  mensagem: "Mensagem aos pais/alunos",
  escola: "Escola",
};

export function emptyContent(): PlanContent {
  return {
    professor: "",
    serie: "",
    turma: "",
    disciplina: "",
    bimestre: "",
    data: "",
    tempo: "",
    livro: "",
    paginas: "",
    tema: "",
    objeto: "",
    competencias: [],
    habilidades: [],
    objetivos: [],
    recursos: [],
    recursosOutros: "",
    fixacao: "",
    avaliacao: [],
    criterios: [],
    tarefa: "",
    mensagem: "",
    escola: "",
  };
}
