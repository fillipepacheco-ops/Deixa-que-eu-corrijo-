/** BNCC – Matemática (Anos Finais): competências específicas e habilidades do 9º ano. */

export const COMPETENCIAS_MAT_EF: string[] = [
  "CE1 – Reconhecer que a Matemática é uma ciência humana, fruto das necessidades e preocupações de diferentes culturas, em diferentes momentos históricos.",
  "CE2 – Desenvolver o raciocínio lógico, o espírito de investigação e a capacidade de produzir argumentos convincentes.",
  "CE3 – Compreender as relações entre conceitos e procedimentos dos diferentes campos da Matemática e de outras áreas do conhecimento.",
  "CE4 – Fazer observações sistemáticas de aspectos quantitativos e qualitativos presentes nas práticas sociais e culturais.",
  "CE5 – Utilizar processos e ferramentas matemáticas, inclusive tecnologias digitais, para modelar e resolver problemas cotidianos.",
  "CE6 – Enfrentar situações-problema em múltiplos contextos, expressando suas respostas e sintetizando conclusões.",
  "CE7 – Desenvolver e/ou discutir projetos que abordem questões de urgência social, com base em princípios éticos e democráticos.",
  "CE8 – Interagir com seus pares de forma cooperativa, trabalhando coletivamente no planejamento e na resolução de problemas.",
];

/** Versão curta (cabe nas linhas do modelo). */
export const COMPETENCIAS_CURTAS: string[] = [
  "CE1 – Matemática como construção humana.",
  "CE2 – Raciocínio lógico e argumentação.",
  "CE3 – Conceitos e procedimentos matemáticos.",
  "CE4 – Análise de práticas sociais e culturais.",
  "CE5 – Ferramentas e tecnologias digitais.",
  "CE6 – Resolução de situações-problema.",
  "CE7 – Projetos de relevância social.",
  "CE8 – Trabalho cooperativo.",
];

export const HABILIDADES: Record<string, string> = {
  EF09MA01: "Reconhecer que, uma vez fixada uma unidade de comprimento, existem segmentos de reta cujo comprimento não é expresso por número racional.",
  EF09MA02: "Reconhecer um número irracional como um número real cuja representação decimal é infinita e não periódica, e estimar a localização de alguns deles na reta numérica.",
  EF09MA03: "Efetuar cálculos com números reais, inclusive potências com expoentes fracionários.",
  EF09MA04: "Resolver e elaborar problemas com números reais, inclusive em notação científica, envolvendo diferentes operações.",
  EF09MA05: "Resolver e elaborar problemas que envolvam porcentagens, com a ideia de aplicação de percentuais sucessivos e a determinação das taxas percentuais, preferencialmente com o uso de tecnologias digitais, no contexto da educação financeira.",
  EF09MA06: "Compreender as funções como relações de dependência unívoca entre duas variáveis e suas representações numérica, algébrica e gráfica.",
  EF09MA07: "Resolver problemas que envolvam a razão entre duas grandezas de espécies diferentes, como velocidade e densidade demográfica.",
  EF09MA08: "Resolver e elaborar problemas que envolvam relações de proporcionalidade direta e inversa entre duas ou mais grandezas, inclusive escalas, divisão em partes proporcionais e taxa de variação.",
  EF09MA09: "Compreender os processos de fatoração de expressões algébricas, com base em suas relações com os produtos notáveis, para resolver e elaborar problemas que possam ser representados por equações polinomiais do 2º grau.",
  EF09MA10: "Demonstrar relações simples entre os ângulos formados por retas paralelas cortadas por uma transversal.",
  EF09MA11: "Resolver problemas por meio do estabelecimento de relações entre arcos, ângulos centrais e ângulos inscritos na circunferência.",
  EF09MA12: "Reconhecer as condições necessárias e suficientes para que dois triângulos sejam semelhantes.",
  EF09MA13: "Demonstrar relações métricas do triângulo retângulo, entre elas o teorema de Pitágoras, utilizando, inclusive, a semelhança de triângulos.",
  EF09MA14: "Resolver e elaborar problemas de aplicação do teorema de Pitágoras ou das relações de proporcionalidade envolvendo retas paralelas cortadas por secantes.",
  EF09MA15: "Descrever, por escrito e por meio de um fluxograma, um algoritmo para a construção de um polígono regular cuja medida do lado é conhecida.",
  EF09MA16: "Determinar o ponto médio de um segmento de reta e a distância entre dois pontos quaisquer no plano cartesiano, sem o uso de fórmulas, inclusive em problemas de cálculo de perímetros e áreas.",
  EF09MA17: "Reconhecer vistas ortogonais de figuras espaciais e aplicar esse conhecimento para desenhar objetos em perspectiva.",
  EF09MA18: "Reconhecer e empregar unidades usadas para expressar medidas muito grandes ou muito pequenas, como distância entre planetas e capacidade de armazenamento de computadores.",
  EF09MA19: "Resolver e elaborar problemas que envolvam medidas de volumes de prismas e de cilindros retos, inclusive com uso de expressões de cálculo, em situações cotidianas.",
  EF09MA20: "Reconhecer, em experimentos aleatórios, eventos independentes e dependentes e calcular a probabilidade de sua ocorrência.",
  EF09MA21: "Analisar e identificar, em gráficos divulgados pela mídia, os elementos que podem induzir, às vezes propositadamente, erros de leitura.",
  EF09MA22: "Escolher e construir o gráfico mais adequado para apresentar um conjunto de dados, destacando aspectos como as medidas de tendência central.",
  EF09MA23: "Planejar e executar pesquisa amostral envolvendo tema da realidade social e comunicar os resultados por meio de relatório contendo avaliação de medidas de tendência central e da amplitude, tabelas e gráficos adequados.",
};

export function habilidadeText(code: string, max?: number): string {
  let t = HABILIDADES[code];
  if (!t) return code;
  if (max && t.length > max) {
    const cut = t.slice(0, max);
    const at = Math.max(cut.lastIndexOf(","), cut.lastIndexOf(" "));
    t = cut.slice(0, at > 40 ? at : max).replace(/[,;\s]+$/, "") + "…";
  }
  return `(${code}) ${t}`;
}

/** Ensino Médio – Matemática e suas Tecnologias: competências específicas (versão curta). */
export const COMPETENCIAS_EM_CURTAS: string[] = [
  "CE1 – Interpretar situações em diversos contextos.",
  "CE2 – Investigar desafios do mundo contemporâneo.",
  "CE3 – Construir modelos e resolver problemas.",
  "CE4 – Usar diferentes registros de representação.",
  "CE5 – Investigar e validar conjecturas.",
];
