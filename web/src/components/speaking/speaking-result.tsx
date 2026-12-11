"use client";

import { Info } from "lucide-react";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import { KiTag } from "@/components/ui/ki-tag";
import { formatClock } from "@/lib/recorder-core";
import type { Submission } from "@/lib/writing";

/**
 * Transkript ve akıcılık ölçüleri (P05-T03 sade görünüm). Ayrıntılı geri bildirim (hatalar,
 * kriterler, Redemittel) P05-T07'de. Ölçüler "Schätzung"; telaffuz değerlendirilmez.
 */
export function SpeakingResult({
  submission,
  onStartOver,
}: {
  submission: Submission;
  onStartOver: () => void;
}) {
  const t = useTranslations("sprechen.ergebnis");
  const m = submission.speech_metrics;
  const nf = new Intl.NumberFormat("de-DE", { maximumFractionDigits: 0 });
  return (
    <section
      aria-labelledby="transkript"
      className="flex flex-col gap-4 rounded-2xl border bg-surface p-5"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 id="transkript" className="font-heading text-lg font-semibold">
          {t("transkript")}
        </h2>
        <KiTag label={t("kiEinschaetzung")} />
      </div>
      <p className="leading-relaxed whitespace-pre-line">
        {submission.transcript}
      </p>
      {m && (
        <>
          <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[
              [t("woerterProMinute"), nf.format(m.words_per_minute)],
              [
                t("pausen"),
                `${m.pause_count} (${t("lang", { n: m.long_pause_count })})`,
              ],
              [t("fuellwoerter"), String(m.filler_count)],
              [t("sprechzeit"), formatClock(m.speaking_seconds)],
            ].map(([label, value]) => (
              <div
                key={label}
                className="flex flex-col gap-0.5 rounded-xl bg-subtle px-3 py-2"
              >
                <dt className="text-xs text-muted-foreground">{label}</dt>
                <dd className="font-heading text-lg tabular-nums">{value}</dd>
              </div>
            ))}
          </dl>
          <p className="text-sm">
            {t("fluessigkeit")}: <strong>{t(`band.${m.fluency_band}`)}</strong>
          </p>
        </>
      )}
      <p className="flex items-start gap-2 text-sm text-muted-foreground">
        <Info aria-hidden className="mt-0.5 size-4 shrink-0" />
        {t("hinweis")}
      </p>
      {submission.status === "done" && (
        <Button variant="outline" className="self-start" onClick={onStartOver}>
          {t("nochmal")}
        </Button>
      )}
    </section>
  );
}
