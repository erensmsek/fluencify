"use client";

import { useTranslations } from "next-intl";

import { useTranscripts } from "@/lib/tasks";

/** Alıştırma modunda, ses dinlendikten sonra açılan transkript (P03-T03). */
export function TranscriptPanel({ taskId, stimulusId }: { taskId: string; stimulusId: string }) {
  const t = useTranslations("audio");
  const { data, isPending, isError } = useTranscripts(taskId, true);
  if (isPending) return <p className="text-sm text-muted-foreground">{t("laedt")}</p>;
  const text = data?.items.find((i) => i.stimulus_id === stimulusId)?.transcript;
  if (isError || !text) return <p className="text-sm text-error">{t("transkriptFehler")}</p>;
  return (
    <section aria-label={t("transkript")} className="rounded-lg border bg-surface px-4 py-3">
      <h3 className="mb-1.5 text-label-s text-muted-foreground">{t("transkript")}</h3>
      <p className="font-reading text-[15px] leading-7 whitespace-pre-line">{text}</p>
    </section>
  );
}
