"use client";

import { cn } from "@/lib/utils";
import { ArrowRight, Check, ChevronDown, Flag, Lightbulb, PenLine, Sparkles, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { useId, useState, type ReactNode } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  REPORT_REASONS,
  useReportFeedback,
  type Annotation,
  type ReportReason,
  type Submission,
  type WritingFeedback,
} from "@/lib/writing";
import {
  ERROR_CATEGORIES,
  isErrorCategory,
  ruleNotes,
  segmentText,
  tdnForWritingScore,
  type ErrorCategory,
} from "@/lib/writing-core";

const CRITERIA = ["inhalt", "aufgabenerfuellung", "kohaerenz", "wortschatz", "grammatik"] as const;

/** Kategori renkleri: metindeki işaret, açıklama kutusu ve gösterge için. */
const CATEGORY_STYLE: Record<ErrorCategory, { mark: string; dot: string }> = {
  grammatik: {
    mark: "bg-red-100 decoration-red-500 dark:bg-red-950/60",
    dot: "bg-red-500",
  },
  rechtschreibung: {
    mark: "bg-orange-100 decoration-orange-500 dark:bg-orange-950/60",
    dot: "bg-orange-500",
  },
  zeichensetzung: {
    mark: "bg-sky-100 decoration-sky-500 dark:bg-sky-950/60",
    dot: "bg-sky-500",
  },
  wortschatz: {
    mark: "bg-violet-100 decoration-violet-500 dark:bg-violet-950/60",
    dot: "bg-violet-500",
  },
  kohaerenz: {
    mark: "bg-teal-100 decoration-teal-500 dark:bg-teal-950/60",
    dot: "bg-teal-500",
  },
  aufgabe: {
    mark: "bg-fuchsia-100 decoration-fuchsia-500 dark:bg-fuchsia-950/60",
    dot: "bg-fuchsia-500",
  },
};

const categoryOf = (a: Annotation): ErrorCategory => (isErrorCategory(a.category) ? a.category : "grammatik");

function strings(v: unknown): string[] {
  return Array.isArray(v) ? v.filter((x): x is string => typeof x === "string" && x.trim().length > 0) : [];
}

function criterion(v: unknown): { score: number; comment: string } | null {
  if (!v || typeof v !== "object") return null;
  const c = v as Record<string, unknown>;
  return typeof c.score === "number" ? { score: c.score, comment: typeof c.comment === "string" ? c.comment : "" } : null;
}

type Props = {
  submission: Submission;
  taskType: string;
  onStartOver?: () => void;
  /** false: "Feedback melden" gizlenir (ör. geliştirme önizlemesi). */
  reportable?: boolean;
};

/**
 * KI geri bildirim görünümü (P04-T07): işaretli metin, genel puan + TDN tahmini, kriter kartları,
 * Stärken/Verbesserungen, Redemittel, verbesserter Absatz ve "Feedback melden".
 * Her zaman "KI-Einschätzung – kein offizielles Ergebnis" olarak etiketlenir.
 */
export function FeedbackView({ submission, taskType, onStartOver, reportable = true }: Props) {
  const t = useTranslations("schreiben");
  const fb = submission.feedback;
  if (!fb) return null;

  const crit = fb.criteria ?? {};
  const meta = (crit.meta && typeof crit.meta === "object" ? crit.meta : {}) as Record<string, unknown>;
  const strengths = strings(crit.strengths);
  const improvements = strings(crit.improvements);
  const redemittel = strings(crit.redemittel);

  return (
    <div className="flex flex-col gap-6">
      <ScoreHeader feedback={fb} taskType={taskType} notes={ruleNotes(meta.applied_rules)} />

      <AnnotatedText text={submission.text ?? ""} annotations={fb.annotations} />

      <section aria-labelledby="kriterien" className="flex flex-col gap-3">
        <h2 id="kriterien" className="text-lg font-semibold">
          {t("feedback.kriterien.titel")}
        </h2>
        <div className="grid gap-3 sm:grid-cols-2">
          {CRITERIA.map((key) => {
            const c = criterion(crit[key]);
            return c ? <CriterionCard key={key} name={t(`feedback.kriterien.${key}`)} {...c} /> : null;
          })}
        </div>
      </section>

      {(strengths.length > 0 || improvements.length > 0) && (
        <div className="grid gap-3 sm:grid-cols-2">
          {strengths.length > 0 && (
            <ListCard title={t("feedback.staerken")} items={strengths} icon={<Check className="size-4 text-emerald-600" />} />
          )}
          {improvements.length > 0 && (
            <ListCard
              title={t("feedback.verbesserungen")}
              items={improvements}
              icon={<ArrowRight className="size-4 text-amber-600" />}
            />
          )}
        </div>
      )}

      {redemittel.length > 0 && (
        <ListCard
          title={t("feedback.redemittel")}
          items={redemittel}
          icon={<Lightbulb className="size-4 text-sky-600" />}
          itemClassName="font-serif italic"
        />
      )}

      {fb.improved_version && (
        <details className="group rounded-xl border bg-card">
          <summary className="flex cursor-pointer list-none items-center justify-between gap-2 p-4 font-medium">
            <span className="inline-flex items-center gap-2">
              <Sparkles className="size-4" />
              {t("feedback.verbesserterAbsatz")}
            </span>
            <ChevronDown className="size-4 transition-transform group-open:rotate-180" />
          </summary>
          <div className="flex flex-col gap-2 border-t p-4">
            <p className="text-xs text-muted-foreground">{t("feedback.verbesserterHinweis")}</p>
            <p className="font-serif leading-relaxed whitespace-pre-line">{fb.improved_version}</p>
          </div>
        </details>
      )}

      <div className="flex flex-col gap-4 border-t pt-4">
        {reportable && <ReportFeedback submissionId={submission.id} alreadyReported={submission.reported} />}
        <div className="flex flex-wrap items-center justify-between gap-3">
          {onStartOver && (
            <Button variant="outline" onClick={onStartOver}>
              <PenLine />
              {t("neuSchreiben")}
            </Button>
          )}
          {fb.model && <p className="text-xs text-muted-foreground">{t("feedback.modell", { model: fb.model })}</p>}
        </div>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------- puan

function ScoreHeader({ feedback, taskType, notes }: { feedback: WritingFeedback; taskType: string; notes: string[] }) {
  const t = useTranslations("schreiben");
  const score = feedback.score;
  // TDN yalnızca TestDaF yazma görevlerinde anlamlı (SCH-1, SCH-2); GEN-* alıştırmalarında gösterilmez.
  const showTdn = score != null && taskType.startsWith("SCH-");
  return (
    <section aria-labelledby="ki-einschaetzung" className="flex flex-col gap-4 rounded-xl border bg-card p-4">
      <div className="flex flex-wrap items-center gap-2">
        <h2 id="ki-einschaetzung" className="text-lg font-semibold">
          {t("feedback.titel")}
        </h2>
        <Badge variant="secondary">{t("kiEinschaetzung")}</Badge>
      </div>
      <div className="flex flex-wrap items-center gap-4">
        {score != null && (
          <div className="flex items-baseline gap-1" aria-label={t("feedback.punkteLabel", { score })}>
            <span className="text-4xl font-semibold tabular-nums">{score}</span>
            <span className="text-lg text-muted-foreground">/ 5</span>
          </div>
        )}
        {showTdn && (
          <div className="flex flex-col">
            <span className="font-medium">{t(`feedback.tdn.${tdnForWritingScore(score)}`)}</span>
            <span className="text-xs text-muted-foreground">{t("feedback.tdn.hinweis")}</span>
          </div>
        )}
      </div>
      {feedback.summary && <p className="leading-relaxed">{feedback.summary}</p>}
      {notes.length > 0 && (
        <ul className="flex flex-col gap-1 text-sm text-amber-800 dark:text-amber-300">
          {notes.map((n) => (
            <li key={n}>{t(`feedback.regeln.${n}`)}</li>
          ))}
        </ul>
      )}
    </section>
  );
}

function CriterionCard({ name, score, comment }: { name: string; score: number; comment: string }) {
  const t = useTranslations("schreiben.feedback");
  return (
    <article className="flex flex-col gap-2 rounded-xl border bg-card p-4">
      <div className="flex items-center justify-between gap-2">
        <h3 className="font-medium">{name}</h3>
        <span className="text-sm font-medium tabular-nums" aria-label={t("punkteLabel", { score })}>
          {score}/5
        </span>
      </div>
      <div aria-hidden className="flex gap-1">
        {[1, 2, 3, 4, 5].map((i) => (
          <span key={i} className={cn("h-1.5 flex-1 rounded-full", i <= score ? "bg-primary" : "bg-muted")} />
        ))}
      </div>
      {comment && <p className="text-sm leading-relaxed text-muted-foreground">{comment}</p>}
    </article>
  );
}

function ListCard({
  title,
  items,
  icon,
  itemClassName,
}: {
  title: string;
  items: string[];
  icon: ReactNode;
  itemClassName?: string;
}) {
  return (
    <section className="flex flex-col gap-2 rounded-xl border bg-card p-4">
      <h3 className="font-medium">{title}</h3>
      <ul className="flex flex-col gap-1.5">
        {items.map((it, i) => (
          <li key={i} className="flex gap-2 text-sm leading-relaxed">
            <span className="mt-0.5 shrink-0">{icon}</span>
            <span className={itemClassName}>{it}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

// ---------------------------------------------------------------------- işaretli metin

function AnnotatedText({ text, annotations }: { text: string; annotations: Annotation[] }) {
  const t = useTranslations("schreiben.feedback");
  const [selected, setSelected] = useState<number | null>(null);
  const detailId = useId();
  const segments = segmentText(text, annotations);
  const counts = new Map<ErrorCategory, number>();
  for (const a of annotations) counts.set(categoryOf(a), (counts.get(categoryOf(a)) ?? 0) + 1);
  const current = selected != null ? annotations[selected] : null;

  return (
    <section aria-labelledby="ihr-text" className="flex flex-col gap-3">
      <div className="flex flex-col gap-1">
        <h2 id="ihr-text" className="text-lg font-semibold">
          {t("ihrText")}
        </h2>
        <p className="text-sm text-muted-foreground">
          {annotations.length > 0 ? t("markierungHinweis") : t("keineFehler")}
        </p>
      </div>

      {counts.size > 0 && (
        <ul className="flex flex-wrap gap-x-4 gap-y-1 text-xs" aria-label={t("legende")}>
          {ERROR_CATEGORIES.filter((c) => counts.has(c)).map((c) => (
            <li key={c} className="inline-flex items-center gap-1.5">
              <span aria-hidden className={cn("size-2.5 rounded-full", CATEGORY_STYLE[c].dot)} />
              {t(`kategorien.${c}`)} ({counts.get(c)})
            </li>
          ))}
        </ul>
      )}

      <div className="rounded-xl border bg-card p-4 font-serif leading-loose whitespace-pre-wrap" lang="de">
        {segments.map((s) => {
          if (s.annotation == null) return <span key={s.start}>{s.text}</span>;
          const a = annotations[s.annotation];
          const cat = categoryOf(a);
          const active = selected === s.annotation;
          return (
            <button
              key={s.start}
              type="button"
              aria-pressed={active}
              aria-controls={detailId}
              aria-label={`${t(`kategorien.${cat}`)}: ${s.text}`}
              onClick={() => setSelected(active ? null : s.annotation)}
              className={cn(
                "cursor-pointer rounded-sm underline decoration-2 underline-offset-4 transition-shadow",
                "focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none",
                CATEGORY_STYLE[cat].mark,
                active && "ring-2 ring-ring",
              )}
            >
              {s.text}
            </button>
          );
        })}
      </div>

      <div id={detailId} aria-live="polite">
        {current && <AnnotationDetail annotation={current} onClose={() => setSelected(null)} />}
      </div>
    </section>
  );
}

function AnnotationDetail({ annotation: a, onClose }: { annotation: Annotation; onClose: () => void }) {
  const t = useTranslations("schreiben.feedback");
  const cat = categoryOf(a);
  return (
    <div className="flex flex-col gap-2 rounded-xl border bg-muted/40 p-4 text-sm">
      <div className="flex items-start justify-between gap-2">
        <p className="inline-flex flex-wrap items-center gap-2 font-medium">
          <span aria-hidden className={cn("size-2.5 rounded-full", CATEGORY_STYLE[cat].dot)} />
          {t(`kategorien.${cat}`)}
          <span className="text-xs font-normal text-muted-foreground">
            · {a.source === "languagetool" ? t("quelleLT") : t("quelleKI")}
          </span>
        </p>
        <Button variant="ghost" size="icon-sm" onClick={onClose} aria-label={t("schliessen")}>
          <X />
        </Button>
      </div>
      <p className="font-serif">
        <span className="line-through decoration-red-500/70">{a.original}</span>
        {a.suggestion && (
          <>
            <ArrowRight className="mx-2 inline size-3.5 text-muted-foreground" aria-label={t("vorschlag")} />
            <span className="font-medium text-emerald-700 dark:text-emerald-400">{a.suggestion}</span>
          </>
        )}
      </p>
      {a.explanation && <p className="leading-relaxed">{a.explanation}</p>}
    </div>
  );
}

// ---------------------------------------------------------------------- Feedback melden

function ReportFeedback({ submissionId, alreadyReported }: { submissionId: string; alreadyReported: boolean }) {
  const t = useTranslations("schreiben.feedback.melden");
  const [open, setOpen] = useState(false);
  const [reason, setReason] = useState<ReportReason | null>(null);
  const [comment, setComment] = useState("");
  const report = useReportFeedback(submissionId);
  const commentId = useId();

  if (report.isSuccess || alreadyReported) {
    return (
      <p role="status" className="inline-flex items-center gap-2 text-sm text-muted-foreground">
        <Check className="size-4 text-emerald-600" />
        {report.isSuccess ? t("danke") : t("schonGemeldet")}
      </p>
    );
  }

  if (!open) {
    return (
      <Button variant="ghost" size="sm" className="self-start text-muted-foreground" onClick={() => setOpen(true)}>
        <Flag />
        {t("knopf")}
      </Button>
    );
  }

  return (
    <form
      className="flex flex-col gap-3 rounded-xl border p-4"
      onSubmit={(e) => {
        e.preventDefault();
        if (reason) report.mutate({ reason, comment: comment.trim() || undefined });
      }}
    >
      <fieldset className="flex flex-col gap-2">
        <legend className="mb-1 font-medium">{t("titel")}</legend>
        {REPORT_REASONS.map((r) => (
          <label key={r} className="inline-flex cursor-pointer items-center gap-2 text-sm">
            <input
              type="radio"
              name="reason"
              value={r}
              checked={reason === r}
              onChange={() => setReason(r)}
              className="size-4 accent-primary"
            />
            {t(r)}
          </label>
        ))}
      </fieldset>
      <div className="flex flex-col gap-1.5">
        <Label htmlFor={commentId}>{t("kommentar")}</Label>
        <Textarea
          id={commentId}
          value={comment}
          maxLength={1000}
          rows={3}
          onChange={(e) => setComment(e.target.value)}
        />
      </div>
      {report.isError && <p className="text-sm text-destructive">{t("fehler")}</p>}
      <div className="flex flex-wrap gap-2">
        <Button type="submit" disabled={!reason || report.isPending}>
          {report.isPending ? t("wirdGesendet") : t("senden")}
        </Button>
        <Button type="button" variant="ghost" onClick={() => setOpen(false)}>
          {t("abbrechen")}
        </Button>
      </div>
    </form>
  );
}
