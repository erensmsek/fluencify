"use client";

import { cn } from "@/lib/utils";

import { ItemCard } from "./layout-parts";
import type { LayoutProps } from "./types";

/** Varsayılan düzen (P02): uyaranlar solda yapışkan, item'lar sağda. Kayıtlı olmayan bütün tipler. */
export function DefaultLayout({
  task,
  answers,
  setAnswer,
  disabled,
  results,
  renderStimulus,
  footer,
}: LayoutProps) {
  const hasStimulus = task.stimulus.length > 0;
  return (
    <div className={cn("grid gap-6", hasStimulus && "lg:grid-cols-2")}>
      {hasStimulus && (
        <div className="flex flex-col gap-4 lg:sticky lg:top-20 lg:max-h-[calc(100vh-6rem)] lg:self-start lg:overflow-y-auto">
          {task.stimulus.map(renderStimulus)}
        </div>
      )}
      <div className="flex flex-col gap-4">
        {task.items.map((item, i) => (
          <ItemCard
            key={item.id}
            item={item}
            index={i}
            showIndex={task.items.length > 1}
            value={answers[item.id]}
            onChange={(v) => setAnswer(item.id, v)}
            disabled={disabled}
            result={results.get(item.id)}
          />
        ))}
        {footer}
      </div>
    </div>
  );
}
