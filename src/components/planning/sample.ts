import { emptyContent, type PlanContent } from "@/lib/planning/types";

/** Exemplo para mostrar como o modelo fica preenchido. */
export function sampleContent(): PlanContent {
  return {
    ...emptyContent(),
    escola: "Escola",
    professor: "Nome do(a) Professor(a)",
    serie: "9º ano",
    turma: "A",
    disciplina: "Matemática",
    bimestre: "1º Bimestre",
    data: "15/03/2027",
    tempo: "2 aulas (100 min)",
    livro: "Livro didático",
    paginas: "Cap. 3",
    tema: "Razão, proporção e grandezas",
    objeto: "Razão e proporção; propriedades das proporções; grandezas direta e inversamente proporcionais.",
    competencias: ["CE2 – Raciocínio lógico, investigação e argumentação.", "CE3 – Relações entre conceitos e procedimentos matemáticos."],
    habilidades: ["(EF09MA08) Resolver e elaborar problemas que envolvam relações de proporcionalidade direta e inversa entre duas ou mais grandezas."],
    objetivos: ["Compreender razão e proporção.", "Diferenciar grandezas direta e inversamente proporcionais.", "Resolver problemas com regra de três."],
    recursos: ["Livro didático", "Quadro", "Datashow / Projetor"],
    avaliacao: ["Observação", "Exercícios", "Registro no caderno"],
    fixacao: "Resolução de exercícios do livro em sala, com correção no quadro.",
    criterios: ["Participação", "Compreensão do conteúdo", "Resolução das atividades", "Registro no caderno"],
    tarefa: "Exercícios do livro, Cap. 3.",
    mensagem: "Olá, famílias! Hoje estudamos razão e proporção. Tarefa: exercícios do livro, Cap. 3.",
  };
}
