/**
 * Conserta o texto de PDFs exportados com ligaduras quebradas (o "ti", "fi",
 * "tí" do Calibri viram "=", "J", "_", "U", "k"...). Ex.: "Matemá=ca" → "Matemática",
 * "Jxação" → "fixação", "grákco" → "gráfico", "ProgramáUco" → "Programático".
 * Só mexe no texto quando o arquivo mostra sinais claros desse defeito.
 */

const WORDS: Record<string, string> = {
  ciennfica: "científica",
  ciennficas: "científicas",
  redunveis: "redutíveis",
  estanstica: "estatística",
  estansticas: "estatísticas",
  Estanstica: "Estatística",
};

const L = "a-zà-öø-ÿ";

/** O texto tem cara de ligaduras quebradas? */
export function hasBrokenLigatures(text: string): boolean {
  const hits =
    (text.match(new RegExp(`[${L}]=[${L}]`, "gi"))?.length ?? 0) +
    (text.match(new RegExp(`[${L}]J[${L}]`, "g"))?.length ?? 0) +
    (text.match(new RegExp(`[${L}]U[${L}]`, "g"))?.length ?? 0);
  return hits >= 2;
}

export function fixLigatures(text: string): string {
  let t = text;
  // "_" e "=" entre letras: tí / ti
  t = t.replace(new RegExp(`(?<=[${L}]{2})_(?=[${L}J])`, "gi"), "tí");
  t = t.replace(new RegExp(`(?<=[${L}])=(?=[${L}J])`, "gi"), "ti");
  // "J" no meio da palavra, ou no começo antes de consoante: fi
  t = t.replace(new RegExp(`(?<=[${L}])J`, "g"), "fi");
  t = t.replace(/\bJ(?=[bcdfghjklmnpqrstvwxz])/g, "fi");
  // "U" maiúsculo no meio de palavra minúscula: ti
  t = t.replace(new RegExp(`(?<=[${L}])U(?=[${L}]|\\b)`, "g"), "ti");
  // "k" no meio de palavra (não existe em português, exceto estrangeirismos): fi
  t = t.replace(new RegExp(`(?<=[aeiouáéíóúâêôãõ${"n"}])k(?=[${L}])`, "g"), "fi");
  t = t.replace(/\b([A-Za-zÀ-ÿ]+)\b/g, (w) => WORDS[w] ?? WORDS[w.toLowerCase()] ?? w);
  return t;
}

export function cleanText(text: string, broken: boolean): string {
  return repairWords(broken ? fixLigatures(text) : text);
}

/**
 * Outros PDFs trocam a ligadura por letras comuns ("p" no lugar de "fi", ">" no lugar de "ti":
 * "depnição", "Grápco", "Matemá>ca"). Como "p" é uma letra normal, só corrige quando a troca
 * forma uma palavra conhecida do vocabulário escolar.
 */
const FI = ["defini", "gráfic", "grafic", "classific", "simplific", "verific", "identific", "científic", "cientific", "financ", "infinit", "finit", "afim", "afins", "coeficient", "fixa", "fixe", "fixo", "desafi", "figur", "específic", "especific", "signific", "modific", "unific", "justific", "configur", "final", "finaliz", "filtr", "físic", "fisic", "magnific", "planific", "quantific", "retific", "suficient", "eficient", "deficient", "fichamento", "ficha", "filosof", "ofici", "benefíci", "benefici", "superfíci", "superfici", "artifíci", "dificuldad", "difícil", "dificil", "firm", "fiscal", "perfil", "reflexi"];
const TI = ["matemátic", "matematic", "estatístic", "estatistic", "prátic", "pratic", "didátic", "didatic", "crític", "critic", "particip", "diagnóstic", "diagnostic", "aritmétic", "aritmetic", "atividad", "objetiv", "relativ", "positiv", "negativ", "partir", "utiliz", "multipl", "múltipl", "ótim", "otim", "contínu", "continu", "quantitativ", "qualitativ", "sistemátic", "sistematic", "temátic", "tematic", "cotidian", "ti", "tic", "notaç", "potênci", "potenci", "propriedad", "inteir", "retângul", "retangul", "triângul", "triangul", "ângul", "angul", "prático", "artig", "construtiv", "investig", "competiç", "tipo", "tipos", "tir", "estimativ", "estim", "otimizaç"];
const STRONG_TI = TI.filter((t) => t.length >= 5);

function fixWord(w: string): string {
  if (!/[p>]/.test(w)) return w;
  const low = w.toLowerCase();
  // ">" entre letras = "ti"
  if (/[a-zà-ÿ]>[a-zà-ÿ]/i.test(w)) {
    const c = w.replace(/(?<=[a-zà-ÿ])>(?=[a-zà-ÿ])/gi, "ti");
    if (STRONG_TI.some((t) => c.toLowerCase().includes(t))) return fixWord(c);
  }
  // "p" no lugar de "fi"
  for (let i = 0; i < low.length; i++) {
    if (low[i] !== "p") continue;
    const cand = low.slice(0, i) + "fi" + low.slice(i + 1);
    const hit = FI.find((stem) => {
      const at = cand.indexOf(stem);
      return at >= 0 && at <= i && at + stem.length >= i + 2;
    });
    if (hit) {
      const fixed = w.slice(0, i) + (w[i] === "P" ? "Fi" : "fi") + w.slice(i + 1);
      return fixWord(fixed);
    }
  }
  return w;
}

/** Conserta palavras com ligadura trocada usando o vocabulário escolar. Seguro para qualquer texto. */
export function repairWords(text: string): string {
  return text.replace(/[A-Za-zÀ-ÿ>]+/g, (w) => fixWord(w));
}
