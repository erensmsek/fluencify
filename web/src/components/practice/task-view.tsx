"use client";

import { CheckCircle2, CircleAlert, RotateCcw, XCircle } from "lucide-react";
import { useParams, useSearchParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { useCallback, useState } from "react";

import Link from "next/link";

import { AudioPlayer, type AudioPhase } from "@/components/audio/audio-player";
import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { initialValue, isAnswered, ItemView } from "@/components/items/item-view";
import { Button, buttonVariants } from "@/components/ui/button";
import { isWritingTask, WritingTask } from "@/components/writing/writing-task";
import { cn } from "@/lib/utils";
import { ApiError } from "@/lib/api";
import {
  useExamAttempt,
  useMarkAudioPlayed,
  useResetExamAttempt,
  useSubmitTask,
  useTask,
  type Attempt,
  type AttemptMode,
  type AttemptResult,
  type ItemResult,
  type TaskPublic,
} from "@/lib/tasks";

import { BackLink, StimulusView, TaskHeader } from "./task-parts";

export function TaskView() {
  const t = useTranslations("aufgabe");
  const tn = useTranslations("nav");
  const { id } = useParams<{ id: string }>();
  // ?modus=pruefung: tek görevlik sınav modu (ses bir kez, çözüm yok). Tam sınav: P06.
  const mode: AttemptMode = useSearchParams().get("modus") === "pruefung" ? "exam" : "practice";
  const { data: task, error, isPending } = useTask(id);

  if (isPending) return <Loading />;
  if (error) {
    const notFound = error instanceof ApiError && error.status === 404;
    return (
      <div className="flex flex-col gap-6">
        <BackLink />
        <StatusPanel title={notFound ? t("nichtGefunden") : t("ladefehler")}>
          <Link href="/ueben" className={buttonVariants({ variant: "outline" })}>
            {tn("ueben")}
          </Link>
        </StatusPanel>
      </div>
    );
  }
  // key: başka bir göreve geçildiğinde cevaplar sıfırlansın.
  // Yazma görevleri (tek open_text item'ı, ör. SCH-1/SCH-2) kendi ekranını kullanır (P04-T06).
  if (isWritingTask(task)) return <WritingTask key={task.id} task={task} />;
  if (mode === "exam") return <ExamTaskSolver key={`${task.id}-exam`} task={task} />;
  return <TaskSolver key={task.id} task={task} />;
}

function hasAudio(task: TaskPublic) {
  return task.stimulus.some((s) => s.kind === "audio" && s.src);
}

/** Sınav modu: açık deneme (yoksa yeni) sunucudan alınır, ses oynatıcı tek dinleme kuralıyla çalışır. */
function ExamTaskSolver({ task }: { task: TaskPublic }) {
  const t = useTranslations("aufgabe");
  const attempt = useExamAttempt(task.id, true);
  const reset = useResetExamAttempt(task.id);
  if (attempt.isPending) return <Loading />;
  if (attempt.isError) {
    return (
      <div className="flex flex-col gap-6">
        <BackLink />
        <StatusPanel title={t("ladefehler")} />
      </div>
    );
  }
  // key: yeni deneme = sıfırdan cevaplar ve oynatıcı.
  return <TaskSolver key={attempt.data.id} task={task} exam={{ attempt: attempt.data, reset }} />;
}

function freshAnswers(task: TaskPublic): Record<string, unknown> {
  return Object.fromEntries(task.items.map((i) => [i.id, initialValue(i)]));
}

function TaskSolver({ task, exam }: { task: TaskPublic; exam?: { attempt: Attempt; reset: () => void } }) {
  const t = useTranslations("aufgabe");
  const [answers, setAnswers] = useState(() => freshAnswers(task));
  const [result, setResult] = useState<AttemptResult | null>(null);
  const submit = useSubmitTask(task.id);
  const markPlayed = useMarkAudioPlayed(task.id);
  // Sınav motoru (P06) aşamaları buradan dinleyecek; şimdilik yalnızca durum olarak tutulur.
  const [, setAudioPhase] = useState<AudioPhase | null>(null);
  const onPhaseChange = useCallback((p: AudioPhase) => setAudioPhase(p), []);

  const resultsById = new Map(result?.items.map((r) => [r.item_id, r]));
  const open = task.items.filter((i) => !isAnswered(i, answers[i.id])).length;
  const hasStimulus = task.stimulus.length > 0;

  function onSubmit() {
    submit.mutate({ responses: answers, attemptId: exam?.attempt.id }, {
      onSuccess: (r) => {
        setResult(r);
        window.scrollTo({ top: 0, behavior: "smooth" });
      },
    });
  }

  function restart() {
    if (exam) {
      // Yeni sınav denemesi: ExamTaskSolver yeniden yükler, bileşen sıfırdan kurulur.
      exam.reset();
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    setAnswers(freshAnswers(task));
    setResult(null);
    submit.reset();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  return (
    <div className="flex flex-col gap-6">
      <TaskHeader task={task}>{hasAudio(task) && <ModeSwitch task={task} exam={!!exam} />}</TaskHeader>

      {result && <ResultSummary result={result} onRestart={restart} />}

      <div className={cn("grid gap-6", hasStimulus && "lg:grid-cols-2")}>
        {hasStimulus && (
          <div className="flex flex-col gap-4 lg:sticky lg:top-4 lg:max-h-[calc(100vh-2rem)] lg:self-start lg:overflow-y-auto">
            {task.stimulus.map((s) => (
              <StimulusView
                key={s.id}
                stimulus={s}
                taskId={task.id}
                audio={
                  exam && s.kind === "audio" && s.src ? (
                    <AudioPlayer
                      mode="exam"
                      src={s.src}
                      label={s.title}
                      previewSeconds={task.timing.preview_seconds}
                      reviewSeconds={task.timing.review_seconds}
                      playedAt={exam.attempt.audio_played_at[s.id] ?? null}
                      onPlayStart={() => markPlayed.mutate({ attemptId: exam.attempt.id, stimulusId: s.id })}
                      onPhaseChange={onPhaseChange}
                    />
                  ) : undefined
                }
              />
            ))}
          </div>
        )}
        <div className="flex flex-col gap-4">
          {task.items.map((item, i) => (
            <section
              key={item.id}
              aria-label={t("frage", { n: i + 1 })}
              className="flex flex-col gap-3 rounded-2xl border bg-surface px-5 pt-[18px] pb-5"
            >
              {task.items.length > 1 && (
                <p className="text-[11px] font-semibold tracking-[1px] text-muted-foreground uppercase">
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
              {submit.isError && <p className="text-sm text-error">{t("fehler")}</p>}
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

/** Hören görevlerinde alıştırma ↔ sınav modu geçişi (sınav modu: ses bir kez, çözüm yok). */
function ModeSwitch({ task, exam }: { task: TaskPublic; exam: boolean }) {
  const t = useTranslations("aufgabe.modus");
  const href = `/aufgabe/${encodeURIComponent(task.id)}${exam ? "" : "?modus=pruefung"}`;
  return (
    <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-[13px]">
      {exam && <span className="rounded-md bg-primary-subtle px-2 py-0.5 font-semibold text-primary">{t("pruefung")}</span>}
      <span className="text-muted-foreground">{exam ? t("pruefungHinweis") : t("uebungHinweis")}</span>
      <Link href={href} className="font-medium text-primary underline-offset-4 hover:underline">
        {exam ? t("zurUebung") : t("zurPruefung")}
      </Link>
    </div>
  );
}

/** Sonuç özeti (Figma 30:146): yüzde halkası, puan, "Nochmal üben". */
function ResultSummary({ result, onRestart }: { result: AttemptResult; onRestart: () => void }) {
  const t = useTranslations("aufgabe");
  const auto = result.max_score > 0;
  const pct = auto ? Math.round(((result.raw_score ?? 0) / result.max_score) * 100) : 0;
  return (
    <section
      aria-live="polite"
      className="flex flex-wrap items-center gap-x-6 gap-y-4 rounded-2xl border-[1.5px] border-tinte-200 bg-surface px-5 py-5 md:px-7 md:py-6"
    >
      {auto && <ScoreRing pct={pct} />}
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <h2 className="text-[13px] font-semibold tracking-[0.4px] text-muted-foreground">{t("ergebnis.titel")}</h2>
        {auto ? (
          <p className="font-heading text-2xl font-bold tracking-[-0.6px] md:text-[30px]">
            {t("ergebnis.punkte", { raw: result.raw_score ?? 0, max: result.max_score })}
          </p>
        ) : (
          <p className="text-muted-foreground">{t("ergebnis.nichtAutomatisch")}</p>
        )}
      </div>
      <Button variant="outline" onClick={onRestart} className="h-10 rounded-[10px] [&_svg]:size-4">
        <RotateCcw />
        {t("nochmal")}
      </Button>
    </section>
  );
}

/** 72 px yüzde halkası: subtle iz + Tinte dolgu. */
function ScoreRing({ pct }: { pct: number }) {
  const r = 31;
  const c = 2 * Math.PI * r;
  return (
    <div className="relative size-[72px] shrink-0">
      <svg viewBox="0 0 72 72" className="size-full -rotate-90" aria-hidden>
        <circle cx="36" cy="36" r={r} fill="none" strokeWidth="8" className="stroke-subtle" />
        <circle
          cx="36"
          cy="36"
          r={r}
          fill="none"
          strokeWidth="8"
          strokeLinecap="round"
          strokeDasharray={`${(c * Math.max(0, Math.min(100, pct))) / 100} ${c}`}
          className="stroke-primary"
        />
      </svg>
      <span className="absolute inset-0 flex items-center justify-center font-heading text-lg font-bold">{pct} %</span>
    </div>
  );
}

function ItemFeedback({ result }: { result: ItemResult }) {
  const t = useTranslations("aufgabe.ergebnis");
  if (!result.auto_scored) return null;
  const state = result.is_correct ? "richtig" : result.points > 0 ? "teilweise" : "falsch";
  const Icon = state === "richtig" ? CheckCircle2 : state === "teilweise" ? CircleAlert : XCircle;
  return (
    <div className="mt-1 flex flex-col gap-2 border-t pt-4 text-sm">
      <p
        className={cn(
          "inline-flex items-center gap-1.5 font-semibold",
          state === "richtig" && "text-success",
          state === "teilweise" && "text-warning",
          state === "falsch" && "text-error",
        )}
      >
        <Icon className="size-4" />
        {t(state)}
        {result.max_points > 1 && (
          <span className="font-normal text-muted-foreground">
            · {t("punkteItem", { points: result.points, max: result.max_points })}
          </span>
        )}
      </p>
      {result.needs_review && <p className="text-warning">{t("pruefen")}</p>}
      {result.explanation && (
        <p className="leading-[21px]">
          <span className="font-medium">{t("erklaerung")}:</span> {result.explanation}
        </p>
      )}
    </div>
  );
}
