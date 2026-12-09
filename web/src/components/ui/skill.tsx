import { BookOpen, Headphones, Mic, PenLine, type LucideIcon } from "lucide-react";

import type { Skill } from "@/lib/tasks";
import { cn } from "@/lib/utils";

/**
 * Beceri renkleri ve ikonları (Figma 04 · Renk › skill/*, 05 · Bileşenler › Skill Chip).
 * Kural: renk her zaman ikon ve isimle birlikte kullanılır, tek başına anlam taşımaz.
 * Wortschatz ve Grammatik'in Figma'da kendi rengi yok; Tinte (action/primary) kullanılır.
 */
export const SKILL_STYLE: Record<
  Skill,
  { icon?: LucideIcon; text: string; bg: string; border: string; bar: string }
> = {
  lesen: { icon: BookOpen, text: "text-lesen", bg: "bg-lesen-subtle", border: "border-lesen", bar: "bg-lesen" },
  hoeren: { icon: Headphones, text: "text-hoeren", bg: "bg-hoeren-subtle", border: "border-hoeren", bar: "bg-hoeren" },
  schreiben: {
    icon: PenLine,
    text: "text-schreiben",
    bg: "bg-schreiben-subtle",
    border: "border-schreiben",
    bar: "bg-schreiben",
  },
  sprechen: { icon: Mic, text: "text-sprechen", bg: "bg-sprechen-subtle", border: "border-sprechen", bar: "bg-sprechen" },
  wortschatz: { text: "text-primary", bg: "bg-primary-subtle", border: "border-primary", bar: "bg-primary" },
  grammatik: { text: "text-primary", bg: "bg-primary-subtle", border: "border-primary", bar: "bg-primary" },
};

export function skillStyle(skill: string | null | undefined) {
  return SKILL_STYLE[(skill ?? "") as Skill] ?? SKILL_STYLE.grammatik;
}

/** Beceri çipi: ikon + isim, beceri renginin açık tonu üzerinde. */
export function SkillChip({ skill, label, className }: { skill: Skill; label: string; className?: string }) {
  const s = SKILL_STYLE[skill];
  const Icon = s.icon;
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full py-1.5 pr-3 pl-2.5 text-label-s",
        s.bg,
        s.text,
        !Icon && "pl-3",
        className,
      )}
    >
      {Icon && <Icon aria-hidden className="size-4" />}
      {label}
    </span>
  );
}

/** Görev tipi rozeti (ör. LES-1): beceri renginde, köşeli. */
export function TaskTypeBadge({ skill, code, className }: { skill: string; code: string; className?: string }) {
  const s = skillStyle(skill);
  return (
    <span className={cn("inline-flex items-center rounded-md px-2 py-0.5 text-xs leading-[18px] font-semibold", s.bg, s.text, className)}>
      {code}
    </span>
  );
}
