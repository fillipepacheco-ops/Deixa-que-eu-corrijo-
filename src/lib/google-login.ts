/** "Continuar com o Google": passa pela função google-apps (mesmo cliente Google da Mentoria PAS). */
export const GOOGLE_PORTEIRO = "https://uhnslcxmvykrertwxpvk.supabase.co/functions/v1/google-apps";
export const GOOGLE_APP = "corrijo";
export const GOOGLE_COOKIE = "google_pedido";

/** Só caminhos internos (evita redirecionar para outro site). */
export const caminhoInterno = (v: string | null | undefined, padrao = "/dashboard") =>
  v && /^\/(?![\/\\])[\w\-/?=&.%]*$/.test(v) ? v : padrao;

export const GOOGLE_ERROS: Record<string, string> = {
  cancelou: "Você cancelou a entrada com o Google.",
  email: "O Google não confirmou esse e-mail. Entre com e-mail e senha.",
  falhou: "Não deu para entrar com o Google agora. Tente de novo ou use e-mail e senha.",
};
