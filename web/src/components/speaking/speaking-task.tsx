"use client";

import { CircleAlert, Loader2, RotateCcw } from "lucide-react";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { TaskHeader } from "@/components/practice/task-parts";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api";
import { needsNewRecording, speakingErrorKey } from "@/lib/recorder-core";
import { useSendSpeaking } from "@/lib/speaking";
import type { TaskPublic } from "@/lib/tasks";
import { useRetrySubmission, useSubmission } from "@/lib/writing";

import { SopiFlow } from "./sopi-flow";
import { SpeakingFeedback } from "./speaking-feedback";
import { SpeakingResult } from "./speaking-result";
import type { Recording } from "./use-recorder";

export function isSpeakingTask(task: TaskPublic): boolean {
  return task.items.length === 1 && task.items[0].type === "speech";
}

/**
 * Konuşma görevi (alıştırma): Mikrofontest → kayıt → gönder → durum → transkript ve metrikler
 * (P05-T03). Tam SOPI akışı (hazırlık geri sayımı, otomatik kayıt) P05-T06'da bunun yerine gelir;
 * ayrıntılı geri bildirim görünümü P05-T07'de.
 */
/**
 * Konuşma görevi: SOPI akışı (P05-T06) → gönderim → durum → geri bildirim (P05-T07).
 * `exam` (?modus=pruefung, P06): atlama/yeniden kayıt yok, kayıt bitince hemen gönderilir.
 */
export function SpeakingTask({
  task,
  exam = false,
}: {
  task: TaskPublic;
  exam?: boolean;
}) {
  const t = useTranslations("sprechen");
  const [recording, setRecording] = useState<Recording | null>(null);
  const [flowKey, setFlowKey] = useState(0);
  const [submissionId, setSubmissionId] = useState<string | null>(null);
  const send = useSendSpeaking();
  const retry = useRetrySubmission();
  const submission = useSubmission(submissionId);

  const sub = submission.data;
  const uploadError =
    send.error instanceof ApiError
      ? send.error.code
      : send.error
        ? "allgemein"
        : null;
  const failedCode = sub?.status === "failed" ? sub.error_code : uploadError;
  const busy =
    send.isPending || (!!submissionId && !failedCode && sub?.status !== "done");

  const startOver = () => {
    send.reset();
    setSubmissionId(null);
    setRecording(null);
    setFlowKey((k) => k + 1);
  };

  const submit = (rec: Recording | null = recording) => {
    if (!rec) return;
    setRecording(rec);
    send.mutate(
      {
        taskId: task.id,
        blob: rec.blob,
        mime: rec.mime,
        mode: exam ? "exam" : "practice",
      },
      { onSuccess: (res) => setSubmissionId(res.id) },
    );
  };

  const phase = send.isPending
    ? "sending"
    : (sub?.status ?? (submissionId ? "queued" : null));

  return (
    <div className="flex flex-col gap-6">
      <TaskHeader task={task} />
      <div className="flex max-w-3xl flex-col gap-4">
        {!submissionId && !send.isPending && !failedCode && (
          <>
            <SopiFlow key={flowKey} task={task} exam={exam} onSubmit={submit} />
            <p className="text-sm text-muted-foreground">{t("datenschutz")}</p>
          </>
        )}
        {busy && phase && (
          <section
            aria-live="polite"
            className="flex items-center gap-3 rounded-2xl border bg-surface p-5"
          >
            <Loader2 aria-hidden className="size-5 animate-spin text-primary" />
            <p className="font-medium">
              {t(
                `status.${phase === "done" || phase === "failed" ? "queued" : phase}`,
              )}
            </p>
          </section>
        )}

        {failedCode && (
          <section
            role="alert"
            className="flex flex-col gap-3 rounded-2xl border border-error/40 bg-error-subtle p-5"
          >
            <p className="inline-flex items-start gap-2 font-medium [&>svg]:text-error">
              <CircleAlert className="mt-0.5 size-4 shrink-0" />
              {t(`fehler.${speakingErrorKey(failedCode)}`)}
            </p>
            <div className="flex flex-wrap gap-2">
              {sub?.can_retry && !needsNewRecording(failedCode) && (
                <Button
                  onClick={() => retry.mutate(sub.id)}
                  disabled={retry.isPending}
                >
                  <RotateCcw />
                  {t("erneutAuswerten")}
                </Button>
              )}
              {!sub && recording && !needsNewRecording(failedCode) && (
                <Button onClick={() => submit()}>
                  <RotateCcw />
                  {t("erneutSenden")}
                </Button>
              )}
              {!exam && (
                <Button variant="outline" onClick={startOver}>
                  {t("neuAufnehmen")}
                </Button>
              )}
            </div>
          </section>
        )}

        {sub?.status === "done" && sub.feedback ? (
          <SpeakingFeedback
            submission={sub}
            onStartOver={exam ? undefined : startOver}
          />
        ) : (
          sub &&
          (sub.transcript || sub.status === "done") && (
            <SpeakingResult submission={sub} onStartOver={startOver} />
          )
        )}
      </div>
    </div>
  );
}
