"use client";

import { ArrowRight, Clock, ListChecks, TrendingUp } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { Button, buttonVariants } from "@/components/ui/button";
import { LevelBadge } from "@/components/ui/level-badge";
import { apiFetch } from "@/lib/api";
import { cn } from "@/lib/utils";

import { maxQuestions, nextStep, progressPercent, ratioPercent, uebenHref } from "./einstufung-core";

// API biçimleri: api/app/placement/schemas.py
type Item = { id: string; prompt: string; options: { id: string; text: string }[] };
type NextOut = {
  id: string;
  status: string;
  answered: number;
  block_index: number;
  max_blocks: number;
  block_size: number;
  items: Item[];
};
type ResultOut = {
  id: string;
  status: string;
  level: string;
  ceiling_reached: boolean;
  blocks: { level: string; correct: number; total: number }[];
  skills: { skill: string; correct: number; total: number }[];
};

type Phase =
  | { kind: "intro" }
  | { kind: "loading" }
  | { kind: "question"; state: NextOut }
  | { kind: "result"; result: ResultOut }
  | { kind: "error" };

/**
 * Seviye testi (P18-T04): giriş → sorular (blok blok, uyarlamalı) → sonuç.
 * Her cevap hemen sunucuya gider: geri dönülmez, sayfa yenilenirse test kaldığı yerden sürer.
 * Test sırasında doğru/yanlış gösterilmez.
 */
export function EinstufungView() {
  const [phase, setPhase] = useState<Phase>({ kind: "intro" });

  async function advance(state: NextOut) {
    const step = nextStep(state);
    if (step === "question") return setPhase({ kind: "question", state });
    if (step === "reload") {
      const fresh = await apiFetch<NextOut>(`/api/placement/${state.id}/next`);
      if (nextStep(fresh) === "question") return setPhase({ kind: "question", state: fresh });
      if (nextStep(fresh) === "reload") return setPhase({ kind: "error" });
      state = fresh;
    }
    const result = await apiFetch<ResultOut>(`/api/placement/${state.id}/finish`, { method: "POST" });
    setPhase({ kind: "result", result });
  }

  async function run(fn: () => Promise<void>) {
    setPhase({ kind: "loading" });
    try {
      await fn();
    } catch {
      setPhase({ kind: "error" });
    }
  }

  function start() {
    run(async () => {
      const attempt = await apiFetch<{ id: string }>("/api/placement", { method: "POST" });
      await advance(await apiFetch<NextOut>(`/api/placement/${attempt.id}/next`));
    });
  }

  function answer(state: NextOut, itemId: string, optionId: string) {
    run(async () => {
      const next = await apiFetch<NextOut>(`/api/placement/${state.id}/answers`, {
        method: "POST",
        body: JSON.stringify({ answers: [{ item_id: itemId, option_id: optionId }] }),
      });
      await advance(next);
    });
  }

  switch (phase.kind) {
    case "intro":
      return <Intro onStart={start} />;
    case "loading":
      return <Loading />;
    case "question":
      return <Question key={phase.state.items[0].id} state={phase.state} onAnswer={answer} />;
    case "result":
      return <Result result={phase.result} />;
    case "error":
      return <ErrorState onRetry={start} />;
  }
}

function Intro({ onStart }: { onStart: () => void }) {
  const t = useTranslations("einstufung");
  return (
    <div className="flex flex-col gap-8">
      <PageTitle eyebrow={t("eyebrow")} title={t("intro.titel")} subtitle={t("intro.untertitel")} />
      <ul className="grid gap-4 md:grid-cols-3">
        <Fact icon={<Clock aria-hidden className="size-5" />} title={t("intro.dauerTitel")} text={t("intro.dauer")} />
        <Fact icon={<ListChecks aria-hidden className="size-5" />} title={t("intro.wasTitel")} text={t("intro.was")} />
        <Fact icon={<TrendingUp aria-hidden className="size-5" />} title={t("intro.wieTitel")} text={t("intro.wie")} />
      </ul>
      <p className="text-sm text-muted-foreground">{t("intro.hinweis")}</p>
      <div className="flex flex-wrap gap-3">
        <Button size="lg" onClick={onStart}>
          {t("intro.starten")}
          <ArrowRight aria-hidden data-icon="inline-end" />
        </Button>
        <Link href="/dashboard" className={buttonVariants({ variant: "outline", size: "lg" })}>
          {t("intro.spaeter")}
        </Link>
      </div>
    </div>
  );
}

function Fact({ icon, title, text }: { icon: ReactNode; title: string; text: string }) {
  return (
    <li className="flex flex-col gap-2 rounded-xl bg-card p-5 ring-1 ring-border">
      <span className="flex size-9 items-center justify-center rounded-lg bg-primary-subtle text-primary">{icon}</span>
      <p className="font-heading font-semibold">{title}</p>
      <p className="text-sm text-muted-foreground">{text}</p>
    </li>
  );
}

function Question({
  state,
  onAnswer,
}: {
  state: NextOut;
  onAnswer: (state: NextOut, itemId: string, optionId: string) => void;
}) {
  const t = useTranslations("einstufung");
  const item = state.items[0];
  const [choice, setChoice] = useState<string | null>(null);
  const headingRef = useRef<HTMLHeadingElement>(null);
  const max = maxQuestions(state);
  const number = state.answered + 1;
  const percent = progressPercent(state.answered, max);

  // Yeni soruda odağı başlığa taşı: ekran okuyucu ve klavye kullanıcısı soruyu baştan duyar.
  useEffect(() => headingRef.current?.focus(), []);

  function submit(e: FormEvent) {
    e.preventDefault();
    if (choice) onAnswer(state, item.id, choice);
  }

  return (
    <form onSubmit={submit} className="mx-auto flex w-full max-w-2xl flex-col gap-6">
      <div className="flex flex-col gap-2">
        <div className="flex items-baseline justify-between text-sm text-muted-foreground">
          <span>{t("test.frage", { n: number })}</span>
          <span>{t("test.hoechstens", { max })}</span>
        </div>
        <div
          role="progressbar"
          aria-label={t("test.fortschritt")}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={percent}
          className="h-2 overflow-hidden rounded-full bg-subtle"
        >
          <div className="h-full rounded-full bg-primary transition-[width]" style={{ width: `${percent}%` }} />
        </div>
      </div>

      <fieldset className="flex flex-col gap-4 rounded-xl bg-card p-5 ring-1 ring-border md:p-6">
        <legend className="sr-only">{t("test.frage", { n: number })}</legend>
        <h1 ref={headingRef} tabIndex={-1} className="font-heading text-xl font-semibold outline-none md:text-2xl">
          {item.prompt}
        </h1>
        <p className="text-sm text-muted-foreground">{t("test.anleitung")}</p>
        <div className="flex flex-col gap-2">
          {item.options.map((o) => (
            <label
              key={o.id}
              className={cn(
                "flex cursor-pointer items-center gap-3 rounded-lg border border-border-strong px-4 py-3 transition-colors hover:bg-subtle has-focus-visible:ring-3 has-focus-visible:ring-ring/50",
                choice === o.id && "border-primary bg-primary-subtle hover:bg-primary-subtle",
              )}
            >
              <input
                type="radio"
                name="option"
                value={o.id}
                checked={choice === o.id}
                onChange={() => setChoice(o.id)}
                className="size-4 accent-primary"
              />
              <span>{o.text}</span>
            </label>
          ))}
        </div>
      </fieldset>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="text-sm text-muted-foreground">{t("test.keinZurueck")}</p>
        <Button type="submit" size="lg" disabled={!choice}>
          {t("test.weiter")}
          <ArrowRight aria-hidden data-icon="inline-end" />
        </Button>
      </div>
    </form>
  );
}

function Result({ result }: { result: ResultOut }) {
  const t = useTranslations("einstufung");
  const tSkill = useTranslations("fertigkeiten");
  return (
    <div className="flex flex-col gap-8">
      <PageTitle eyebrow={t("eyebrow")} title={t("ergebnis.titel")} />
      <section className="flex flex-col items-start gap-4 rounded-xl bg-card p-6 ring-1 ring-border md:flex-row md:items-center">
        <LevelBadge level={result.level} className="size-20 rounded-2xl text-3xl" />
        <div className="flex flex-col gap-1">
          <p className="font-heading text-2xl font-semibold">{t("ergebnis.niveau", { level: result.level })}</p>
          <p className="text-muted-foreground">
            {result.ceiling_reached ? t("ergebnis.decke") : t(`ergebnis.text.${result.level}`)}
          </p>
        </div>
      </section>

      <section aria-labelledby="einstufung-skills" className="flex flex-col gap-3">
        <h2 id="einstufung-skills" className="font-heading text-lg font-semibold">
          {t("ergebnis.skillsTitel")}
        </h2>
        <ul className="flex flex-col gap-3">
          {result.skills.map((s) => {
            const p = ratioPercent(s.correct, s.total);
            return (
              <li key={s.skill} className="flex flex-col gap-2 rounded-xl bg-card p-4 ring-1 ring-border">
                <div className="flex items-baseline justify-between gap-3">
                  <span className="font-medium">{tSkill.has(s.skill) ? tSkill(s.skill) : s.skill}</span>
                  <span className="text-sm text-muted-foreground">
                    {t("ergebnis.richtig", { correct: s.correct, total: s.total })}
                  </span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-subtle" aria-hidden>
                  <div className="h-full rounded-full bg-primary" style={{ width: `${p}%` }} />
                </div>
              </li>
            );
          })}
        </ul>
        <p className="text-sm text-muted-foreground">{t("ergebnis.hinweis")}</p>
      </section>

      <div className="flex flex-wrap gap-3">
        <Link href={uebenHref(result.level)} className={buttonVariants({ size: "lg" })}>
          {t("ergebnis.beginnen")}
          <ArrowRight aria-hidden data-icon="inline-end" />
        </Link>
        <Link href="/erklaerungen" className={buttonVariants({ variant: "outline", size: "lg" })}>
          {t("ergebnis.erklaerungen")}
        </Link>
        <Link href="/dashboard" className={buttonVariants({ variant: "ghost", size: "lg" })}>
          {t("ergebnis.zurUebersicht")}
        </Link>
      </div>
    </div>
  );
}

function ErrorState({ onRetry }: { onRetry: () => void }) {
  const t = useTranslations("einstufung");
  return (
    <StatusPanel title={t("fehler.titel")} text={t("fehler.text")}>
      <Button onClick={onRetry}>{t("fehler.erneut")}</Button>
      <Link href="/dashboard" className={buttonVariants({ variant: "outline" })}>
        {t("ergebnis.zurUebersicht")}
      </Link>
    </StatusPanel>
  );
}
