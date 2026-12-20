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
  return broken ? fixLigatures(text) : text;
}
