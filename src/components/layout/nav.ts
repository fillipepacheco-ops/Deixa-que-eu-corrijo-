import {
  BarChart3,
  Building2,
  CalendarRange,
  ClipboardCheck,
  ClipboardList,
  FileText,
  Gamepad2,
  GraduationCap,
  LayoutDashboard,
  Layers,
  Library,
  ScanLine,
  School,
  Settings,
  Users,
  type LucideIcon,
} from "lucide-react";

export interface NavItem {
  href: string;
  label: string;
  icon: LucideIcon;
  /** false = ainda não implementado: aparece identificado como "em breve", sem link. */
  ready: boolean;
  mobile?: boolean; // aparece na barra inferior do celular
}

/** Menu principal (item 36 da especificação). */
export const NAV: NavItem[] = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard, ready: true, mobile: true },
  { href: "/avaliacoes", label: "Avaliações", icon: FileText, ready: true, mobile: true },
  { href: "/banco-de-questoes", label: "Banco de Questões", icon: Library, ready: true },
  { href: "/escolas", label: "Escolas", icon: School, ready: true },
  { href: "/turmas", label: "Turmas", icon: GraduationCap, ready: true, mobile: true },
  { href: "/alunos", label: "Alunos", icon: Users, ready: true },
  { href: "/correcao", label: "Correção", icon: ScanLine, ready: true, mobile: true },
  { href: "/resultados", label: "Resultados", icon: BarChart3, ready: true, mobile: true },
  { href: "/jogos", label: "Modo game", icon: Gamepad2, ready: true },
  { href: "/prova-multi", label: "Prova Multi", icon: Layers, ready: true },
  { href: "/atividades", label: "Controle de atividades", icon: ClipboardCheck, ready: true },
  { href: "/conselho", label: "Conselho de Classe", icon: ClipboardList, ready: true },
  { href: "/organizacao", label: "Organização", icon: Building2, ready: true },
  { href: "/planejamento", label: "Planejamento", icon: CalendarRange, ready: false },
  { href: "/configuracoes", label: "Configurações", icon: Settings, ready: false },
];
