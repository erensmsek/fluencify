"use client";

import { Clock, ListOrdered, Play } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { PapierStartRules } from "@/components/exam/papier-exam-shell";
import { PapierVersionHint } from "@/components/exam/papier-version-hint";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api";
import { minutes } from "@/lib/exam-core";
import { useCurrentUser } from "@/lib/auth";
import { useExamSets, useStartExam, type ExamSet } from "@/lib/exams";

/**
 * Sınav simülasyonu başlangıcı (P06-T03): bölüm tanıtımı, toplam süre, kurallar, görev sırası
 * ve "Simulation starten". `?speed=10` yalnızca DEMO_MODE'da çalışır (sunucu denetler).
 */
export function ExamStart() {
  const t = useTranslations("pruefung.start");
  const sets = useExamSets();
  const examFormat = useCurrentUser().data?.exam_format; // P16-T02: yalnızca seçilen sürümün setleri
  const speed = Number(useSearchParams().get("speed") ?? "1") || 1;

  if (sets.isPending) return <Loading />;
  if (sets.isError) return <StatusPanel title={t("ladefehler")} />;
  const visible = sets.data.filter((es) => !examFormat || es.exam_format === examFormat);
  return (
    <div className="flex flex-col gap-6">
      <PageTitle title={t("titel")} subtitle={t("beschreibung")} />
      <PapierVersionHint />
      {visible.length === 0 ? (
        <StatusPanel title={t("keine")} />
      ) : (
        visible.map((es) => (
          <ExamSetCard key={es.id} set={es} speed={speed} />
        ))
      )}
    </div>
  );
}

function ExamSetCard({ set: es, speed }: { set: ExamSet; speed: number }) {
  const t = useTranslations("pruefung.start");
  const router = useRouter();
  const start = useStartExam();
  const papier = es.exam_format === "papier"; // P16-T04: bölüm süresi, görev süresi yok
  const err =
    start.error instanceof ApiError
      ? start.error.code
      : start.error
        ? "x"
        : null;
  return (
    <section className="flex flex-col gap-4 rounded-2xl border bg-surface p-5 md:p-7">
      <div className="flex flex-col gap-1">
        <h2 className="text-h3">{es.title}</h2>
        <p className="inline-flex flex-wrap gap-x-4 gap-y-1 text-sm text-muted-foreground">
          <span className="inline-flex items-center gap-1.5">
            <Clock aria-hidden className="size-4" />
            {t("dauer", { min: minutes(es.total_seconds) })}
          </span>
          <span className="inline-flex items-center gap-1.5">
            <ListOrdered aria-hidden className="size-4" />
            {t("aufgaben", { n: es.tasks.length })}
          </span>
        </p>
      </div>
      {papier ? (
        <PapierStartRules />
      ) : (
        <ul className="flex list-disc flex-col gap-1 pl-5 text-sm">
          <li>{t("regelReihenfolge")}</li>
          <li>{t("regelZeit")}</li>
          <li>{t("regelZurueck")}</li>
          <li>{t("regelPause")}</li>
        </ul>
      )}
      <ol className="grid gap-1 text-sm sm:grid-cols-2">
        {es.tasks.map((x, i) => (
          <li
            key={x.task_id}
            className="flex justify-between gap-3 rounded-lg bg-subtle px-3 py-1.5"
          >
            <span>
              {i + 1}. {x.title}
            </span>
            {!papier && (
              <span className="text-muted-foreground tabular-nums">
                {t("minuten", { min: minutes(x.seconds) })}
              </span>
            )}
          </li>
        ))}
      </ol>
      {err && (
        <p className="text-sm text-error">
          {t(err === "SPEED_NOT_ALLOWED" ? "tempoFehler" : "fehler")}
        </p>
      )}
      <Button
        size="lg"
        className="self-start"
        disabled={start.isPending}
        onClick={() =>
          start.mutate(
            { examSetId: es.id, speed },
            { onSuccess: (s) => router.push(`/pruefung/${s.id}`) },
          )
        }
      >
        <Play />
        {t("starten")}
      </Button>
      <p className="text-xs text-muted-foreground">{t("fortsetzenHinweis")}</p>
    </section>
  );
}
