import Link from "next/link";
import { Camera, CalendarRange, Check, Clock, FileText, Gamepad2, Library, MessageCircle, ScanLine, School, ShieldCheck } from "lucide-react";
import { Logo } from "@/components/brand/Logo";
import { BrandBackground, PlanCard } from "@/components/billing/PlanCard";
import { SALES_WHATSAPP, TRIAL_DAYS, whatsappLink } from "@/lib/billing/plans";

const WHATS = whatsappLink(SALES_WHATSAPP, "Oi, Fillipe! Vi a página do Deixa que eu Corrijo e quero saber mais sobre o teste grátis.")!;
const TRY = "/assinar?plano=professor";

const STEPS = [
  { icon: FileText, title: "Monte a prova", text: "Digite, importe de PDF ou Word, ou escolha no Banco de Questões. Sai com a logo da escola." },
  { icon: ScanLine, title: "Imprima o cartão", text: "Cada aluno recebe o seu cartão-resposta com código próprio." },
  { icon: Camera, title: "Corrija pela câmera", text: "Aponte o celular: o app reconhece o aluno e mostra a nota." },
  { icon: Clock, title: "Lance a nota", text: "As notas ficam organizadas por turma e bimestre, prontas para o diário." },
];

const MORE = [
  { icon: Library, title: "7.634 questões prontas", text: "ENEM, PAS e Vestibular UnB, ITA, IME e AFA, de 2015 a 2026, por disciplina e assunto." },
  { icon: CalendarRange, title: "Planejamento no modelo da escola", text: "Você envia o modelo, escolhe os conteúdos e exporta a ficha pronta." },
  { icon: Gamepad2, title: "A prova vira jogo", text: "A mesma avaliação roda ao vivo no projetor, com os alunos pelo celular." },
];

const FAQ = [
  { q: `Como funciona o teste de ${TRIAL_DAYS} dias?`, a: "Crie a conta e comece a usar. Não pedimos cartão e nada é cobrado sozinho. No fim do teste, você decide se quer assinar." },
  { q: "O que acontece se eu não assinar?", a: "O acesso fica pausado. Suas turmas e provas continuam guardadas, caso você volte." },
  { q: "Corrige questão aberta?", a: "A câmera corrige as questões objetivas do cartão-resposta. As discursivas continuam com você." },
  { q: "Como funciona o pagamento?", a: "É uma mensalidade pela InfinitePay (Pix ou cartão). Cada pagamento confirmado libera 30 dias de uso." },
  { q: "E se eu atrasar?", a: "Você continua usando por mais 14 dias depois do vencimento. Passado esse prazo, o acesso fica pausado até o pagamento, e seus dados continuam guardados." },
  { q: "Posso cancelar?", a: "Pode. É só não renovar. Não há fidelidade nem multa." },
  { q: "Trabalho em mais de uma escola. Funciona?", a: "Sim. Cada escola tem a sua logo e as suas turmas, e você troca de escola no topo da tela." },
];

/** Desenho de um cartão sendo corrigido (dados fictícios). */
function Demo() {
  const key = ["B", "D", "A", "C", "E", "B"];
  const marks = ["B", "D", "A", "A", "E", "B"];
  return (
    <figure className="mx-auto w-full max-w-sm">
      <div className="rounded-3xl bg-white p-5 text-left shadow-2xl">
        <div className="flex items-start justify-between gap-3">
          <div>
            <p className="text-[12px] font-semibold text-muted">Cartão lido · 9º ano A</p>
            <p className="text-[18px] font-extrabold text-brand-900">Ana Souza</p>
          </div>
          <p className="rounded-2xl bg-lime px-3 py-1.5 text-[24px] font-extrabold leading-none text-brand-900">8,3</p>
        </div>
        <div className="mt-4 space-y-2" aria-hidden="true">
          {key.map((k, i) => (
            <div key={i} className="flex items-center gap-2">
              <span className="w-5 text-[13px] font-bold text-muted">{i + 1}</span>
              {["A", "B", "C", "D", "E"].map((l) => {
                const marked = marks[i] === l;
                const right = marked && k === l;
                return (
                  <span
                    key={l}
                    className={`grid h-7 w-7 place-items-center rounded-full text-[12px] font-bold ${
                      right ? "bg-brand-700 text-white" : marked ? "bg-red-600 text-white" : k === l ? "text-brand-700 ring-2 ring-brand-700" : "text-muted ring-1 ring-line"
                    }`}
                  >
                    {l}
                  </span>
                );
              })}
            </div>
          ))}
        </div>
        <p className="mt-4 text-[14px] font-semibold text-brand-900">5 acertos em 6 questões</p>
      </div>
      <figcaption className="mt-2 text-center text-[12px] text-white/75">Exemplo ilustrativo, com aluna fictícia.</figcaption>
    </figure>
  );
}

const cta = "inline-flex items-center justify-center gap-2 rounded-xl px-6 py-3.5 text-[16px] font-extrabold";

/** Página de vendas: é a tela inicial de quem não está logado e também /planos. */
export function SalesPage() {
  return (
    <BrandBackground>
      <header className="mx-auto flex max-w-6xl items-center justify-between px-5 py-5 lg:px-10">
        <span className="inline-flex rounded-2xl bg-white px-3 py-2 shadow-lg">
          <Logo height={34} />
        </span>
        <Link href="/login" className="rounded-xl bg-white/10 px-4 py-2.5 text-[14px] font-bold text-white ring-1 ring-white/20 hover:bg-white/15">
          Entrar
        </Link>
      </header>

      <section className="mx-auto grid max-w-6xl items-center gap-10 px-5 pb-14 pt-4 text-white lg:grid-cols-[1.2fr_1fr] lg:px-10">
        <div>
          <p className="text-[14px] font-semibold text-brand-100">Feito por professor, para professor</p>
          <h1 className="mt-3 text-[36px] font-extrabold leading-[1.1] tracking-tight sm:text-[52px]">
            Aponte o celular. <span className="text-lime">A prova está corrigida.</span>
          </h1>
          <p className="mt-4 max-w-xl text-[17px] leading-relaxed text-brand-100">
            Monte a prova, imprima o cartão-resposta e corrija pela câmera. As notas já ficam organizadas por turma e bimestre.
          </p>
          <div className="mt-6 flex flex-col gap-3 sm:flex-row">
            <Link href={TRY} className={`${cta} bg-lime text-brand-900 hover:brightness-105`}>
              Testar {TRIAL_DAYS} dias grátis
            </Link>
            <a href={WHATS} target="_blank" rel="noopener noreferrer" className={`${cta} bg-white/10 text-white ring-1 ring-white/30 hover:bg-white/15`}>
              <MessageCircle size={19} /> Falar com o professor Fillipe
            </a>
          </div>
          <p className="mt-3 flex items-center gap-2 text-[14px] text-brand-100">
            <Check size={16} className="text-lime" /> Sem cartão. Depois, R$ 9,90 por mês, sem fidelidade.
          </p>
        </div>
        <Demo />
      </section>

      <section className="bg-white">
        <div className="mx-auto max-w-6xl px-5 py-14 lg:px-10">
          <h2 className="text-center text-[28px] font-extrabold tracking-tight text-brand-900">Da prova ao diário, em quatro passos</h2>
          <ol className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {STEPS.map(({ icon: Icon, title, text }, i) => (
              <li key={title}>
                <Icon size={26} className="text-brand-700" />
                <p className="mt-3 text-[18px] font-extrabold text-brand-900">
                  {i + 1}. {title}
                </p>
                <p className="mt-1 text-[15px] leading-relaxed text-muted">{text}</p>
              </li>
            ))}
          </ol>

          <h2 className="mt-16 text-center text-[28px] font-extrabold tracking-tight text-brand-900">Também vem no plano Professor</h2>
          <div className="mt-8 grid gap-4 md:grid-cols-3">
            {MORE.map(({ icon: Icon, title, text }) => (
              <div key={title} className="rounded-2xl bg-brand-50 p-5">
                <Icon size={24} className="text-brand-700" />
                <p className="mt-3 text-[18px] font-extrabold text-brand-900">{title}</p>
                <p className="mt-1 text-[15px] leading-relaxed text-muted">{text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="planos" className="px-5 py-14">
        <h2 className="text-center text-[28px] font-extrabold tracking-tight text-white">Teste primeiro. Assine se gostar.</h2>
        <div className="mx-auto mt-8 grid max-w-4xl gap-6 md:grid-cols-2">
          <PlanCard id="professor" highlight />
          <PlanCard id="direcao" />
        </div>
      </section>

      <section className="bg-white">
        <div className="mx-auto max-w-3xl px-5 py-14">
          <div className="grid gap-3 text-[15px] font-semibold text-brand-900 sm:grid-cols-2">
            <p className="flex items-center gap-3">
              <School size={20} className="shrink-0 text-brand-700" /> Várias escolas, cada uma com sua logo
            </p>
            <p className="flex items-center gap-3">
              <ShieldCheck size={20} className="shrink-0 text-brand-700" /> Suas turmas e notas ficam só na sua conta
            </p>
          </div>
          <h2 className="mt-12 text-center text-[28px] font-extrabold tracking-tight text-brand-900">Dúvidas frequentes</h2>
          <div className="mt-6 space-y-3">
            {FAQ.map((f) => (
              <details key={f.q} className="rounded-2xl border border-line px-5 py-4">
                <summary className="cursor-pointer text-[16px] font-bold text-brand-900">{f.q}</summary>
                <p className="mt-2 text-[15px] leading-relaxed text-muted">{f.a}</p>
              </details>
            ))}
          </div>
          <div className="mt-10 pb-20 text-center">
            <Link href={TRY} className={`${cta} bg-brand-900 text-white hover:bg-brand-800`}>
              Testar {TRIAL_DAYS} dias grátis
            </Link>
          </div>
        </div>
      </section>

      <a
        href={WHATS}
        target="_blank"
        rel="noopener noreferrer"
        aria-label="Falar no WhatsApp"
        className="fixed bottom-[calc(1rem+env(safe-area-inset-bottom))] right-4 z-20 grid h-14 w-14 place-items-center rounded-full bg-[#128C7E] text-white shadow-xl"
      >
        <MessageCircle size={27} />
      </a>
    </BrandBackground>
  );
}
