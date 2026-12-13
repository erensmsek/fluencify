"use client";

import {
  ArrowRight,
  Check,
  CircleAlert,
  Info,
  Lightbulb,
  Mic,
  Pause,
  X,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { useId, useState } from "react";

import { Button } from "@/components/ui/button";
import { CriterionRow } from "@/components/ui/criterion-row";
import { KiTag } from "@/components/ui/ki-tag";
import { ListCard, ReportFeedback } from "@/components/writing/feedback-view";
import { formatClock } from "@/lib/recorder-core";
import {
  pausePositions,
  phrasings,
  SPEAKING_CATEGORIES,
  SPEAKING_CRITERIA,
  speakingCategory,
  speakingRuleNotes,
  withPauses,
  type SpeakingCategory,
} from "@/lib/speaking-core";
import { cn } from "@/lib/utils";
import type { Annotation, SpeechMetrics, Submission } from "@/lib/writing";
import { segmentText } from "@/lib/writing-core";

// Figma 05 · Highlights ile aynı dil: açık zemin + renkli alt çizgi
const CATEGORY_STYLE: Record<SpeakingCategory, { mark: string; dot: string }> =
  {
    grammatik: { mark: "bg-error-subtle border-error", dot: "bg-error" },
    wortschatz: {
      mark: "bg-marker-subtle border-marker-600",
      dot: "bg-marker-600",
    },
    register: { mark: "bg-warning-subtle border-warning", dot: "bg-warning" },
    kohaerenz: { mark: "bg-primary-subtle border-primary", dot: "bg-primary" },
    aufgabe: { mark: "bg-sprechen-subtle border-sprechen", dot: "bg-sprechen" },
  };

function strings(v: unknown): string[] {
  return Array.isArray(v)
    ? v.filter((x): x is string => typeof x === "string" && x.trim().length > 0)
    : [];
}

function criterion(
  v: unknown,
): { score: number | null; comment: string } | null {
  if (!v || typeof v !== "object") return null;
  const c = v as Record<string, unknown>;
  const comment = typeof c.comment === "string" ? c.comment : "";
  const score = typeof c.score === "number" ? c.score : null;
  return score == null && !comment ? null : { score, comment };
}

/**
 * Konuşma geri bildirimi (P05-T07): puan (SPR-1'de yok), işaretli transkript ve uzun
 * duraklamalar, ölçü kartları, kriterler, güçlü yönler/öneriler, Redemittel, daha iyi
 * formülasyonlar ve "Feedback melden". Her zaman "KI-Einschätzung"; telaffuz değerlendirilmez.
 */
export function SpeakingFeedback({
  submission,
  onStartOver,
  reportable = true,
}: {
  submission: Submission;
  onStartOver?: () => void;
  reportable?: boolean;
}) {
  const t = useTranslations("sprechen.feedback");
  const fb = submission.feedback;
  if (!fb) return null;
  const crit = fb.criteria ?? {};
  const meta = (
    crit.meta && typeof crit.meta === "object" ? crit.meta : {}
  ) as Record<string, unknown>;
  const scored = meta.scored !== false && fb.score != null;
  const notes = speakingRuleNotes(meta.applied_rules);
  const strengths = strings(crit.strengths);
  const improvements = strings(crit.improvements);
  const redemittel = strings(crit.redemittel);
  const sourceErrors = strings(crit.source_errors);
  const better = phrasings(crit.better_phrasings);
  const m = submission.speech_metrics;

  return (
    <div className="flex flex-col gap-6">
      <section
        aria-labelledby="ki-einschaetzung-sprechen"
        className="flex flex-col gap-4 rounded-2xl border-[1.5px] border-tinte-200 bg-surface px-5 py-5 md:px-7 md:py-6"
      >
        <div className="flex flex-col gap-2">
          <KiTag label={t("kiEinschaetzung")} />
          <h2
            id="ki-einschaetzung-sprechen"
            className="text-[13px] font-semibold tracking-[0.4px] text-muted-foreground"
          >
            {t("titel")}
          </h2>
        </div>
        {scored ? (
          <div
            className="flex items-baseline gap-1"
            aria-label={t("punkteLabel", { score: fb.score! })}
          >
            <span className="text-numeric-l">{fb.score}</span>
            <span className="text-lg text-muted-foreground">/ 5</span>
          </div>
        ) : (
          <p className="text-sm font-medium text-muted-foreground">
            {t("ohneNote")}
          </p>
        )}
        {fb.summary && <p className="leading-relaxed">{fb.summary}</p>}
        {notes.length > 0 && (
          <ul className="flex flex-col gap-1 rounded-[10px] bg-warning-subtle px-3.5 py-2.5 text-sm">
            {notes.map((n) => (
              <li key={n}>{t(`regeln.${n}`)}</li>
            ))}
          </ul>
        )}
        <p className="flex items-start gap-2 text-sm text-muted-foreground">
          <Info aria-hidden className="mt-0.5 size-4 shrink-0" />
          {t("ausspracheHinweis")}
        </p>
      </section>

      <Transcript
        transcript={submission.transcript ?? ""}
        annotations={fb.annotations}
        words={m?.words ?? []}
      />

      {m && <MetricCards metrics={m} />}

      <section
        aria-labelledby="kriterien-sprechen"
        className="flex flex-col gap-3"
      >
        <h2 id="kriterien-sprechen" className="text-h3">
          {t("kriterien.titel")}
        </h2>
        <div className="flex flex-col gap-5 rounded-2xl border bg-surface p-5 md:p-6">
          {SPEAKING_CRITERIA.map((key) => {
            const c = criterion(crit[key]);
            if (!c) return null;
            return c.score != null && scored ? (
              <CriterionRow
                key={key}
                name={t(`kriterien.${key}`)}
                score={c.score}
                hint={c.comment || undefined}
                scoreLabel={t("punkteLabel", { score: c.score })}
              />
            ) : (
              <div key={key} className="flex flex-col gap-1">
                <h3 className="text-[15px] font-medium">
                  {t(`kriterien.${key}`)}
                </h3>
                <p className="text-[13px] leading-[1.45] text-muted-foreground">
                  {c.comment}
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {sourceErrors.length > 0 && (
        <ListCard
          title={t("quellenfehler")}
          items={sourceErrors}
          icon={<CircleAlert className="size-4 text-error" />}
        />
      )}

      {(strengths.length > 0 || improvements.length > 0) && (
        <div className="grid gap-3 sm:grid-cols-2">
          {strengths.length > 0 && (
            <ListCard
              title={t("staerken")}
              items={strengths}
              icon={<Check className="size-4 text-success" />}
            />
          )}
          {improvements.length > 0 && (
            <ListCard
              title={t("verbesserungen")}
              items={improvements}
              icon={<ArrowRight className="size-4 text-warning" />}
            />
          )}
        </div>
      )}

      {redemittel.length > 0 && (
        <ListCard
          title={t("redemittel")}
          items={redemittel}
          icon={<Lightbulb className="size-4 text-primary" />}
          itemClassName="font-reading italic"
        />
      )}

      {better.length > 0 && (
        <section
          aria-labelledby="besser-formuliert"
          className="flex flex-col gap-3 rounded-2xl border bg-surface p-5"
        >
          <h3 id="besser-formuliert" className="font-semibold">
            {t("besserFormuliert")}
          </h3>
          <ul className="flex flex-col gap-3">
            {better.map((p, i) => (
              <li
                key={i}
                className="flex flex-col gap-1 font-reading text-base leading-relaxed"
              >
                <span className="text-muted-foreground">
                  <span className="sr-only">{t("gesagt")}: </span>„{p.original}“
                </span>
                <span className="inline-flex items-start gap-2">
                  <ArrowRight
                    aria-hidden
                    className="mt-1.5 size-3.5 shrink-0 text-success"
                  />
                  <span className="font-medium">
                    <span className="sr-only">{t("besser")}: </span>„
                    {p.improved}“
                  </span>
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}

      <div className="flex flex-col gap-4 border-t pt-4">
        {reportable && (
          <ReportFeedback
            submissionId={submission.id}
            alreadyReported={submission.reported}
          />
        )}
        <div className="flex flex-wrap items-center justify-between gap-3">
          {onStartOver && (
            <Button variant="outline" onClick={onStartOver}>
              <Mic />
              {t("nochmal")}
            </Button>
          )}
          {fb.model && (
            <p className="text-xs text-muted-foreground">
              {t("modell", { model: fb.model })}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

function MetricCards({ metrics: m }: { metrics: SpeechMetrics }) {
  const t = useTranslations("sprechen.feedback.messwerte");
  const nf = new Intl.NumberFormat("de-DE", { maximumFractionDigits: 0 });
  const cards: [string, string, string?][] = [
    [t("woerterProMinute"), nf.format(m.words_per_minute)],
    [
      t("pausen"),
      String(m.pause_count),
      t("davonLang", { n: m.long_pause_count }),
    ],
    [
      t("fuellwoerter"),
      String(m.filler_count),
      m.fillers.length
        ? [...new Set(m.fillers)].slice(0, 4).join(", ")
        : undefined,
    ],
    [
      t("sprechzeit"),
      formatClock(m.speaking_seconds),
      t("anteil", { p: Math.round(m.speaking_time_ratio * 100) }),
    ],
  ];
  return (
    <section aria-labelledby="messwerte" className="flex flex-col gap-3">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 id="messwerte" className="text-h3">
          {t("titel")}
        </h2>
        <p className="text-sm">
          {t("fluessigkeit")}: <strong>{t(`band.${m.fluency_band}`)}</strong>
        </p>
      </div>
      <dl className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {cards.map(([label, value, sub]) => (
          <div
            key={label}
            className="flex flex-col gap-0.5 rounded-2xl border bg-surface px-4 py-3"
          >
            <dt className="text-xs text-muted-foreground">{label}</dt>
            <dd className="font-heading text-2xl tabular-nums">{value}</dd>
            {sub && <dd className="text-xs text-muted-foreground">{sub}</dd>}
          </div>
        ))}
      </dl>
      <p className="text-xs text-muted-foreground">{t("hinweis")}</p>
    </section>
  );
}

function Transcript({
  transcript,
  annotations,
  words,
}: {
  transcript: string;
  annotations: Annotation[];
  words: [string, number, number][];
}) {
  const t = useTranslations("sprechen.feedback");
  const [selected, setSelected] = useState<number | null>(null);
  const detailId = useId();
  const pauses = pausePositions(transcript, words);
  const pieces = withPauses(segmentText(transcript, annotations), pauses);
  const counts = new Map<SpeakingCategory, number>();
  for (const a of annotations) {
    const c = speakingCategory(a.category);
    counts.set(c, (counts.get(c) ?? 0) + 1);
  }
  const current = selected != null ? annotations[selected] : null;

  return (
    <section
      aria-labelledby="transkript-sprechen"
      className="flex flex-col gap-3"
    >
      <div className="flex flex-col gap-1">
        <h2 id="transkript-sprechen" className="text-h3">
          {t("transkript")}
        </h2>
        <p className="text-sm text-muted-foreground">
          {annotations.length > 0 ? t("markierungHinweis") : t("keineFehler")}{" "}
          {t("transkriptHinweis")}
        </p>
      </div>
      {(counts.size > 0 || pauses.length > 0) && (
        <ul
          className="flex flex-wrap gap-x-4 gap-y-1 text-xs"
          aria-label={t("legende")}
        >
          {SPEAKING_CATEGORIES.filter((c) => counts.has(c)).map((c) => (
            <li key={c} className="inline-flex items-center gap-1.5">
              <span
                aria-hidden
                className={cn("size-2.5 rounded-full", CATEGORY_STYLE[c].dot)}
              />
              {t(`kategorien.${c}`)} ({counts.get(c)})
            </li>
          ))}
          {pauses.length > 0 && (
            <li className="inline-flex items-center gap-1.5">
              <Pause aria-hidden className="size-3 text-muted-foreground" />
              {t("langePause")} ({pauses.length})
            </li>
          )}
        </ul>
      )}
      <div
        className="rounded-2xl border bg-surface px-5 py-5 font-reading text-base leading-[1.9] md:px-7"
        lang="de"
      >
        {pieces.map((p) => {
          if (p.kind === "text") return <span key={p.key}>{p.text}</span>;
          if (p.kind === "pause")
            return (
              <span
                key={p.key}
                className="mx-0.5 inline-flex items-center gap-0.5 rounded-full bg-subtle px-1.5 align-middle font-sans text-[11px] text-muted-foreground"
              >
                <Pause aria-hidden className="size-2.5" />
                <span className="sr-only">{t("langePause")}: </span>
                {new Intl.NumberFormat("de-DE", {
                  maximumFractionDigits: 1,
                }).format(p.seconds)}{" "}
                s
              </span>
            );
          const a = annotations[p.annotation];
          const cat = speakingCategory(a.category);
          const active = selected === p.annotation;
          return (
            // <button> satır kırılınca blok gibi davranır; uzun alıntılar için satır içi span.
            <span
              key={p.key}
              role="button"
              tabIndex={0}
              aria-pressed={active}
              aria-controls={detailId}
              aria-label={`${t(`kategorien.${cat}`)}: ${p.text}`}
              onClick={() => setSelected(active ? null : p.annotation)}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  setSelected(active ? null : p.annotation);
                }
              }}
              className={cn(
                "cursor-pointer rounded-[4px] border-b-[3px] px-0.5 box-decoration-clone",
                "focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none",
                CATEGORY_STYLE[cat].mark,
                active && "ring-2 ring-ring",
              )}
            >
              {p.text}
            </span>
          );
        })}
      </div>
      <div id={detailId} aria-live="polite">
        {current && (
          <div className="flex flex-col gap-2 rounded-2xl border bg-subtle/60 p-4 text-sm">
            <div className="flex items-start justify-between gap-2">
              <p className="inline-flex flex-wrap items-center gap-2 font-medium">
                <span
                  aria-hidden
                  className={cn(
                    "size-2.5 rounded-full",
                    CATEGORY_STYLE[speakingCategory(current.category)].dot,
                  )}
                />
                {t(`kategorien.${speakingCategory(current.category)}`)}
                <span className="text-xs font-normal text-muted-foreground">
                  ·{" "}
                  {current.source === "languagetool"
                    ? t("quelleLT")
                    : t("quelleKI")}
                </span>
              </p>
              <Button
                variant="ghost"
                size="icon-sm"
                onClick={() => setSelected(null)}
                aria-label={t("schliessen")}
              >
                <X />
              </Button>
            </div>
            <p className="font-reading text-base">
              <span className="line-through decoration-error/70">
                {current.original}
              </span>
              {current.suggestion && (
                <>
                  <ArrowRight
                    className="mx-2 inline size-3.5 text-muted-foreground"
                    aria-label={t("vorschlag")}
                  />
                  <span className="font-medium text-success">
                    {current.suggestion}
                  </span>
                </>
              )}
            </p>
            {current.explanation && (
              <p className="leading-relaxed">{current.explanation}</p>
            )}
          </div>
        )}
      </div>
    </section>
  );
}
