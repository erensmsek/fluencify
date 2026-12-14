"use client";

import { ArrowRight, Clock, TriangleAlert } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useRef, useState } from "react";

import { AudioPlayer } from "@/components/audio/audio-player";
import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { initialValue } from "@/components/items/item-view";
import { StimulusView, TaskHeader } from "@/components/practice/task-parts";
import { layoutEntry } from "@/components/tasks/registry";
import { Button, buttonVariants } from "@/components/ui/button";
import { ApiError } from "@/lib/api";
import {
  clockOffset,
  formatCountdown,
  isWarning,
  secondsLeft,
} from "@/lib/exam-core";
import {
  useExamSession,
  useNextExamTask,
  useSaveExamAnswer,
  type ExamSession,
} from "@/lib/exams";
import { useMarkAudioPlayed, type Stimulus } from "@/lib/tasks";
import { cn } from "@/lib/utils";

import { ExamResultView } from "./exam-result";
import { PapierExamShell } from "./papier-exam-shell";

const AUTOSAVE_MS = 1500;

/**
 * Sınav kabuğu (P06-T02): sade üst şerit (bölüm, "Aufgabe x von n", kalan süre), geçerli görev
 * (`exam` düzeni: çözüm yok), "Weiter" onayı, süre bitince otomatik geçiş, ara kayıt ve sayfadan
 * ayrılma uyarısı. Kurallar sunucudadır (P06-T01); burası yalnızca gösterir ve bildirir.
 */
export function ExamShell() {
  const t = useTranslations("pruefung");
  const { sessionId } = useParams<{ sessionId: string }>();
  const session = useExamSession(sessionId);

  if (session.isPending) return <Loading />;
  if (session.isError) {
    const notFound =
      session.error instanceof ApiError && session.error.status === 404;
    return (
      <div className="pt-10">
        <StatusPanel headingLevel="h1" title={notFound ? t("nichtGefunden") : t("ladefehler")}>
          <Link
            href="/pruefung"
            className={buttonVariants({ variant: "outline" })}
          >
            {t("zurUebersicht")}
          </Link>
        </StatusPanel>
      </div>
    );
  }
  const s = session.data;
  if (s.status === "finished" || !s.task)
    return <ExamResultView sessionId={s.id} />;
  // P16-T04: kâğıt modu (bölüm süresi, serbest gezinme, Antwortbogen)
  if (s.papier) return <PapierExamShell session={{ ...s, papier: s.papier }} />;
  // key: her görev kendi cevap durumuyla başlar
  return <ExamTask key={`${s.id}-${s.index}`} session={s} />;
}

function ExamTask({ session: s }: { session: ExamSession }) {
  const t = useTranslations("pruefung");
  const task = s.task!;
  const layout = layoutEntry(task);
  const [answers, setAnswers] = useState<Record<string, unknown>>(() => ({
    ...Object.fromEntries(task.items.map((i) => [i.id, initialValue(i)])),
    ...(s.draft ?? {}),
  }));
  const [confirming, setConfirming] = useState(false);
  const save = useSaveExamAnswer(s.id);
  const next = useNextExamTask(s.id);
  const markPlayed = useMarkAudioPlayed(task.id);
  const [played, setPlayed] = useState(s.audio_played_at);

  // Geri sayım: bitiş anı sunucunun, saat farkı bir kez ölçülür.
  const [offset] = useState(() => clockOffset(s.server_time, Date.now()));
  const [left, setLeft] = useState(() =>
    secondsLeft(s.deadline, Date.now(), offset),
  );
  const answersRef = useRef(answers);
  useEffect(() => {
    answersRef.current = answers;
  }, [answers]);

  const { mutate: goNext, isPending: advancing } = next;
  const advance = useCallback(() => {
    if (advancing) return;
    goNext({ taskIndex: s.index, responses: answersRef.current });
  }, [advancing, goNext, s.index]);

  useEffect(() => {
    const id = window.setInterval(() => {
      const rest = secondsLeft(s.deadline, Date.now(), offset);
      setLeft(rest);
      if (rest <= 0) {
        window.clearInterval(id);
        advance(); // süre doldu: otomatik geçiş (sunucu da kapatır)
      }
    }, 500);
    return () => window.clearInterval(id);
  }, [s.deadline, offset, advance]);

  // Ara kayıt: cevap değişince kısa bir gecikmeyle sunucuya
  const { mutate: saveDraft } = save;
  const first = useRef(true);
  useEffect(() => {
    if (first.current) {
      first.current = false;
      return;
    }
    const id = window.setTimeout(
      () => saveDraft({ taskIndex: s.index, responses: answers }),
      AUTOSAVE_MS,
    );
    return () => window.clearTimeout(id);
  }, [answers, saveDraft, s.index]);

  // Sayfadan ayrılma uyarısı (tarayıcının kendi metni gösterilir)
  useEffect(() => {
    const warn = (e: BeforeUnloadEvent) => {
      e.preventDefault();
    };
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, []);

  const renderStimulus = (st: Stimulus) => (
    <StimulusView
      key={st.id}
      stimulus={st}
      audio={
        st.kind === "audio" && st.src && s.attempt_id ? (
          <AudioPlayer
            mode="exam"
            src={st.src}
            label={st.title}
            previewSeconds={task.timing.preview_seconds}
            reviewSeconds={task.timing.review_seconds}
            playedAt={played[st.id] ?? null}
            onPlayStart={() =>
              markPlayed.mutate(
                { attemptId: s.attempt_id!, stimulusId: st.id },
                { onSuccess: (a) => setPlayed(a.audio_played_at) },
              )
            }
          />
        ) : undefined
      }
    />
  );

  const last = s.index + 1 === s.total;
  const footer = (
    <div className="flex flex-col items-start gap-3">
      {confirming ? (
        <div
          role="alertdialog"
          aria-labelledby="weiter-titel"
          className="flex flex-col gap-3 rounded-2xl border border-warning bg-warning-subtle p-4"
        >
          <p
            id="weiter-titel"
            className="inline-flex items-start gap-2 font-medium"
          >
            <TriangleAlert aria-hidden className="mt-0.5 size-4 shrink-0" />
            {t(last ? "abgebenFrage" : "weiterFrage")}
          </p>
          <div className="flex flex-wrap gap-2">
            <Button onClick={advance} disabled={advancing}>
              {t(last ? "jaAbgeben" : "jaWeiter")}
            </Button>
            <Button
              variant="outline"
              onClick={() => setConfirming(false)}
              disabled={advancing}
            >
              {t("abbrechen")}
            </Button>
          </div>
        </div>
      ) : (
        <Button size="lg" onClick={() => setConfirming(true)}>
          {t(last ? "abgeben" : "weiter")}
          <ArrowRight />
        </Button>
      )}
      {next.isError &&
        !(next.error instanceof ApiError && next.error.status === 409) && (
          <p className="text-sm text-error">{t("fehler")}</p>
        )}
      {save.isError && (
        <p className="text-sm text-muted-foreground">{t("speichernFehler")}</p>
      )}
    </div>
  );

  return (
    <div className="flex flex-col gap-6">
      <ExamBar session={s} left={left} />
      <TaskHeader task={task} inExam />
      <layout.component
        task={task}
        answers={answers}
        setAnswer={(itemId, v) => setAnswers((a) => ({ ...a, [itemId]: v }))}
        disabled={advancing}
        results={new Map()}
        renderStimulus={renderStimulus}
        footer={footer}
        exam
      />
    </div>
  );
}

function ExamBar({ session: s, left }: { session: ExamSession; left: number }) {
  const t = useTranslations("pruefung");
  const warn = isWarning(left);
  return (
    <header className="sticky top-0 z-20 -mx-4 border-b bg-surface/95 px-4 backdrop-blur">
      <div className="flex h-14 items-center gap-4">
        {/* Bağlantı yok: sınavdan yanlışlıkla çıkılmasın */}
        <span className="font-heading text-[19px] font-semibold text-primary">
          fluencify
        </span>
        <div className="flex min-w-0 flex-1 flex-col leading-tight">
          <span className="truncate text-sm font-semibold">{s.title}</span>
          <span className="text-xs text-muted-foreground">
            {t("aufgabeVon", { n: s.index + 1, total: s.total })}
          </span>
        </div>
        <span
          role="timer"
          aria-label={t("restzeit", { zeit: formatCountdown(left) })}
          className={cn(
            "inline-flex items-center gap-1.5 rounded-full px-3 py-1 font-heading text-lg tabular-nums",
            warn ? "bg-error-subtle text-error" : "bg-subtle",
          )}
        >
          <Clock aria-hidden className="size-4" />
          {formatCountdown(left)}
        </span>
      </div>
      <div aria-hidden className="flex gap-1 pb-2">
        {Array.from({ length: s.total }, (_, i) => (
          <span
            key={i}
            className={cn(
              "h-1 flex-1 rounded-full",
              i < s.index
                ? "bg-primary"
                : i === s.index
                  ? "bg-primary/50"
                  : "bg-subtle",
            )}
          />
        ))}
      </div>
      {s.speed > 1 && (
        <p className="pb-2 text-xs text-warning">
          {t("demoTempo", { speed: s.speed })}
        </p>
      )}
    </header>
  );
}
