"use client";

import { Minus, TrendingDown, TrendingUp } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";

import { KiTag } from "@/components/ui/ki-tag";
import { SkillIcon } from "@/components/ui/skill";
import { TdnBadge } from "@/components/ui/tdn-badge";
import { MAIN_SKILLS, trendDirection } from "@/lib/progress-core";
import type { SkillSummary } from "@/lib/progress";
import { cn } from "@/lib/utils";

const KI_SKILLS = new Set(["schreiben", "sprechen"]);

/** Beceri kartları (P06-T06): son 30 günün tahmini 0–20 puanı, TDN, eğilim; her kart bir bağlantı. */
export function SkillCards({
  skills,
  href,
  compact = false,
}: {
  skills: SkillSummary[];
  href: (skill: string) => string;
  /** Übersicht için kısa kart: puan, TDN ve eğilim oku (ayrıntı /fortschritt'te). */
  compact?: boolean;
}) {
  const bySkill = new Map(skills.map((s) => [s.skill, s]));
  return (
    <ul className={cn("grid gap-3 lg:grid-cols-4", compact ? "grid-cols-2" : "sm:grid-cols-2")}>
      {MAIN_SKILLS.map((name) => (
        <li key={name}>
          <SkillCard skill={bySkill.get(name) ?? empty(name)} href={href(name)} compact={compact} />
        </li>
      ))}
    </ul>
  );
}

function empty(skill: string): SkillSummary {
  return {
    skill,
    count: 0,
    avg_ratio: null,
    avg_ki_score: null,
    scaled: null,
    tdn: null,
    trend: null,
    last_at: null,
  };
}

function SkillCard({ skill: s, href, compact }: { skill: SkillSummary; href: string; compact: boolean }) {
  const t = useTranslations("fortschritt.fertigkeit");
  const tf = useTranslations("fertigkeiten");
  const dir = trendDirection(s.trend);
  const TrendIcon = dir === "up" ? TrendingUp : dir === "down" ? TrendingDown : Minus;
  return (
    <Link
      href={href}
      className="flex h-full flex-col gap-3 rounded-2xl border bg-surface p-4 transition-colors hover:border-primary focus-visible:outline-2 focus-visible:outline-ring"
    >
      <div className="flex items-center gap-2.5">
        <SkillIcon skill={s.skill} />
        <span className="font-semibold">{tf(s.skill)}</span>
      </div>
      {s.count === 0 || s.scaled === null ? (
        <p className="text-sm text-muted-foreground">{t("keineDaten")}</p>
      ) : (
        <>
          <div className="flex flex-wrap items-end gap-x-3 gap-y-2">
            <span className="font-heading text-3xl font-bold tabular-nums">
              {s.scaled}
              <span className="text-base text-muted-foreground"> / 20</span>
            </span>
            {s.tdn && <TdnBadge band={s.tdn} />}
          </div>
          <p className={cn("text-sm text-muted-foreground", compact && "hidden")}>
            {KI_SKILLS.has(s.skill) && s.avg_ki_score !== null
              ? t("kiSchnitt", {
                  n: s.avg_ki_score.toLocaleString("de-DE"),
                  count: s.count,
                })
              : t("richtig", {
                  p: Math.round((s.avg_ratio ?? 0) * 100),
                  count: s.count,
                })}
          </p>
          {dir && (
            <p
              className={cn(
                "inline-flex items-center gap-1.5 text-sm font-medium",
                dir === "up" && "text-success",
                dir === "down" && "text-error",
              )}
            >
              <TrendIcon aria-hidden className="size-4" />
              <span className={cn(compact && "sr-only")}>
                {t(`trend.${dir}`, {
                  n: Math.abs(s.trend ?? 0).toLocaleString("de-DE"),
                })}
              </span>
            </p>
          )}
          {KI_SKILLS.has(s.skill) && <KiTag label={t("ki")} />}
        </>
      )}
    </Link>
  );
}
