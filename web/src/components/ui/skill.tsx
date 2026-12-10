import { BookOpen, Headphones, Mic, PenLine, type LucideIcon } from "lucide-react";

import type { Skill } from "@/lib/tasks";
import { cn } from "@/lib/utils";

/**
 * Beceri renkleri ve ikonları (Figma 04 · Renk › skill/*, 05 · Bileşenler › Skill Chip).
 * Kural: renk her zaman ikon ve isimle birlikte kullanılır, tek başına anlam taşımaz.
 * Wortschatz (Tinte) ve Grammatik (Graphit) ikon yerine baş harfle gösterilir (Figma 25:100, 25:110).
 */
export const SKILL_STYLE: Record<
  Skill,
  { icon?: LucideIcon; letter?: string; text: string; bg: string; border: string; bar: string }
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
  wortschatz: { letter: "W", text: "text-primary", bg: "bg-primary-subtle", border: "border-primary", bar: "bg-primary" },
  grammatik: {
    letter: "G",
    text: "text-graphit-700",
    bg: "bg-subtle",
    border: "border-graphit-700",
    bar: "bg-graphit-700",
  },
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

/** Beceri kutusu (Figma 25:88): 36 px, köşe 10, açık beceri renginde ikon ya da baş harf. */
export function SkillIcon({ skill, className }: { skill: string; className?: string }) {
  const s = skillStyle(skill);
  const Icon = s.icon;
  return (
    <span
      aria-hidden
      className={cn("inline-flex size-9 shrink-0 items-center justify-center rounded-[10px]", s.bg, s.text, className)}
    >
      {Icon ? <Icon className="size-[18px]" /> : <span className="font-heading text-[15px] font-bold">{s.letter}</span>}
    </span>
  );
}

/** İnce puan çubuğu (Figma 25:97): beceri renginde dolgu. */
export function ScoreBar({ skill, ratio, className }: { skill: string; ratio: number; className?: string }) {
  return (
    <span aria-hidden className={cn("block h-[5px] overflow-hidden rounded-[3px] bg-subtle", className)}>
      <span
        className={cn("block h-full rounded-[3px]", skillStyle(skill).bar)}
        style={{ width: `${Math.max(0, Math.min(1, ratio)) * 100}%` }}
      />
    </span>
  );
}
