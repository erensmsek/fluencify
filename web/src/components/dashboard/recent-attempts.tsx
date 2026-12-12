"use client";

import Link from "next/link";
import { useFormatter, useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { ScoreBar, SkillIcon } from "@/components/ui/skill";
import { useRecentAttempts } from "@/lib/tasks";

/** Panelde "Zuletzt geübt": son 5 gönderilen deneme (P02-T09; Figma 25:84). */
export function RecentAttempts() {
  const t = useTranslations("dashboard.zuletzt");
  const tf = useTranslations("fertigkeiten");
  const format = useFormatter();
  const { data, isPending, isError } = useRecentAttempts(5);

  return (
    <section className="overflow-hidden rounded-2xl border bg-surface">
      <h2 className="px-6 pt-5 pb-3 font-heading text-xl font-semibold tracking-[-0.3px]">{t("titel")}</h2>
      {isPending ? (
        <Loading />
      ) : isError ? (
        <p role="alert" className="px-6 pb-6 text-sm text-muted-foreground">
          {t("fehler")}
        </p>
      ) : !data?.items.length ? (
        <p className="px-6 pb-6 text-sm text-muted-foreground">{t("leer")}</p>
      ) : (
        <ul className="flex flex-col">
          {data.items.map((a) => (
            <li key={a.id} className="border-t first:border-t-0">
              <Link
                href={`/aufgabe/${a.task_id}`}
                className="flex items-center gap-3.5 px-6 py-3.5 outline-none hover:bg-subtle/60 focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:ring-inset"
              >
                <SkillIcon skill={a.skill} />
                <span className="flex min-w-0 flex-1 flex-col gap-0.5">
                  <span className="truncate text-[15px] font-medium">{a.task_title}</span>
                  <span className="truncate text-[13px] text-muted-foreground">
                    {tf(a.skill)} · {a.task_type} · {a.level}
                    {a.submitted_at && ` · ${format.relativeTime(new Date(a.submitted_at), new Date())}`}
                  </span>
                </span>
                {a.max_score > 0 ? (
                  <span className="flex shrink-0 flex-col items-end gap-1.5">
                    <span className="text-sm font-semibold whitespace-nowrap">
                      {t("punkte", { raw: a.raw_score ?? 0, max: a.max_score })}
                    </span>
                    <ScoreBar skill={a.skill} ratio={(a.raw_score ?? 0) / a.max_score} className="w-[72px]" />
                  </span>
                ) : (
                  <span className="shrink-0 text-sm whitespace-nowrap text-muted-foreground">{t("ohnePunkte")}</span>
                )}
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
