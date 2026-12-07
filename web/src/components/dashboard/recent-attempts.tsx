"use client";

import Link from "next/link";
import { useFormatter, useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useRecentAttempts } from "@/lib/tasks";

/** Panelde "Zuletzt geübt": son 5 gönderilen deneme (P02-T09). */
export function RecentAttempts() {
  const t = useTranslations("dashboard.zuletzt");
  const tf = useTranslations("fertigkeiten");
  const format = useFormatter();
  const { data, isPending } = useRecentAttempts(5);

  return (
    <Card>
      <CardHeader>
        <CardTitle>{t("titel")}</CardTitle>
      </CardHeader>
      <CardContent>
        {isPending ? (
          <Loading />
        ) : !data?.items.length ? (
          <p className="text-sm text-muted-foreground">{t("leer")}</p>
        ) : (
          <ul className="flex flex-col divide-y">
            {data.items.map((a) => (
              <li key={a.id}>
                <Link
                  href={`/aufgabe/${a.task_id}`}
                  className="flex items-center gap-3 py-2.5 text-sm outline-none hover:underline focus-visible:ring-3 focus-visible:ring-ring/50"
                >
                  <span className="flex-1">
                    <span className="font-medium">{a.task_title}</span>
                    <span className="block text-xs text-muted-foreground">
                      {tf(a.skill)} · {a.task_type} · {a.level}
                      {a.submitted_at &&
                        ` · ${format.relativeTime(new Date(a.submitted_at), new Date())}`}
                    </span>
                  </span>
                  <span className="font-medium whitespace-nowrap">
                    {a.max_score > 0 ? t("punkte", { raw: a.raw_score ?? 0, max: a.max_score }) : t("ohnePunkte")}
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
