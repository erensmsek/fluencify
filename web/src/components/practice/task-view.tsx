"use client";

import { cn } from "cn";
import { ArrowLeft, CheckCircle2, CircleAlert, Clock, RotateCcw, XCircle } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { Loading } from "@/components/common/loading";
import { initialValue, isAnswered, ItemView } from "@/components/items/item-view";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api";
import {
  useSubmitTask,
  useTask,
  type AttemptResult,
  type ItemResult,
  type Stimulus,
  type TaskPublic,
} from "@/lib/tasks";

import { StrategySheet } from "./strategy-sheet";

export function TaskView() {
  const t = useTranslations("aufgabe");
  const { id } = useParams<{ id: string }>();
  const { data: task, error, isPending } = useTask(id);

  if (isPending) return <Loading />;
  if (error) {
    const notFound = error instanceof ApiError && error.status === 404;
    return (
      <div className="flex flex-col items-start gap-3">
        <p>{notFound ? t("nichtGefunden") : t("ladefehler")}</p>
        <BackLink />
      </div>
    );
  }
  // key: başka bir göreve geçildiğinde cevaplar sıfırlansın.
  return <TaskSolver key={task.id} task={task} />;
}

function BackLink() {
  const t = useTranslations("aufgabe");
  return (
    <Link href="/ueben" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
      <ArrowLeft className="size-4" />
      {t("zurueck")}
    </Link>
  );
}

function freshAnswers(task: TaskPublic): Record<string, unknown> {
  return Object.fromEntries(task.items.map((i) => [i.id, initialValue(i)]));
}

function TaskSolver({ task }: { task: TaskPublic }) {
  const t = useTranslations("aufgabe");
  const tf = useTranslations("fertigkeiten");
  const [answers, setAnswers] = useState(() => freshAnswers(task));
  const [result, setResult] = useState<AttemptResult | null>(null);
  const submit = useSubmitTask(task.id);

  const resultsById = new Map(result?.items.map((r) => [r.item_id, r]));
  const open = task.items.filter((i) => !isAnswered(i, answers[i.id])).length;
  const hasStimulus = task.stimulus.length > 0;

  function onSubmit() {
    submit.mutate(answers, {
      onSuccess: (r) => {
        setResult(r);
        window.scrollTo({ top: 0, behavior: "smooth" });
      },
    });
  }

  function restart() {
    setAnswers(freshAnswers(task));
    setResult(null);
    submit.reset();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col gap-3">
        <BackLink />
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="flex flex-col gap-1.5">
            <div className="flex flex-wrap items-center gap-1.5">
              <Badge variant="secondary">{task.task_type}</Badge>
              <Badge variant="outline">{tf(task.skill)}</Badge>
              <Badge variant="outline">{task.level}</Badge>
            </div>
            <h1 className="text-2xl font-semibold tracking-tight">{task.title}</h1>
            {task.task_type_name && <p className="text-sm text-muted-foreground">{task.task_type_name}</p>}
          </div>
          {task.strategy_id && <StrategySheet strategyId={task.strategy_id} />}
        </div>
        <div className="rounded-xl bg-muted/60 p-4">
          <p className="whitespace-pre-line">{task.instructions}</p>
          <TimingLine task={task} />
        </div>
      </header>

      {result && <ResultSummary result={result} onRestart={restart} />}

      <div className={cn("grid gap-6", hasStimulus && "lg:grid-cols-2")}>
        {hasStimulus && (
          <div className="flex flex-col gap-4 lg:sticky lg:top-4 lg:max-h-[calc(100vh-2rem)] lg:self-start lg:overflow-y-auto">
            {task.stimulus.map((s) => (
              <StimulusView key={s.id} stimulus={s} />
            ))}
          </div>
        )}
        <div className="flex flex-col gap-6">
          {task.items.map((item, i) => (
            <section
              key={item.id}
              aria-label={t("frage", { n: i + 1 })}
              className="flex flex-col gap-3 rounded-xl border p-4"
            >
              {task.items.length > 1 && (
                <p className="text-xs font-medium tracking-wide text-muted-foreground uppercase">
                  {t("frage", { n: i + 1 })}
                </p>
              )}
              <ItemView
                item={item}
                value={answers[item.id]}
                onChange={(v) => setAnswers((a) => ({ ...a, [item.id]: v }))}
                disabled={!!result || submit.isPending}
                result={resultsById.get(item.id)}
              />
              {resultsById.has(item.id) && <ItemFeedback result={resultsById.get(item.id)!} />}
            </section>
          ))}

          {result ? (
            <Button size="lg" className="self-start" onClick={restart}>
              <RotateCcw />
              {t("nochmal")}
            </Button>
          ) : (
            <div className="flex flex-col items-start gap-2">
              {open > 0 && <p className="text-sm text-muted-foreground">{t("offen", { n: open })}</p>}
              {submit.isError && <p className="text-sm text-destructive">{t("fehler")}</p>}
              <Button size="lg" onClick={onSubmit} disabled={submit.isPending}>
                {submit.isPending ? t("wirdAbgegeben") : t("abgeben")}
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function TimingLine({ task }: { task: TaskPublic }) {
  const t = useTranslations("aufgabe");
  const { work_seconds, prep_seconds, answer_seconds } = task.timing;
  if (work_seconds == null && prep_seconds == null) return null;
  return (
    <p className="mt-2 inline-flex items-center gap-1 text-sm text-muted-foreground">
      <Clock className="size-3.5" />
      {work_seconds != null
        ? t("zeit", { n: Math.round(work_seconds / 60) })
        : t("vorbereitung", { prep: prep_seconds ?? 0, answer: answer_seconds ?? 0 })}
    </p>
  );
}

function StimulusView({ stimulus }: { stimulus: Stimulus }) {
  return (
    <article className="flex flex-col gap-2 rounded-xl border bg-card p-4">
      {stimulus.title && <h2 className="font-semibold">{stimulus.title}</h2>}
      {stimulus.kind === "image" && stimulus.src && (
        // Görseller content/media'dan gelir (P03); boyutları bilinmediği için next/image kullanılmıyor.
        // eslint-disable-next-line @next/next/no-img-element
        <img src={stimulus.src} alt={stimulus.alt ?? ""} className="max-w-full rounded-lg" />
      )}
      {stimulus.kind === "audio" && stimulus.src && <audio controls src={stimulus.src} className="w-full" />}
      {stimulus.body && <div className="leading-relaxed whitespace-pre-line">{stimulus.body}</div>}
    </article>
  );
}

function ResultSummary({ result, onRestart }: { result: AttemptResult; onRestart: () => void }) {
  const t = useTranslations("aufgabe");
  const auto = result.max_score > 0;
  const pct = auto ? Math.round(((result.raw_score ?? 0) / result.max_score) * 100) : 0;
  return (
    <section
      aria-live="polite"
      className="flex flex-wrap items-center justify-between gap-4 rounded-xl border bg-card p-4"
    >
      <div className="flex flex-col gap-1">
        <h2 className="text-lg font-semibold">{t("ergebnis.titel")}</h2>
        {auto ? (
          <p className="text-2xl font-semibold">
            {t("ergebnis.punkte", { raw: result.raw_score ?? 0, max: result.max_score })}
            <span className="ml-2 text-base font-normal text-muted-foreground">({pct} %)</span>
          </p>
        ) : (
          <p className="text-muted-foreground">{t("ergebnis.nichtAutomatisch")}</p>
        )}
      </div>
      <Button variant="outline" onClick={onRestart}>
        <RotateCcw />
        {t("nochmal")}
      </Button>
    </section>
  );
}

function ItemFeedback({ result }: { result: ItemResult }) {
  const t = useTranslations("aufgabe.ergebnis");
  if (!result.auto_scored) return null;
  const state = result.is_correct ? "richtig" : result.points > 0 ? "teilweise" : "falsch";
  const Icon = state === "richtig" ? CheckCircle2 : state === "teilweise" ? CircleAlert : XCircle;
  return (
    <div className="flex flex-col gap-2 border-t pt-3 text-sm">
      <p
        className={cn(
          "inline-flex items-center gap-1.5 font-medium",
          state === "richtig" && "text-emerald-700 dark:text-emerald-400",
          state === "teilweise" && "text-amber-700 dark:text-amber-400",
          state === "falsch" && "text-red-700 dark:text-red-400",
        )}
      >
        <Icon className="size-4" />
        {t(state)}
        {result.max_points > 1 && (
          <span className="font-normal text-muted-foreground">
            ·{" "}
            {result.type === "order"
              ? t("uebergaenge", { points: result.points, max: result.max_points })
              : t("punkteItem", { points: result.points, max: result.max_points })}
          </span>
        )}
      </p>
      {result.type === "order" && (
        <p className="text-muted-foreground">
          {t("reihenfolgeHinweis", { parts: result.max_points + 1, max: result.max_points })}
        </p>
      )}
      {result.needs_review && <p className="text-amber-700 dark:text-amber-400">{t("pruefen")}</p>}
      {result.explanation && (
        <p>
          <span className="font-medium">{t("erklaerung")}:</span> {result.explanation}
        </p>
      )}
    </div>
  );
}
