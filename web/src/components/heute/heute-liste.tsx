"use client";

import { ArrowRight, CheckCircle2, ClipboardCheck, Flame } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";

import { useCardsSummary } from "@/app/(app)/karteikarten/_lib/api";
import { buttonVariants } from "@/components/ui/button";
import { SkillIcon } from "@/components/ui/skill";
import { useCurrentUser } from "@/lib/auth";
import { useProgress } from "@/lib/progress";
import { cn } from "@/lib/utils";

import { buildHeute, type HeuteItem } from "./heute-core";

/**
 * "Heute für Sie" (P20 vitrini): /dashboard'da basit kurallarla en fazla 3 öneri.
 * Tek ana eylem kuralı (P20-T01): ilk açık öğenin "Starten" butonu Primary, diğerleri Secondary.
 */
export function HeuteListe() {
  const t = useTranslations("heute");
  const { data: user } = useCurrentUser();
  const cards = useCardsSummary();
  const progress = useProgress(30);

  if (cards.isPending || progress.isPending) return null;
  const items = buildHeute({
    cards: cards.data,
    progress: progress.data,
    examDate: user?.exam_date ?? null,
  });
  if (items.length === 0) {
    if (cards.isError && progress.isError) {
      return (
        <p role="alert" className="rounded-2xl border border-dashed px-6 py-5 text-muted-foreground">
          {t("fehler")}
        </p>
      );
    }
    return null;
  }
  const firstOpen = items.findIndex((i) => !i.done);
  const streakDays = cards.data?.streak_days ?? 0;

  return (
    <section aria-labelledby="heute" className="flex flex-col gap-3">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 id="heute" className="text-h3">
          {t("titel")}
        </h2>
        {streakDays > 0 && (
          <span className="inline-flex items-center gap-1 rounded-full bg-marker-subtle px-3 py-1 text-sm font-medium">
            <Flame aria-hidden className="size-4" />
            {t("serie", { count: streakDays })}
          </span>
        )}
      </div>
      <ol className="flex flex-col gap-3">
        {items.map((item, i) => (
          <HeuteEintrag key={item.kind} item={item} index={i + 1} primary={i === firstOpen} />
        ))}
      </ol>
    </section>
  );
}

function HeuteEintrag({ item, index, primary }: { item: HeuteItem; index: number; primary: boolean }) {
  const t = useTranslations("heute");
  const tf = useTranslations("fertigkeiten");
  const values = { ...item.values };
  if (typeof values.fertigkeit === "string") values.fertigkeit = tf(values.fertigkeit);

  return (
    <li
      className={cn(
        "flex flex-col gap-3 rounded-2xl border bg-surface p-4 sm:flex-row sm:items-center sm:gap-4 md:px-5",
        item.done && "bg-subtle",
      )}
    >
      <div className="flex min-w-0 flex-1 items-start gap-3">
        <span aria-hidden className="mt-0.5 w-5 shrink-0 text-right font-heading text-lg font-bold text-muted-foreground">
          {index}.
        </span>
        {item.kind === "simulation" ? (
          <span aria-hidden className="inline-flex size-9 shrink-0 items-center justify-center rounded-[10px] bg-marker-subtle">
            <ClipboardCheck className="size-[18px]" />
          </span>
        ) : (
          <SkillIcon skill={item.skill} className="shrink-0" />
        )}
        <div className="flex min-w-0 flex-col gap-0.5">
          <p className={cn("font-semibold", item.done && "text-muted-foreground")}>
            {t(`eintrag.${item.kind}.titel`, values)}
          </p>
          <p className="text-sm text-muted-foreground">{t(`eintrag.${item.kind}.grund`, values)}</p>
        </div>
      </div>
      <div className="flex items-center justify-end gap-3 pl-8 sm:pl-0">
        {item.done ? (
          <span className="inline-flex items-center gap-1 text-sm font-medium text-primary">
            <CheckCircle2 aria-hidden className="size-4" />
            {t("erledigt")}
          </span>
        ) : (
          <>
            <span className="text-sm whitespace-nowrap text-muted-foreground">{t("minuten", { min: item.minutes })}</span>
            <Link href={item.href} className={buttonVariants({ variant: primary ? "default" : "secondary" })}>
              {t("starten")}
              <ArrowRight data-icon="inline-end" />
            </Link>
          </>
        )}
      </div>
    </li>
  );
}
