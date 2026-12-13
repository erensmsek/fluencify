"use client";

import { useTranslations } from "next-intl";
import { useId } from "react";

import { asList, countWords, mark } from "@/components/items/types";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import type { ItemResult, ShortAnswerItem } from "@/lib/tasks";

import { HoerenFrame } from "./hoeren-parts";
import type { LayoutProps, TaskLayout } from "./types";

/**
 * HOE-1 Kurzantwort: Übersicht ergänzen. Ses üstte, altında iki sütunlu "Übersicht" tablosu:
 * solda başlık (item `prompt`), sağda kısa cevap alanı. Mobilde satırlar alt alta.
 * Puanlama P02-T05 kurallarıyla sunucuda (umlaut, yazım toleransı).
 */
function Hoe1Layout(props: LayoutProps) {
  const t = useTranslations("hoeren");
  const { task, answers, setAnswer, disabled, results } = props;
  const items = task.items as ShortAnswerItem[];
  return (
    <HoerenFrame {...props}>
      <section
        aria-labelledby="hoe1-uebersicht"
        className="rounded-2xl border bg-surface px-5 pt-5 pb-6 md:px-7"
      >
        <h2
          id="hoe1-uebersicht"
          className="mb-3 font-heading text-lg font-semibold"
        >
          {t("uebersicht")}
        </h2>
        <dl className="flex flex-col divide-y">
          {items.map((item, i) => (
            <Row
              key={item.id}
              item={item}
              n={i + 1}
              value={(answers[item.id] as string) ?? ""}
              onChange={(v) => setAnswer(item.id, v)}
              disabled={disabled}
              result={results.get(item.id)}
            />
          ))}
        </dl>
      </section>
    </HoerenFrame>
  );
}

function Row({
  item,
  n,
  value,
  onChange,
  disabled,
  result,
}: {
  item: ShortAnswerItem;
  n: number;
  value: string;
  onChange: (v: string) => void;
  disabled: boolean;
  result?: ItemResult;
}) {
  const t = useTranslations("items");
  const id = useId();
  const tooLong = item.max_words != null && countWords(value) > item.max_words;
  const solution = asList(result?.solution);
  return (
    <div className="grid gap-x-4 gap-y-1.5 py-3 sm:grid-cols-[minmax(0,15rem)_minmax(0,1fr)] sm:items-start">
      <dt className="flex gap-2 text-sm leading-5 font-medium sm:pt-2">
        <span className="text-muted-foreground tabular-nums">{n}.</span>
        <label htmlFor={id}>{item.prompt}</label>
      </dt>
      <dd className="flex flex-col gap-1">
        <Input
          id={id}
          value={value}
          disabled={disabled}
          placeholder={t("antwortPlatzhalter")}
          autoComplete="off"
          spellCheck={false}
          onChange={(e) => onChange(e.target.value)}
          aria-invalid={tooLong || undefined}
          className={cn(
            result && (result.is_correct ? mark.correct : mark.wrong),
          )}
        />
        {item.max_words != null && (
          <p
            className={cn(
              "text-xs text-muted-foreground",
              tooLong && "text-error",
            )}
          >
            {t("maxWoerter", { n: item.max_words })}
          </p>
        )}
        {result && !result.is_correct && solution.length > 0 && (
          <p className="text-sm">
            <span className="font-medium">{t("moeglicheAntworten")}:</span>{" "}
            {solution.join(" · ")}
          </p>
        )}
      </dd>
    </div>
  );
}

export const hoe1Layout: TaskLayout = {
  component: Hoe1Layout,
  accepts: (task) =>
    task.items.length > 0 &&
    task.items.every((i) => i.type === "short_answer" && i.prompt) &&
    task.stimulus.some((s) => s.kind === "audio" && s.src),
};
