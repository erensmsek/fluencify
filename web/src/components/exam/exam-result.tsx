"use client";

import Link from "next/link";
import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { buttonVariants } from "@/components/ui/button";
import { useExamResult } from "@/lib/exams";

/** Sınav sonucu (P06-T02 sade görünüm; tahmini puan, TDN ve çözümler P06-T04'te). */
export function ExamResultView({ sessionId }: { sessionId: string }) {
  const t = useTranslations("pruefung.ergebnis");
  const result = useExamResult(sessionId, true);
  if (result.isPending) return <Loading />;
  if (result.isError) return <StatusPanel title={t("fehler")} />;
  const r = result.data;
  return (
    <div className="flex flex-col gap-6 pt-8">
      <section className="flex flex-col gap-2 rounded-2xl border-[1.5px] border-tinte-200 bg-surface px-5 py-5 md:px-7">
        <h1 className="text-h2">{t("titel", { titel: r.title })}</h1>
        <p className="font-heading text-2xl font-bold">
          {t("punkte", { raw: r.raw_score, max: r.max_score })}
        </p>
      </section>
      <table className="w-full overflow-hidden rounded-2xl border bg-surface text-sm">
        <thead className="bg-subtle text-left">
          <tr>
            <th className="px-4 py-2 font-medium">{t("aufgabe")}</th>
            <th className="px-4 py-2 text-right font-medium">
              {t("punkteSpalte")}
            </th>
          </tr>
        </thead>
        <tbody>
          {r.tasks.map((x) => (
            <tr key={x.index} className="border-t">
              <td className="px-4 py-2">
                <span className="text-muted-foreground">{x.task_type}</span> ·{" "}
                {x.title}
              </td>
              <td className="px-4 py-2 text-right tabular-nums">
                {x.raw_score} / {x.max_score}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <Link
        href="/pruefung"
        className={buttonVariants({
          variant: "outline",
          className: "self-start",
        })}
      >
        {t("zurUebersicht")}
      </Link>
    </div>
  );
}
