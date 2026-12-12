"use client";

import { ArrowRight, CalendarDays, Target } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";

import { SkillIcon } from "@/components/ui/skill";
import { TdnBadge } from "@/components/ui/tdn-badge";
import type { User } from "@/lib/api";
import { daysUntil, goalStatus, type GoalRow } from "@/lib/goal-core";
import type { SkillSummary } from "@/lib/progress";
import { cn } from "@/lib/utils";

const LIST = new Intl.ListFormat("de", { type: "conjunction" });

/** Hedefe göre durum ve sınava kalan gün (P06-T07); /dashboard ve /fortschritt. */
export function GoalPanel({ user, skills, className }: { user: User; skills: SkillSummary[]; className?: string }) {
  const t = useTranslations("ziel");
  const tf = useTranslations("fertigkeiten");
  const status = goalStatus(user.target_tdn, user.target_tdn_by_skill, skills);
  const days = daysUntil(user.exam_date);
  const names = (rows: GoalRow[]) => LIST.format(rows.map((r) => tf(r.skill)));

  let headline: string;
  if (!status.hasGoal) headline = t("keinZiel");
  else if (status.below.length > 0)
    headline =
      status.commonTarget != null
        ? t("darunter", { ziel: status.commonTarget, teile: names(status.below), anzahl: status.below.length })
        : t("darunterGemischt", { teile: names(status.below), anzahl: status.below.length });
  else if (status.noData.length === status.rows.length) headline = t("keineDaten", { teile: names(status.noData) });
  else headline = t("erreicht");

  return (
    <section
      aria-labelledby="ziel-titel"
      className={cn("flex flex-col gap-4 rounded-2xl border bg-surface p-5 md:p-6", className)}
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="flex min-w-0 items-start gap-3">
          <span
            aria-hidden
            className="inline-flex size-10 shrink-0 items-center justify-center rounded-full bg-primary-subtle text-primary"
          >
            <Target className="size-5" />
          </span>
          <div className="flex min-w-0 flex-col gap-1">
            <h2 id="ziel-titel" className="text-label-m text-muted-foreground">
              {t("titel")}
            </h2>
            <p className="font-medium text-pretty">{headline}</p>
          </div>
        </div>
        <Link
          href="/profil"
          className="inline-flex items-center gap-1 rounded-lg text-sm font-medium text-primary outline-none focus-visible:ring-3 focus-visible:ring-tinte-200"
        >
          {status.hasGoal ? t("aendern") : t("festlegen")}
          <ArrowRight aria-hidden className="size-4" />
        </Link>
      </div>

      {status.hasGoal && (
        <ul className="grid gap-2 sm:grid-cols-2">
          {status.rows.map((r) => (
            <li
              key={r.skill}
              className={cn(
                "flex items-center justify-between gap-3 rounded-[10px] border px-3 py-2.5 text-sm",
                r.state === "below" && "border-warning bg-warning-subtle",
              )}
            >
              <span className="flex min-w-0 items-center gap-2">
                <SkillIcon skill={r.skill} />
                <span className="min-w-0">
                  <span className="block font-medium">{tf(r.skill)}</span>
                  <span className="block text-xs text-muted-foreground">{t("kurz", { ziel: r.target })}</span>
                </span>
              </span>
              {r.current ? (
                <TdnBadge band={r.current} />
              ) : (
                <span className="text-xs text-muted-foreground">{t("ohneDaten")}</span>
              )}
            </li>
          ))}
        </ul>
      )}

      {days != null && (
        <p className="flex items-center gap-2 border-t pt-3 text-sm">
          <CalendarDays aria-hidden className="size-4 text-muted-foreground" />
          {days > 0 ? t("tage", { tage: days }) : days === 0 ? t("heute") : t("vorbei")}
        </p>
      )}
    </section>
  );
}
