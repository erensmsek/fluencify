"use client";

// Hören düzenlerinin ortak parçaları (P03-T04).

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";

import { markAnswerPassages } from "@/lib/hoeren-layout";
import { useTranscripts, type TaskPublic } from "@/lib/tasks";

import type { LayoutProps } from "./types";

/**
 * Tek sütun: önce ses (ve varsa görsel/metin uyaranları), sonra görevler, sonra gönder bloğu.
 * Alıştırma modunda gönderimden sonra cevap yerleri işaretli transkript gösterilir.
 */
export function HoerenFrame({
  task,
  results,
  renderStimulus,
  footer,
  exam,
  children,
}: Pick<
  LayoutProps,
  "task" | "results" | "renderStimulus" | "footer" | "exam"
> & {
  children: ReactNode;
}) {
  return (
    <div className="mx-auto flex w-full max-w-3xl flex-col gap-4">
      {task.stimulus.map((s) => renderStimulus(s))}
      {children}
      {footer}
      {results.size > 0 && !exam && (
        <TranscriptReview task={task} results={results} />
      )}
    </div>
  );
}

/**
 * Transkript + çözüm yerleri: her item'ın `explanation` alıntısı transkriptte işaretlenir ve
 * soru numarasıyla etiketlenir (içerik kuralı: alıntı transkriptten aynen, 02 §5).
 */
export function TranscriptReview({
  task,
  results,
}: {
  task: TaskPublic;
  results: LayoutProps["results"];
}) {
  const t = useTranslations("hoeren");
  const ta = useTranslations("audio");
  const { data, isPending, isError } = useTranscripts(task.id, true);
  if (isPending)
    return <p className="text-sm text-muted-foreground">{ta("laedt")}</p>;
  if (isError || !data || data.items.length === 0) return null;
  // Açıklamalar (alıntılar) görev ayrıntısında değil, gönderim sonucunda gelir.
  const explained = task.items.map((i) => ({
    id: i.id,
    explanation: results.get(i.id)?.explanation,
  }));
  const hasQuotes = explained.some((i) => i.explanation);

  return (
    <section
      aria-labelledby="transkript-loesungen"
      className="flex flex-col gap-3 rounded-2xl border bg-surface px-5 pt-5 pb-6 md:px-7"
    >
      <h2
        id="transkript-loesungen"
        className="font-heading text-lg font-semibold"
      >
        {t("transkriptLoesungen")}
      </h2>
      {hasQuotes && (
        <p className="text-sm text-muted-foreground">
          {t("loesungsstellenHinweis")}
        </p>
      )}
      {data.items.map((tr) => (
        <div
          key={tr.stimulus_id}
          className="font-reading text-[15px] leading-8 whitespace-pre-line"
        >
          {markAnswerPassages(tr.transcript, explained).map((seg, i) =>
            seg.targetId ? (
              <mark
                key={i}
                className="rounded-[3px] bg-success-subtle px-0.5 text-foreground"
              >
                <sup className="mr-0.5 font-sans text-[10px] font-semibold text-success">
                  <span className="sr-only">{t("loesungZu")} </span>
                  {seg.targetId}
                </sup>
                {seg.text}
              </mark>
            ) : (
              <span key={i}>{seg.text}</span>
            ),
          )}
        </div>
      ))}
    </section>
  );
}
