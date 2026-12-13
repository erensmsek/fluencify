"use client";

import { ArrowRight, Check, ChevronDown, Flag, Lightbulb, PenLine, Sparkles, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { useId, useState, type ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { CriterionRow } from "@/components/ui/criterion-row";
import { KiTag } from "@/components/ui/ki-tag";
import { Label } from "@/components/ui/label";
import { TdnBadge } from "@/components/ui/tdn-badge";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";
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

/**
 * Kategori renkleri (Figma 05 · Bileşenler › Highlights): açık zemin + 3 px renkli alt çizgi.
 * Grammatik = hata kırmızısı, Wortschatz = Textmarker, Kohärenz (Stil) = Tinte; diğerleri durum/beceri renkleri.
 */
const CATEGORY_STYLE: Record<ErrorCategory, { mark: string; dot: string }> = {
  grammatik: { mark: "bg-error-subtle border-error", dot: "bg-error" },
  rechtschreibung: { mark: "bg-warning-subtle border-warning", dot: "bg-warning" },
  zeichensetzung: { mark: "bg-subtle border-graphit-500", dot: "bg-graphit-500" },
  wortschatz: { mark: "bg-marker-subtle border-marker-600", dot: "bg-marker-600" },
  kohaerenz: { mark: "bg-primary-subtle border-primary", dot: "bg-primary" },
  aufgabe: { mark: "bg-sprechen-subtle border-sprechen", dot: "bg-sprechen" },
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
        <h2 id="kriterien" className="text-h3">
          {t("feedback.kriterien.titel")}
        </h2>
        <div className="flex flex-col gap-5 rounded-2xl border bg-surface p-5 md:p-6">
          {CRITERIA.map((key) => {
            const c = criterion(crit[key]);
            return c ? (
              <CriterionRow
                key={key}
                name={t(`feedback.kriterien.${key}`)}
                score={c.score}
                hint={c.comment || undefined}
                scoreLabel={t("feedback.punkteLabel", { score: c.score })}
              />
            ) : null;
          })}
        </div>
      </section>

      {(strengths.length > 0 || improvements.length > 0) && (
        <div className="grid gap-3 sm:grid-cols-2">
          {strengths.length > 0 && (
            <ListCard title={t("feedback.staerken")} items={strengths} icon={<Check className="size-4 text-success" />} />
          )}
          {improvements.length > 0 && (
            <ListCard
              title={t("feedback.verbesserungen")}
              items={improvements}
              icon={<ArrowRight className="size-4 text-warning" />}
            />
          )}
        </div>
      )}

      {redemittel.length > 0 && (
        <ListCard
          title={t("feedback.redemittel")}
          items={redemittel}
          icon={<Lightbulb className="size-4 text-primary" />}
          itemClassName="font-reading italic"
        />
      )}

      {fb.improved_version && (
        <details className="group rounded-2xl border bg-surface">
          <summary className="flex cursor-pointer list-none items-center justify-between gap-2 rounded-2xl p-5 font-medium outline-none focus-visible:ring-3 focus-visible:ring-ring/50">
            <span className="inline-flex items-center gap-2">
              <Sparkles className="size-4 text-primary" />
              {t("feedback.verbesserterAbsatz")}
            </span>
            <ChevronDown className="size-4 transition-transform group-open:rotate-180" />
          </summary>
          <div className="flex flex-col gap-2 border-t p-5">
            <p className="text-xs text-muted-foreground">{t("feedback.verbesserterHinweis")}</p>
            <p className="font-reading leading-[1.65] whitespace-pre-line">{fb.improved_version}</p>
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
    <section
      aria-labelledby="ki-einschaetzung"
      className="flex flex-col gap-4 rounded-2xl border-[1.5px] border-tinte-200 bg-surface px-5 py-5 md:px-7 md:py-6"
    >
      <div className="flex flex-col gap-2">
        <KiTag label={t("kiEinschaetzung")} />
        <h2 id="ki-einschaetzung" className="text-[13px] font-semibold tracking-[0.4px] text-muted-foreground">
          {t("feedback.titel")}
        </h2>
      </div>
      <div className="flex flex-wrap items-center gap-x-8 gap-y-3">
        {score != null && (
          <div className="flex items-baseline gap-1" aria-label={t("feedback.punkteLabel", { score })}>
            <span className="text-numeric-l">{score}</span>
            <span className="text-lg text-muted-foreground">/ 5</span>
          </div>
        )}
        {showTdn && (
          <div className="flex flex-col gap-1.5">
            <span className="inline-flex items-center gap-2 text-sm">
              {t("feedback.tdn.entspricht")}
              <TdnBadge band={tdnForWritingScore(score)} />
            </span>
            <span className="text-xs text-muted-foreground">{t("feedback.tdn.hinweis")}</span>
          </div>
        )}
      </div>
      {feedback.summary && <p className="leading-relaxed">{feedback.summary}</p>}
      {notes.length > 0 && (
        <ul className="flex flex-col gap-1 rounded-[10px] bg-warning-subtle px-3.5 py-2.5 text-sm">
          {notes.map((n) => (
            <li key={n}>{t(`feedback.regeln.${n}`)}</li>
          ))}
        </ul>
      )}
    </section>
  );
}

export function ListCard({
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
    <section className="flex flex-col gap-2.5 rounded-2xl border bg-surface p-5">
      <h3 className="font-semibold">{title}</h3>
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
        <h2 id="ihr-text" className="text-h3">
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

      <div className="rounded-2xl border bg-surface px-5 py-5 font-reading text-base leading-[1.9] whitespace-pre-wrap md:px-7" lang="de">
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
                "cursor-pointer rounded-[4px] border-b-[3px] px-0.5 transition-shadow",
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
    <div className="flex flex-col gap-2 rounded-2xl border bg-subtle/60 p-4 text-sm">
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
      <p className="font-reading text-base">
        <span className="line-through decoration-error/70">{a.original}</span>
        {a.suggestion && (
          <>
            <ArrowRight className="mx-2 inline size-3.5 text-muted-foreground" aria-label={t("vorschlag")} />
            <span className="font-medium text-success">{a.suggestion}</span>
          </>
        )}
      </p>
      {a.explanation && <p className="leading-relaxed">{a.explanation}</p>}
    </div>
  );
}

// ---------------------------------------------------------------------- Feedback melden

export function ReportFeedback({ submissionId, alreadyReported }: { submissionId: string; alreadyReported: boolean }) {
  const t = useTranslations("schreiben.feedback.melden");
  const [open, setOpen] = useState(false);
  const [reason, setReason] = useState<ReportReason | null>(null);
  const [comment, setComment] = useState("");
  const report = useReportFeedback(submissionId);
  const commentId = useId();

  if (report.isSuccess || alreadyReported) {
    return (
      <p role="status" className="inline-flex items-center gap-2 text-sm text-muted-foreground">
        <Check className="size-4 text-success" />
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
      className="flex flex-col gap-3 rounded-2xl border bg-surface p-5"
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
      {report.isError && <p className="text-sm text-error">{t("fehler")}</p>}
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
