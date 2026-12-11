"use client";

import { Check, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { asRecord, mark } from "@/components/items/types";
import { letter, nextOpenGap, splitGapText } from "@/lib/lesen-layout";
import { cn } from "@/lib/utils";
import type { GapSelectItem } from "@/lib/tasks";

import { ItemFeedback } from "./item-feedback";
import { ReadingCard } from "./layout-parts";
import type { LayoutProps, TaskLayout } from "./types";

/**
 * LES-1 Lückentext: boşluklar metnin içinde (numaralı düğmeler), seçili boşluğun 4 seçeneği
 * yan panelde. Masaüstünde panel sağda yapışkan, mobilde ekranın altında yapışkan.
 */
function Les1Layout({
  task,
  answers,
  setAnswer,
  disabled,
  results,
  footer,
}: LayoutProps) {
  const t = useTranslations("lesen");
  const ti = useTranslations("items");
  const item = task.items[0] as GapSelectItem;
  const value = asRecord(answers[item.id]);
  const result = results.get(item.id);
  const solution = asRecord(result?.solution);
  const gapIds = item.gaps.map((g) => g.id);
  const [active, setActive] = useState(gapIds[0]);
  const gapIndex = new Map(item.gaps.map((g, i) => [g.id, i]));
  const gap = item.gaps[gapIndex.get(active) ?? 0];
  const n = (id: string) => (gapIndex.get(id) ?? 0) + 1;
  const textTitle = task.stimulus.find((s) => s.kind === "text")?.title;

  function choose(optionId: string) {
    const next = { ...value, [gap.id]: optionId };
    setAnswer(item.id, next);
    const following = nextOpenGap(gapIds, next, gap.id);
    if (following) setActive(following);
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_20rem]">
      <div className="flex flex-col gap-4">
        <ReadingCard title={textTitle}>
          {item.prompt && (
            <p className="text-[15px] font-medium">{item.prompt}</p>
          )}
          <p className="font-reading text-[17px] leading-[2.2] whitespace-pre-line">
            {splitGapText(item.text).map((seg, i) => {
              if (seg.kind === "text") return <span key={i}>{seg.text}</span>;
              const g = item.gaps.find((x) => x.id === seg.id);
              if (!g) return null;
              const chosen = value[g.id];
              const chosenText = g.options.find((o) => o.id === chosen)?.text;
              const ok = result ? chosen === solution[g.id] : undefined;
              return (
                <button
                  key={i}
                  type="button"
                  onClick={() => setActive(g.id)}
                  aria-pressed={active === g.id}
                  aria-label={t("lueckeStatus", {
                    n: n(g.id),
                    wert: chosenText ?? t("leer"),
                  })}
                  className={cn(
                    "mx-0.5 inline-flex items-baseline gap-1.5 rounded-lg border px-1.5 py-0.5 align-baseline font-sans text-[15px] leading-tight outline-none focus-visible:ring-3 focus-visible:ring-tinte-200",
                    !result &&
                      !chosen &&
                      "border-dashed border-border-strong text-muted-foreground",
                    !result &&
                      chosen &&
                      "border-primary bg-primary-subtle font-semibold",
                    result && (ok ? mark.correct : mark.wrong),
                    active === g.id && "ring-3 ring-tinte-200",
                  )}
                >
                  <span className="self-center rounded-[5px] bg-primary px-1.5 text-[11px] leading-[18px] font-semibold text-primary-foreground">
                    {n(g.id)}
                  </span>
                  {chosenText ?? "……"}
                  {result &&
                    (ok ? (
                      <Check
                        aria-hidden
                        className="size-3.5 self-center text-success"
                      />
                    ) : (
                      <X
                        aria-hidden
                        className="size-3.5 self-center text-error"
                      />
                    ))}
                </button>
              );
            })}
          </p>
        </ReadingCard>
        {result && (
          <ItemFeedback
            result={result}
            className="rounded-2xl border bg-surface px-5 pb-5"
          />
        )}
        {footer}
      </div>

      <aside
        aria-label={t("antwortPanel")}
        className="sticky bottom-0 z-10 -mx-4 flex flex-col gap-3 border-t bg-surface px-4 pt-3 pb-4 shadow-[0_-4px_16px_rgb(0_0_0/0.06)] lg:top-20 lg:bottom-auto lg:mx-0 lg:self-start lg:rounded-2xl lg:border lg:px-5 lg:pt-5 lg:pb-5 lg:shadow-none"
      >
        <nav
          aria-label={t("lueckenNavigation")}
          className="flex flex-wrap gap-1.5"
        >
          {item.gaps.map((g) => (
            <button
              key={g.id}
              type="button"
              onClick={() => setActive(g.id)}
              aria-current={active === g.id ? "true" : undefined}
              aria-label={ti("luecke", { n: n(g.id) })}
              className={cn(
                "size-8 rounded-lg border text-sm font-semibold outline-none focus-visible:ring-3 focus-visible:ring-tinte-200",
                value[g.id]
                  ? "border-primary bg-primary-subtle text-primary"
                  : "border-dashed border-border-strong",
                result &&
                  (value[g.id] === solution[g.id] ? mark.correct : mark.wrong),
                active === g.id && "ring-3 ring-tinte-200",
              )}
            >
              {n(g.id)}
            </button>
          ))}
        </nav>
        <fieldset className="flex flex-col gap-2">
          <legend className="mb-2 font-heading text-lg font-bold">
            {ti("luecke", { n: n(gap.id) })}
          </legend>
          <div className="grid grid-cols-2 gap-2 lg:grid-cols-1">
            {gap.options.map((o, i) => {
              const checked = value[gap.id] === o.id;
              const isRight = result && solution[gap.id] === o.id;
              const isWrong = result && checked && !isRight;
              return (
                <label
                  key={o.id}
                  className={cn(
                    "flex cursor-pointer items-center gap-2.5 rounded-[10px] border px-3 py-2.5 text-[15px] has-focus-visible:ring-3 has-focus-visible:ring-tinte-200",
                    checked && !result && "border-primary bg-primary-subtle",
                    isRight && mark.correct,
                    isWrong && mark.wrong,
                    disabled && "cursor-default",
                  )}
                >
                  <input
                    type="radio"
                    name={`luecke-${gap.id}`}
                    value={o.id}
                    checked={checked}
                    disabled={disabled}
                    onChange={() => choose(o.id)}
                    className="sr-only"
                  />
                  <span
                    aria-hidden
                    className={cn(
                      "flex size-6 shrink-0 items-center justify-center rounded-md border text-xs font-semibold",
                      checked &&
                        "border-primary bg-primary text-primary-foreground",
                    )}
                  >
                    {letter(i)}
                  </span>
                  <span className="min-w-0">{o.text}</span>
                </label>
              );
            })}
          </div>
        </fieldset>
      </aside>
    </div>
  );
}

export const les1Layout: TaskLayout = {
  component: Les1Layout,
  accepts: (task) =>
    task.items.length === 1 && task.items[0].type === "gap_select",
};
