"use client";

import { CircleAlert, Loader2, RotateCcw, Send } from "lucide-react";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { StimulusView, TaskHeader } from "@/components/practice/task-parts";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api";
import { needsNewRecording, speakingErrorKey } from "@/lib/recorder-core";
import { useSendSpeaking } from "@/lib/speaking";
import type { TaskPublic } from "@/lib/tasks";
import { useRetrySubmission, useSubmission } from "@/lib/writing";

import { MicTest } from "./mic-test";
import { Recorder } from "./recorder";
import { SpeakingFeedback } from "./speaking-feedback";
import { SpeakingResult } from "./speaking-result";
import type { Recording } from "./use-recorder";

const MAX_SECONDS = 180; // yükleme sınırı (API: ≤ 3 dk)

export function isSpeakingTask(task: TaskPublic): boolean {
  return task.items.length === 1 && task.items[0].type === "speech";
}

/**
 * Konuşma görevi (alıştırma): Mikrofontest → kayıt → gönder → durum → transkript ve metrikler
 * (P05-T03). Tam SOPI akışı (hazırlık geri sayımı, otomatik kayıt) P05-T06'da bunun yerine gelir;
 * ayrıntılı geri bildirim görünümü P05-T07'de.
 */
export function SpeakingTask({ task }: { task: TaskPublic }) {
  const t = useTranslations("sprechen");
  const [recording, setRecording] = useState<Recording | null>(null);
  const [recorderKey, setRecorderKey] = useState(0);
  const [submissionId, setSubmissionId] = useState<string | null>(null);
  const send = useSendSpeaking();
  const retry = useRetrySubmission();
  const submission = useSubmission(submissionId);
  const maxSeconds = Math.min(
    task.timing.answer_seconds ?? MAX_SECONDS,
    MAX_SECONDS,
  );
  const item = task.items[0];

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
    setRecorderKey((k) => k + 1);
  };

  const submit = () => {
    if (!recording) return;
    send.mutate(
      { taskId: task.id, blob: recording.blob, mime: recording.mime },
      { onSuccess: (res) => setSubmissionId(res.id) },
    );
  };

  const phase = send.isPending
    ? "sending"
    : (sub?.status ?? (submissionId ? "queued" : null));

  return (
    <div className="flex flex-col gap-6">
      <TaskHeader task={task} />
      <div className="grid gap-6 lg:grid-cols-2">
        {task.stimulus.length > 0 && (
          <div className="flex flex-col gap-4">
            {task.stimulus.map((s) => (
              <StimulusView key={s.id} stimulus={s} taskId={task.id} />
            ))}
          </div>
        )}
        <div className="flex max-w-3xl flex-col gap-4 lg:col-span-1">
          {item.prompt && <p className="font-medium">{item.prompt}</p>}
          {!submissionId && !send.isPending && (
            <>
              <details className="rounded-xl border px-4 py-2 text-sm">
                <summary className="cursor-pointer py-1 font-medium">
                  {t("mikrofonPruefen")}
                </summary>
                <div className="pt-2 pb-2">
                  <MicTest />
                </div>
              </details>
              <Recorder
                key={recorderKey}
                maxSeconds={maxSeconds}
                onRecorded={setRecording}
                onReset={() => setRecording(null)}
              />
              {recording && (
                <Button className="self-start" onClick={submit}>
                  <Send />
                  {t("senden")}
                </Button>
              )}
              <p className="text-sm text-muted-foreground">
                {t("datenschutz")}
              </p>
            </>
          )}

          {busy && phase && (
            <section
              aria-live="polite"
              className="flex items-center gap-3 rounded-2xl border bg-surface p-5"
            >
              <Loader2
                aria-hidden
                className="size-5 animate-spin text-primary"
              />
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
                  <Button onClick={submit}>
                    <RotateCcw />
                    {t("erneutSenden")}
                  </Button>
                )}
                <Button variant="outline" onClick={startOver}>
                  {t("neuAufnehmen")}
                </Button>
              </div>
            </section>
          )}

          {sub?.status === "done" && sub.feedback ? (
            <SpeakingFeedback submission={sub} onStartOver={startOver} />
          ) : (
            sub &&
            (sub.transcript || sub.status === "done") && (
              <SpeakingResult submission={sub} onStartOver={startOver} />
            )
          )}
        </div>
      </div>
    </div>
  );
}
