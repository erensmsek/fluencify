"use client";

import { ArrowRight, ChevronDown } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { StimulusView, TaskHeader } from "@/components/practice/task-parts";
import { layoutEntry } from "@/components/tasks/registry";
import { Button, buttonVariants } from "@/components/ui/button";
import { TdnBadge } from "@/components/ui/tdn-badge";
import { percent, practiceHref } from "@/lib/exam-core";
import {
  useExamAttemptReview,
  useExamResult,
  type ExamResult,
  type ExamTaskResult,
  type ExamTypeStat,
} from "@/lib/exams";
import { useTask, type Stimulus } from "@/lib/tasks";
import { cn } from "@/lib/utils";

/**
 * Sınav sonucu (P06-T04): ham puan, tahmini 0–20 ve TDN bandı (şeffaf doğrusal tahmin, docs/02 §9),
 * görev tipi bazında doğru oranı (en zayıf iki tip vurgulanır, tek tıkla alıştırmaya),
 * önerilen alıştırmalar ve görev görev çözümleri inceleme.
 */
export function ExamResultView({ sessionId }: { sessionId: string }) {
  const t = useTranslations("pruefung.ergebnis");
  const result = useExamResult(sessionId, true);
  if (result.isPending) return <Loading />;
  if (result.isError) return <StatusPanel title={t("fehler")} />;
  const r = result.data;
  const weak = r.by_type.filter((x) => x.weak);
  return (
    <div className="flex flex-col gap-8 pt-8">
      <ScoreCard result={r} />
      {/* Ayrıntısı olmayan oturumlarda (ör. demo verisi) boş başlık gösterilmez. */}
      {r.by_type.length > 0 && (
        <section aria-labelledby="typen" className="flex flex-col gap-3">
          <h2 id="typen" className="text-h3">
            {t("nachTyp")}
          </h2>
          <ul className="flex flex-col gap-2">
            {r.by_type.map((x) => (
              <TypeRow key={x.task_type} stat={x} />
            ))}
          </ul>
        </section>
      )}
      {weak.length > 0 && (
        <section aria-labelledby="empfehlung" className="flex flex-col gap-3">
          <h2 id="empfehlung" className="text-h3">
            {t("empfehlungen")}
          </h2>
          <div className="flex flex-wrap gap-2">
            {weak.map((x) => (
              <Link
                key={x.task_type}
                href={practiceHref(x.skill, x.task_type)}
                className={buttonVariants({ variant: "outline" })}
              >
                {t("ueben", { typ: x.task_type_name ?? x.task_type })}
                <ArrowRight />
              </Link>
            ))}
          </div>
        </section>
      )}
      {r.tasks.length > 0 && (
        <section aria-labelledby="loesungen" className="flex flex-col gap-3">
          <h2 id="loesungen" className="text-h3">
            {t("loesungen")}
          </h2>
          <div className="flex flex-col gap-2">
            {r.tasks.map((x) => (
              <ReviewRow key={x.index} task={x} />
            ))}
          </div>
        </section>
      )}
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

function ScoreCard({ result: r }: { result: ExamResult }) {
  const t = useTranslations("pruefung.ergebnis");
  const { scaled, tdn } = r.estimate;
  return (
    <section className="flex flex-col gap-4 rounded-2xl border-[1.5px] border-tinte-200 bg-surface px-5 py-6 md:px-7">
      <h1 className="text-h2">{t("titel", { titel: r.title })}</h1>
      <div className="flex flex-wrap items-end gap-x-10 gap-y-4">
        <div className="flex flex-col">
          <span className="text-sm text-muted-foreground">
            {t("rohpunkte")}
          </span>
          <span className="font-heading text-2xl font-bold tabular-nums">
            {r.raw_score} / {r.max_score}
          </span>
        </div>
        {scaled !== null && (
          <div className="flex flex-col">
            <span className="text-sm text-muted-foreground">{t("skala")}</span>
            <span className="font-heading text-4xl font-bold tabular-nums">
              {scaled}
              <span className="text-xl text-muted-foreground"> / 20</span>
            </span>
          </div>
        )}
        <div className="flex flex-col gap-1">
          <span className="text-sm text-muted-foreground">{t("niveau")}</span>
          <TdnBadge band={tdn} className="text-base" />
        </div>
      </div>
      <p className="text-sm text-muted-foreground">{t("schaetzung")}</p>
    </section>
  );
}

function TypeRow({ stat: x }: { stat: ExamTypeStat }) {
  const t = useTranslations("pruefung.ergebnis");
  const p = percent(x.ratio);
  return (
    <li
      className={cn(
        "flex flex-col gap-2 rounded-xl border bg-surface px-4 py-3",
        x.weak && "border-warning bg-warning-subtle",
      )}
    >
      <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
        <span className="font-medium">
          <span className="text-muted-foreground">{x.task_type}</span>
          {x.task_type_name && <> · {x.task_type_name}</>}
          {x.weak && (
            <span className="ml-2 text-xs font-semibold text-warning">
              {t("schwach")}
            </span>
          )}
        </span>
        <span className="text-sm tabular-nums">
          {t("richtig", { raw: x.raw_score, max: x.max_score, p })}
        </span>
      </div>
      <div
        role="meter"
        aria-label={x.task_type}
        aria-valuenow={p}
        aria-valuemin={0}
        aria-valuemax={100}
        className="h-2 overflow-hidden rounded-full bg-subtle"
      >
        <div
          className={cn(
            "h-full rounded-full",
            x.weak ? "bg-warning" : "bg-primary",
          )}
          style={{ width: `${p}%` }}
        />
      </div>
      {x.weak && (
        <Link
          href={practiceHref(x.skill, x.task_type)}
          className="text-sm font-medium text-primary underline"
        >
          {t("ueben", { typ: x.task_type_name ?? x.task_type })}
        </Link>
      )}
    </li>
  );
}

function ReviewRow({ task: x }: { task: ExamTaskResult }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="rounded-xl border bg-surface">
      <Button
        variant="ghost"
        className="h-auto w-full justify-between gap-3 px-4 py-3 text-left whitespace-normal"
        aria-expanded={open}
        onClick={() => setOpen((o) => !o)}
        disabled={!x.attempt_id}
      >
        <span>
          <span className="text-muted-foreground">
            {x.index + 1}. {x.task_type}
          </span>{" "}
          · {x.title}
        </span>
        <span className="inline-flex shrink-0 items-center gap-2 tabular-nums">
          {x.raw_score} / {x.max_score}
          <ChevronDown
            aria-hidden
            className={cn("size-4 transition-transform", open && "rotate-180")}
          />
        </span>
      </Button>
      {open && x.attempt_id && (
        <div className="border-t px-4 py-5">
          <TaskReview taskId={x.task_id} attemptId={x.attempt_id} />
        </div>
      )}
    </div>
  );
}

/** Görevi çözümleri ve açıklamalarıyla, alıştırma modundaki gibi salt okunur çizer. */
function TaskReview({
  taskId,
  attemptId,
}: {
  taskId: string;
  attemptId: string;
}) {
  const t = useTranslations("pruefung.ergebnis");
  const task = useTask(taskId);
  const attempt = useExamAttemptReview(attemptId);
  if (task.isPending || attempt.isPending) return <Loading />;
  if (task.isError || attempt.isError)
    return <p className="text-sm text-error">{t("loesungFehler")}</p>;
  const layout = layoutEntry(task.data);
  const results = new Map(attempt.data.items.map((r) => [r.item_id, r]));
  const answers = Object.fromEntries(
    attempt.data.items.map((r) => [r.item_id, r.response]),
  );
  return (
    <div className="flex flex-col gap-6">
      <TaskHeader task={task.data} inExam />
      <layout.component
        task={task.data}
        answers={answers}
        setAnswer={() => {}}
        disabled
        results={results}
        renderStimulus={(s: Stimulus) => (
          <StimulusView key={s.id} stimulus={s} taskId={task.data.id} />
        )}
        footer={null}
        exam={false}
      />
    </div>
  );
}
