export const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export type OrgRole = "professor" | "coordenador";

/**
 * Lê uma linha "Nome; e-mail; WhatsApp" (aceita vírgula, tab ou <e-mail>). Os três são obrigatórios.
 * A palavra "coordenador(a)" na linha cadastra como coordenador.
 */
export function parseTeacherLine(line: string): { full_name: string; email: string; phone: string; role: OrgRole } | null {
  const role: OrgRole = /\bcoordenador[a]?\b/i.test(line) ? "coordenador" : "professor";
  line = line.replace(/\b(coordenador[a]?|professor[a]?)\b/gi, " ");
  const m = /([^\s<>;,]+@[^\s<>;,]+\.[^\s<>;,]+)/.exec(line);
  const email = m?.[1].toLowerCase() ?? "";
  let rest = line.replace(m?.[0] ?? "", " ");
  const p = /(\+?\(?\d[\d\s().-]{8,}\d)/.exec(rest);
  const phone = (p?.[1] ?? "").replace(/[^\d+()\s-]/g, "").trim().slice(0, 30);
  rest = rest.replace(p?.[0] ?? "", " ");
  const name = rest.replace(/[<>;,\t]+/g, " ").replace(/\s+/g, " ").trim();
  if (!EMAIL.test(email) || !name || phone.replace(/\D/g, "").length < 10) return null;
  return { full_name: name.slice(0, 120), email, phone, role };
}

