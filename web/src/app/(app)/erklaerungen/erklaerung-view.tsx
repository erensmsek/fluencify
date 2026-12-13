"use client";

import { ArrowLeft, ArrowRight, CheckCircle2, Languages, Lightbulb, XCircle } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { useState, type FormEvent } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { Button, buttonVariants } from "@/components/ui/button";
import { LevelBadge } from "@/components/ui/level-badge";
import { ApiError } from "@/lib/api";
import { cn } from "@/lib/utils";

import { submitCheck, useErklaerung, type Block, type CheckOut, type Erklaerung } from "./erklaerungen-api";
import { allAnswered, blockAnchor, highlightSegments, parseBold, type Segment } from "./erklaerungen-core";

/** /erklaerungen/[id] (P22-T04/T06): bloklar, "Jetzt üben" ve mini kontrol. */
export function ErklaerungView() {
  const t = useTranslations("erklaerungen");
  const { id } = useParams<{ id: string }>();
  const doc = useErklaerung(id);
  if (doc.isPending) return <Loading />;
  if (doc.isError) {
    const notFound = doc.error instanceof ApiError && doc.error.status === 404;
    return (
      <StatusPanel headingLevel="h1" title={notFound ? t("detail.nichtGefunden") : t("liste.ladefehler")}>
        <Link href="/erklaerungen" className={buttonVariants({ variant: "outline" })}>
          {t("detail.zurListe")}
        </Link>
      </StatusPanel>
    );
  }
  const e = doc.data;
  return (
    <article className="mx-auto flex w-full max-w-3xl flex-col gap-8">
      <div className="flex flex-col gap-4">
        <Link href="/erklaerungen" className="inline-flex w-fit items-center gap-1.5 text-sm text-primary hover:underline">
          <ArrowLeft aria-hidden className="size-4" />
          {t("detail.zurListe")}
        </Link>
        <div className="flex items-center gap-2">
          <LevelBadge level={e.level} size="sm" />
          <span className="rounded-md bg-subtle px-2 py-0.5 text-xs font-medium">{t(`kategorie.${e.category}`)}</span>
        </div>
        <PageTitle title={e.title} subtitle={e.summary} />
      </div>

      <div className="flex flex-col gap-5">
        {e.blocks.map((b, i) => (
          <div key={i} id={blockAnchor(i)} className="scroll-mt-24">
            <BlockView block={b} />
          </div>
        ))}
      </div>

      {e.related_tasks.length > 0 && <Practice tasks={e.related_tasks} />}
      <MiniCheck doc={e} />
    </article>
  );
}

function Rich({ segments, className }: { segments: Segment[]; className?: string }) {
  return (
    <>
      {segments.map((s, i) =>
        s.strong ? (
          <strong key={i} className={cn("font-semibold", className)}>
            {s.text}
          </strong>
        ) : (
          <span key={i}>{s.text}</span>
        ),
      )}
    </>
  );
}

function BlockView({ block }: { block: Block }) {
  const t = useTranslations("erklaerungen");
  switch (block.type) {
    case "text":
      return (
        <p className="text-base leading-relaxed">
          <Rich segments={parseBold(block.text)} />
        </p>
      );
    case "table":
      return (
        <figure className="flex flex-col gap-2">
          {block.caption && <figcaption className="font-heading font-semibold">{block.caption}</figcaption>}
          {/* Mobilde tablo yatay kaydırılır; kaydırma alanı klavyeyle de odaklanabilir. */}
          <div className="overflow-x-auto rounded-xl ring-1 ring-border" tabIndex={0} role="region" aria-label={block.caption ?? t("detail.tabelle")}>
            <table className="w-full min-w-[520px] border-collapse text-left text-sm">
              <thead className="bg-subtle">
                <tr>
                  {block.header.map((h) => (
                    <th key={h} scope="col" className="px-4 py-2.5 font-semibold">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {block.rows.map((row, r) => (
                  <tr key={r} className="border-t border-border bg-card">
                    {row.map((cell, c) => (
                      <td key={c} className={cn("px-4 py-2.5 align-top", c === 0 && "font-medium")}>
                        {cell}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </figure>
      );
    case "example":
      return (
        <div className="flex flex-col gap-1.5 rounded-xl border-l-4 border-tinte-400 bg-card px-5 py-4 ring-1 ring-border">
          <p className="text-xs font-semibold tracking-[0.08em] text-muted-foreground uppercase">{t("detail.beispiel")}</p>
          <p className="text-base">
            <Rich
              segments={highlightSegments(block.text, block.highlight)}
              className="rounded bg-tinte-100 px-0.5 text-tinte-900"
            />
          </p>
          {block.note && <p className="text-sm text-muted-foreground">{block.note}</p>}
        </div>
      );
    case "merke":
      return (
        <aside className="flex gap-3 rounded-xl border border-marker-600 bg-marker-subtle px-5 py-4" aria-label={block.title ?? t("detail.merke")}>
          <Lightbulb aria-hidden className="mt-0.5 size-5 shrink-0 text-marker-600" />
          <div className="flex flex-col gap-1">
            <p className="font-heading font-semibold">{block.title ?? t("detail.merke")}</p>
            <p>
              <Rich segments={parseBold(block.text)} />
            </p>
          </div>
        </aside>
      );
    case "hinweis_tr":
      // İçerik ekibinin Türkçe konu anlatımı: metin Türkçe olduğu için lang="tr".
      return (
        <aside className="flex gap-3 rounded-xl bg-subtle px-5 py-4 ring-1 ring-border" aria-label={t("detail.hinweisTr")}>
          <Languages aria-hidden className="mt-0.5 size-5 shrink-0 text-primary" />
          <div className="flex flex-col gap-1">
            <p className="text-xs font-semibold tracking-[0.08em] text-muted-foreground uppercase">{t("detail.hinweisTr")}</p>
            <p lang="tr">
              <Rich segments={parseBold(block.text)} />
            </p>
          </div>
        </aside>
      );
    case "fehler":
      return (
        <div className="flex flex-col gap-2 rounded-xl bg-card px-5 py-4 ring-1 ring-border">
          <p className="text-xs font-semibold tracking-[0.08em] text-muted-foreground uppercase">{t("detail.typischerFehler")}</p>
          <p className="flex items-start gap-2">
            <XCircle aria-hidden className="mt-0.5 size-4 shrink-0 text-error" />
            <span className="sr-only">{t("detail.falsch")}: </span>
            <span className="text-muted-foreground line-through">{block.wrong}</span>
          </p>
          <p className="flex items-start gap-2">
            <CheckCircle2 aria-hidden className="mt-0.5 size-4 shrink-0 text-success" />
            <span className="sr-only">{t("detail.richtig")}: </span>
            <span className="font-medium">{block.right}</span>
          </p>
          {block.note && <p className="text-sm text-muted-foreground">{block.note}</p>}
        </div>
      );
  }
}

function Practice({ tasks }: { tasks: string[] }) {
  const t = useTranslations("erklaerungen");
  return (
    <section aria-labelledby="jetzt-ueben" className="flex flex-col gap-3">
      <h2 id="jetzt-ueben" className="font-heading text-xl font-semibold">
        {t("detail.jetztUeben")}
      </h2>
      <p className="text-sm text-muted-foreground">{t("detail.jetztUebenText")}</p>
      <div className="flex flex-wrap gap-3">
        {tasks.map((id, i) => (
          <Link key={id} href={`/aufgabe/${id}`} className={buttonVariants({ variant: "outline" })}>
            {t("detail.aufgabe", { n: i + 1 })}
            <ArrowRight aria-hidden data-icon="inline-end" />
          </Link>
        ))}
      </div>
    </section>
  );
}

function MiniCheck({ doc }: { doc: Erklaerung }) {
  const t = useTranslations("erklaerungen");
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [result, setResult] = useState<CheckOut | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);
  const ready = allAnswered(
    doc.check.map((c) => c.id),
    answers,
  );

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (!ready) return;
    setBusy(true);
    setError(false);
    try {
      setResult(await submitCheck(doc.id, answers));
    } catch {
      setError(true);
    } finally {
      setBusy(false);
    }
  }

  function retry() {
    setAnswers({});
    setResult(null);
  }

  const byId = new Map(result?.results.map((r) => [r.item_id, r]));

  return (
    <section aria-labelledby="mini-kontrolle" className="flex flex-col gap-4 rounded-2xl bg-primary-subtle/50 p-5 ring-1 ring-border md:p-6">
      <div className="flex flex-col gap-1">
        <h2 id="mini-kontrolle" className="font-heading text-xl font-semibold">
          {t("check.titel")}
        </h2>
        <p className="text-sm text-muted-foreground">
          {doc.last_check && !result
            ? t("check.letztes", { correct: doc.last_check.correct, total: doc.last_check.total })
            : t("check.untertitel", { n: doc.check.length })}
        </p>
      </div>

      <form onSubmit={submit} className="flex flex-col gap-4">
        {doc.check.map((q, qi) => {
          const r = byId.get(q.id);
          return (
            <fieldset key={q.id} className="flex flex-col gap-2 rounded-xl bg-card p-4 ring-1 ring-border" disabled={Boolean(result)}>
              <legend className="sr-only">{t("check.frage", { n: qi + 1 })}</legend>
              <p className="font-medium">
                <span className="text-muted-foreground">{qi + 1}. </span>
                {q.prompt}
              </p>
              <div className="flex flex-col gap-1.5">
                {q.options.map((o) => {
                  const chosen = answers[q.id] === o.id;
                  const isAnswer = r?.answer === o.id;
                  return (
                    <label
                      key={o.id}
                      className={cn(
                        "flex cursor-pointer items-center gap-3 rounded-lg border border-border-strong px-3 py-2 text-sm has-focus-visible:ring-3 has-focus-visible:ring-ring/50",
                        !r && chosen && "border-primary bg-primary-subtle",
                        r && isAnswer && "border-success bg-success-subtle",
                        r && chosen && !isAnswer && "border-error bg-error-subtle",
                        r && "cursor-default",
                      )}
                    >
                      <input
                        type="radio"
                        name={q.id}
                        value={o.id}
                        checked={chosen}
                        onChange={() => setAnswers((a) => ({ ...a, [q.id]: o.id }))}
                        className="size-4 accent-primary"
                      />
                      <span>{o.text}</span>
                    </label>
                  );
                })}
              </div>
              {r && (
                <div className="flex flex-col gap-1 pt-1 text-sm" role="status">
                  <p className={cn("inline-flex items-center gap-1.5 font-medium", r.correct ? "text-success" : "text-error")}>
                    {r.correct ? <CheckCircle2 aria-hidden className="size-4" /> : <XCircle aria-hidden className="size-4" />}
                    {r.correct ? t("check.richtig") : t("check.falsch")}
                  </p>
                  <p className="text-muted-foreground">{r.explanation}</p>
                  {!r.correct && r.block != null && (
                    <a href={`#${blockAnchor(r.block)}`} className="w-fit text-primary hover:underline">
                      {t("check.zurueckZumTeil")}
                    </a>
                  )}
                </div>
              )}
            </fieldset>
          );
        })}

        {error && (
          <p role="alert" className="text-sm text-error">
            {t("check.fehler")}
          </p>
        )}

        {result ? (
          <div className="flex flex-wrap items-center justify-between gap-3" aria-live="polite">
            <p className="font-heading text-lg font-semibold">
              {t("check.ergebnis", { correct: result.correct, total: result.total })}
            </p>
            <Button type="button" variant="outline" onClick={retry}>
              {t("check.nochmal")}
            </Button>
          </div>
        ) : (
          <div className="flex flex-wrap items-center justify-between gap-3">
            {!ready && <p className="text-sm text-muted-foreground">{t("check.alleBeantworten")}</p>}
            <Button type="submit" disabled={!ready || busy} className="ml-auto">
              {t("check.pruefen")}
            </Button>
          </div>
        )}
      </form>
    </section>
  );
}
