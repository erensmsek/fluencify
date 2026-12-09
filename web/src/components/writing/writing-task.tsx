"use client";

import { cn } from "cn";
import { PenLine, Send } from "lucide-react";
import { useTranslations } from "next-intl";
import { use, useCallback, useEffect, useId, useRef, useState } from "react";
import { browser } from "react-dom";

import { StimulusView, TaskHeader } from "@/components/practice/task-parts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api";
import type { OpenTextItem, TaskPublic } from "@/lib/tasks";
import { useRetrySubmission, useSendWriting, useSubmission, type Submission } from "@/lib/writing";
import {
  clearDraft,
  countWords,
  emptyDraft,
  loadDraft,
  saveDraft,
  wordTarget,
  type WritingDraft,
} from "@/lib/writing-core";

import { Editor, insertIntoTextarea } from "./editor";
import { SubmissionStatus, type Phase } from "./submission-status";
import { UmlautBar } from "./umlaut-bar";
import { WordCounter } from "./word-counter";
import { WritingTimer } from "./writing-timer";

/** Tek bir `open_text` item'ı olan görevler yazma ekranında açılır (SCH-1, SCH-2, GEN-WRITE …). */
export function isWritingTask(task: TaskPublic): boolean {
  return task.items.length === 1 && task.items[0].type === "open_text";
}

function storage(): Storage | null {
  try {
    return window.localStorage;
  } catch {
    return null;
  }
}

/** Gizli pencere vb. durumlarda localStorage yazılamayabilir: kullanıcı uyarılır. */
function storageWritable(): boolean {
  const key = "fluencify:probe";
  try {
    const s = storage();
    if (!s) return false;
    s.setItem(key, "1");
    s.removeItem(key);
    return true;
  } catch {
    return false;
  }
}

/** Taslağı yükler; sınav modunda süre ilk açılışta başlar. */
function initialDraft(taskId: string, mode: "practice" | "exam"): WritingDraft {
  const draft = loadDraft(storage(), taskId) ?? emptyDraft();
  if (mode === "exam" && draft.timerStartedAt == null) draft.timerStartedAt = Date.now();
  return draft;
}

function phaseOf(sub: Submission | undefined): Phase {
  if (!sub || sub.status === "queued") return "queued";
  if (sub.status === "done" || sub.status === "failed") return sub.status;
  return "analyzing";
}

type Props = {
  task: TaskPublic;
  /** Alıştırmada süre isteğe bağlı; sınav modunda zorunlu (P06'da kullanılacak). */
  mode?: "practice" | "exam";
};

/**
 * Yazma ekranı (P04-T06): editör, kelime sayacı, umlaut çubuğu, otomatik taslak kaydı, süre,
 * gönderim ve durum sorgulaması. SCH-2'de solda kaynak metin + grafik, sağda editör.
 */
export function WritingTask({ task, mode = "practice" }: Props) {
  // Taslak localStorage'dan okunur: bu bileşen yalnızca tarayıcıda render edilir.
  use(browser());

  const t = useTranslations("schreiben");
  const item = task.items[0] as OpenTextItem;
  const editorId = useId();
  const counterId = useId();
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const [draft, setDraft] = useState(() => initialDraft(task.id, mode));
  const [saveOk] = useState(storageWritable);
  const send = useSendWriting();
  const retry = useRetrySubmission();
  const submission = useSubmission(draft.submissionId);

  const update = useCallback((patch: Partial<WritingDraft>) => {
    setDraft((d) => ({ ...d, ...patch, updatedAt: Date.now() }));
  }, []);

  // Her değişiklik tarayıcıya yazılır: sayfa yenilense de taslak ve gönderim durumu kaybolmaz.
  useEffect(() => {
    saveDraft(storage(), task.id, draft);
  }, [draft, task.id]);

  const words = countWords(draft.text);
  const target = wordTarget(task.task_type, item);
  const hasStimulus = task.stimulus.length > 0;

  // ----------------------------------------------------------------- durum
  const sendErrorCode = send.error instanceof ApiError ? send.error.code : send.error ? "allgemein" : null;
  const queryErrorCode =
    submission.error instanceof ApiError ? submission.error.code : submission.error ? "NETWORK_ERROR" : null;

  let phase: Phase | "editing";
  let errorCode: string | null = null;
  if (send.isPending) phase = "sending";
  else if (send.isError) {
    phase = "failed";
    errorCode = sendErrorCode;
  } else if (retry.isPending) phase = "queued";
  else if (retry.isError) {
    phase = "failed";
    errorCode = retry.error instanceof ApiError ? retry.error.code : "NETWORK_ERROR";
  } else if (draft.submissionId) {
    if (submission.isError) {
      phase = "failed";
      errorCode = queryErrorCode;
    } else {
      phase = phaseOf(submission.data);
      if (phase === "failed") errorCode = submission.data?.error_code ?? null;
    }
  } else phase = "editing";

  const editable = phase === "editing" || phase === "failed";
  const canSend = editable && draft.text.trim().length > 0;

  // ----------------------------------------------------------------- eylemler
  function doSend() {
    const text = draft.text;
    retry.reset();
    send.mutate(
      {
        taskId: task.id,
        itemId: item.id,
        text,
        progress: { attemptId: draft.attemptId, attemptSubmitted: draft.attemptSubmitted },
        onProgress: (p) => update(p),
      },
      {
        onSuccess: (res) => update({ submissionId: res.id, submittedText: text }),
        onError: (err) => {
          // Veritabanı sıfırlandıysa eski deneme yoktur: bir sonraki gönderim yenisini açar.
          if (err instanceof ApiError && err.code === "ATTEMPT_NOT_FOUND")
            update({ attemptId: null, attemptSubmitted: false });
        },
      },
    );
  }

  /** "Erneut senden": metin değişmediyse ve hak varsa retry, yoksa aynı denemeye yeni gönderim. */
  function resend() {
    const sub = submission.data;
    if (
      !send.isError &&
      sub &&
      sub.status === "failed" &&
      sub.can_retry &&
      draft.submittedText === draft.text
    ) {
      send.reset();
      retry.mutate(sub.id);
      return;
    }
    doSend();
  }

  function onSubmit() {
    if (!canSend) return;
    if (phase === "failed") resend();
    else doSend();
  }

  function startOver() {
    clearDraft(storage(), task.id);
    send.reset();
    retry.reset();
    setDraft(initialDraft(task.id, mode));
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // Sınav modunda süre bitince metin otomatik gönderilir (boşsa gönderilecek bir şey yok).
  // Ref, zamanlayıcının her zaman güncel onSubmit'i çağırmasını sağlar.
  const submitRef = useRef(onSubmit);
  useEffect(() => {
    submitRef.current = onSubmit;
  });
  const onExpire = useCallback(() => submitRef.current(), []);

  // ----------------------------------------------------------------- görünüm
  const editor = (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <label htmlFor={editorId} className="font-medium">
          {item.prompt ?? t("ihrText")}
        </label>
        {task.timing.work_seconds != null && editable && (
          <WritingTimer
            workSeconds={task.timing.work_seconds}
            startedAt={draft.timerStartedAt}
            mode={mode}
            onStart={() => update({ timerStartedAt: Date.now() })}
            onStop={() => update({ timerStartedAt: null })}
            onExpire={onExpire}
          />
        )}
      </div>
      {editable && (
        <UmlautBar onInsert={(c) => insertIntoTextarea(textareaRef.current, c, (text) => update({ text }))} />
      )}
      <Editor
        id={editorId}
        value={draft.text}
        onChange={(text) => update({ text })}
        disabled={!editable}
        textareaRef={textareaRef}
        describedBy={counterId}
      />
      <div className="flex flex-wrap items-center justify-between gap-2">
        <WordCounter id={counterId} words={words} target={target} />
        <p className={cn("text-xs text-muted-foreground", !saveOk && "text-amber-700 dark:text-amber-400")}>
          {saveOk ? t("entwurfGespeichert") : t("entwurfNichtGespeichert")}
        </p>
      </div>

      {phase === "editing" ? (
        <Button size="lg" className="self-start" onClick={onSubmit} disabled={!canSend}>
          <Send />
          {t("abgeben")}
        </Button>
      ) : phase === "done" ? null : (
        <SubmissionStatus
          phase={phase}
          errorCode={errorCode}
          since={submission.data?.created_at}
          onResend={onSubmit}
          resending={send.isPending || retry.isPending}
        />
      )}

      {phase === "done" && submission.data && (
        <ResultPreview submission={submission.data} onStartOver={startOver} />
      )}
    </div>
  );

  return (
    <div className="flex flex-col gap-6">
      <TaskHeader task={task} />
      {hasStimulus ? (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="flex flex-col gap-4 lg:sticky lg:top-4 lg:max-h-[calc(100vh-2rem)] lg:self-start lg:overflow-y-auto">
            {task.stimulus.map((s) => (
              <StimulusView key={s.id} stimulus={s} />
            ))}
          </div>
          {editor}
        </div>
      ) : (
        <div className="max-w-3xl">{editor}</div>
      )}
    </div>
  );
}

/** Geçici sonuç kartı; ayrıntılı geri bildirim görünümü P04-T07'de (FeedbackView). */
function ResultPreview({ submission, onStartOver }: { submission: Submission; onStartOver: () => void }) {
  const t = useTranslations("schreiben");
  const fb = submission.feedback;
  return (
    <section className="flex flex-col gap-3 rounded-xl border bg-card p-4">
      <div className="flex flex-wrap items-center gap-2">
        <h2 className="text-lg font-semibold">{t("ergebnis.titel")}</h2>
        <Badge variant="secondary">{t("kiEinschaetzung")}</Badge>
      </div>
      {fb?.score != null && <p className="text-2xl font-semibold">{t("ergebnis.punkte", { score: fb.score })}</p>}
      {fb?.summary && <p className="whitespace-pre-line">{fb.summary}</p>}
      <Button variant="outline" className="self-start" onClick={onStartOver}>
        <PenLine />
        {t("neuSchreiben")}
      </Button>
    </section>
  );
}
