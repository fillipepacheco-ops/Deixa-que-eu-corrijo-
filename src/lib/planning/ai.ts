/**
 * IA (Vercel AI Gateway) para escrever as partes pedagógicas do planejamento
 * e para ler planejamentos anuais em formatos que o leitor automático não entende.
 * Se a IA não estiver disponível, o app segue com as regras de content.ts.
 */
import { headers } from "next/headers";
import type { AnnualLesson, PlanContent } from "./types";

const MODEL = "anthropic/claude-haiku-5.5";

async function token(): Promise<string | null> {
  if (process.env.AI_GATEWAY_API_KEY) return process.env.AI_GATEWAY_API_KEY;
  if (process.env.VERCEL_OIDC_TOKEN) return process.env.VERCEL_OIDC_TOKEN;
  try {
    return (await headers()).get("x-vercel-oidc-token");
  } catch {
    return null;
  }
}

async function askJson<T>(system: string, user: string, maxTokens = 2000): Promise<T | null> {
  const key = await token();
  if (!key) return null;
  try {
    const res = await fetch("https://ai-gateway.vercel.sh/v1/chat/completions", {
      method: "POST",
      headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        model: MODEL,
        max_tokens: maxTokens,
        temperature: 0.4,
        messages: [
          { role: "system", content: system },
          { role: "user", content: user },
        ],
      }),
      signal: AbortSignal.timeout(45000),
    });
    if (!res.ok) {
      console.error("IA planejamento:", res.status, (await res.text()).slice(0, 300));
      return null;
    }
    const data = await res.json();
    const text: string = data?.choices?.[0]?.message?.content ?? "";
    const json = text.slice(text.indexOf("{"), text.lastIndexOf("}") + 1);
    return JSON.parse(json) as T;
  } catch (e) {
    console.error("IA planejamento:", e);
    return null;
  }
}

const SYSTEM_PLAN = `Você é coordenador(a) pedagógico(a) experiente no Brasil e escreve planejamentos de aula
alinhados à BNCC, em português do Brasil, de forma objetiva e realista para a sala de aula.
Responda SOMENTE com um objeto JSON válido, sem comentários.`;

type AiPart = Pick<PlanContent, "competencias" | "objetivos" | "recursos" | "avaliacao" | "fixacao" | "criterios" | "tarefa" | "mensagem"> & {
  tema?: string;
  objeto?: string;
  habilidades?: string[];
};

/**
 * Reescreve as partes pedagógicas de cada planejamento. `options` = caixinhas
 * que o modelo da escola tem (recursos/instrumentos) — a IA só escolhe entre elas.
 */
export async function improveWithAI(
  items: { lessons: AnnualLesson[]; draft: PlanContent }[],
  options: { recursos: string[]; avaliacao: string[] },
  limits: { objetivos: number; criterios: number; competencias: number },
  fillGaps = false,
): Promise<PlanContent[] | null> {
  if (!items.length) return [];
  const payload = items.map((it, i) => ({
    n: i + 1,
    data: it.draft.data,
    disciplina: it.draft.disciplina,
    serie: it.draft.serie,
    tema: it.draft.tema,
    objeto_de_conhecimento: it.draft.objeto,
    habilidades_bncc: it.draft.habilidades,
    paginas: it.draft.paginas,
    tipo_de_aula: it.lessons.map((l) => l.kind).join(", ") || "Conteúdo",
    varias_aulas: it.lessons.length > 1 ? `ficha única para ${it.lessons.length} dias de aula` : undefined,
  }));
  const periodo = items.some((it) => it.lessons.length > 1);
  const bare = (h: string[]) => !h.length || h.every((x) => !/\s/.test(x.trim()));
  const user = `Para cada aula abaixo, escreva o planejamento.
Regras:
- "competencias": até ${limits.competencias} competências específicas da BNCC da área (curtas, até 45 caracteres, ex.: "CE2 – Raciocínio lógico e argumentação.").
- "objetivos": exatamente ${limits.objetivos} objetivos curtos (até 90 caracteres), começando com verbo no infinitivo.
- "recursos": escolha só entre ${JSON.stringify(options.recursos)}.
- "avaliacao": escolha só entre ${JSON.stringify(options.avaliacao)}.
- "fixacao": 1 frase (até 160 caracteres) dizendo como o conteúdo será consolidado.
- "criterios": ${limits.criterios} critérios curtos (até 45 caracteres).
- "tarefa": 1 frase (até 160 caracteres), citando as páginas/capítulo se houver.
- "mensagem": recado curto aos pais/alunos (até 180 caracteres) sobre o que foi trabalhado e a tarefa.
${periodo ? `- Quando "varias_aulas" existir, a ficha cobre o período todo: escreva também "tema" (resumo do período, até 110 caracteres) e "objeto" (o que será trabalhado no período, até 380 caracteres), e os objetivos devem cobrir o período.` : ""}
- "habilidades": se "habilidades_bncc" vier vazio ou só com códigos, escreva até 3 habilidades da BNCC da etapa certa (Fundamental: "EF09MA06"; Ensino Médio: "EM13MAT302"), no formato "(CÓDIGO) texto oficial resumido" (até 140 caracteres cada). Se já vierem com texto, repita como estão.
${fillGaps ? `- Se "tema" ou "objeto_de_conhecimento" estiverem vazios ou muito curtos, escreva também "tema" e "objeto" (até 220 caracteres). Se não houver habilidades, sugira "habilidades" no formato "(CÓDIGO) texto oficial".` : ""}
Responda: {"aulas":[{"n":1,"competencias":[],"objetivos":[],"recursos":[],"avaliacao":[],"fixacao":"","criterios":[],"tarefa":"","mensagem":""${fillGaps || periodo ? ',"tema":"","objeto":""' : ""},"habilidades":[]}]}

Aulas:
${JSON.stringify(payload, null, 1)}`;
  const out = await askJson<{ aulas: (AiPart & { n: number })[] }>(SYSTEM_PLAN, user, 1200 + items.length * 700);
  if (!out?.aulas?.length) return null;
  const okList = (v: unknown, max: number) =>
    Array.isArray(v) ? v.filter((x): x is string => typeof x === "string" && x.trim().length > 0).slice(0, max) : null;
  const okText = (v: unknown) => (typeof v === "string" && v.trim() ? v.trim() : null);
  const pick = (v: unknown, allowed: string[]) => (Array.isArray(v) ? v.filter((x) => typeof x === "string" && allowed.includes(x)) : null);

  return items.map((it, i) => {
    const a = out.aulas.find((x) => x.n === i + 1) ?? out.aulas[i];
    if (!a) return it.draft;
    const d = it.draft;
    return {
      ...d,
      competencias: okList(a.competencias, limits.competencias) ?? d.competencias,
      objetivos: okList(a.objetivos, limits.objetivos) ?? d.objetivos,
      recursos: pick(a.recursos, options.recursos)?.length ? pick(a.recursos, options.recursos)! : d.recursos,
      avaliacao: pick(a.avaliacao, options.avaliacao)?.length ? pick(a.avaliacao, options.avaliacao)! : d.avaliacao,
      fixacao: okText(a.fixacao) ?? d.fixacao,
      criterios: okList(a.criterios, limits.criterios) ?? d.criterios,
      tarefa: okText(a.tarefa) ?? d.tarefa,
      mensagem: okText(a.mensagem) ?? d.mensagem,
      tema: (it.lessons.length > 1 || (fillGaps && !d.tema.trim())) ? (okText(a.tema) ?? d.tema) : d.tema,
      objeto: (it.lessons.length > 1 || (fillGaps && d.objeto.trim().length < 15)) ? (okText(a.objeto) ?? d.objeto) : d.objeto,
      habilidades: bare(d.habilidades) ? (okList(a.habilidades, 3) ?? d.habilidades) : d.habilidades,
    };
  });
}

/** Lê um planejamento anual em formato livre (texto do PDF/Word). */
export async function annualWithAI(text: string, year: number): Promise<AnnualLesson[] | null> {
  const user = `Abaixo está o texto de um planejamento anual de um professor (ano ${year}).
Extraia CADA dia de aula com conteúdo (ignore feriados, recessos e semanas de prova sem conteúdo).
Responda: {"aulas":[{"date":"AAAA-MM-DD","bimestre":1,"kind":"Conteúdo|Exercícios e correção|Revisão","aulas":[{"titulo":"","descricao":""}],"bncc":["EF09MA01"],"ref":"Cap. 1"}]}
Se o planejamento não tiver datas por dia, distribua os conteúdos pelas semanas indicadas usando a segunda-feira de cada semana.

Texto:
${text.slice(0, 60000)}`;
  const out = await askJson<{ aulas: AnnualLesson[] }>(
    "Você extrai dados de documentos escolares brasileiros. Responda SOMENTE com JSON válido.",
    user,
    16000,
  );
  if (!out?.aulas?.length) return null;
  return out.aulas
    .filter((l) => /^\d{4}-\d{2}-\d{2}$/.test(l.date) && Array.isArray(l.aulas))
    .map((l) => ({
      date: l.date,
      bimestre: Number(l.bimestre) || null,
      kind: String(l.kind ?? "Conteúdo"),
      aulas: l.aulas.map((a) => ({ titulo: String(a.titulo ?? ""), descricao: String(a.descricao ?? "") })),
      bncc: Array.isArray(l.bncc) ? l.bncc.map(String) : [],
      ref: String(l.ref ?? ""),
    }));
}
