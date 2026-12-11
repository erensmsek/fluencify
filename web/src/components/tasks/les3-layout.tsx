"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";

import { paragraphs } from "@/lib/lesen-layout";
import { cn } from "@/lib/utils";
import type { Stimulus } from "@/lib/tasks";

import { ItemCard, PaneSwitch, ReadingCard, stickyPanel, type Pane } from "./layout-parts";
import type { LayoutProps, TaskLayout } from "./types";

/** Numaralı paragraflarla uzun okuma metni (açıklamalar "Absatz 3" diye gösterir). */
export function NumberedText({ stimulus }: { stimulus: Stimulus }) {
  const t = useTranslations("lesen");
  return (
    <ReadingCard title={stimulus.title}>
      <div className="flex flex-col gap-4">
        {paragraphs(stimulus.body ?? "").map((p, i) => (
          <div key={i} className="flex gap-3">
            <span
              aria-label={t("absatz", { n: i + 1 })}
              className="w-5 shrink-0 pt-1 text-right font-sans text-xs font-semibold text-muted-foreground tabular-nums"
            >
              {i + 1}
            </span>
            <p className="font-reading text-base leading-7 whitespace-pre-line">{p}</p>
          </div>
        ))}
      </div>
    </ReadingCard>
  );
}

/**
 * LES-3 Multiple-Choice: uzun metin solda sayfa ile kayar, 7 soru sağda yapışkan panelde
 * (kendi içinde kayar). Mobilde metin ve sorular arasında sekme ile geçilir.
 */
function Les3Layout({ task, answers, setAnswer, disabled, results, renderStimulus, footer }: LayoutProps) {
  const [pane, setPane] = useState<Pane>("text");
  return (
    <div className="flex flex-col gap-4">
      <PaneSwitch pane={pane} onChange={setPane} />
      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,26rem)]">
        <div className={cn("flex flex-col gap-4", pane !== "text" && "max-lg:hidden")}>
          {task.stimulus.map((s) =>
            s.kind === "text" && s.body ? <NumberedText key={s.id} stimulus={s} /> : renderStimulus(s),
          )}
        </div>
        <div className={cn(stickyPanel, pane !== "fragen" && "max-lg:hidden")}>
          {task.items.map((item, i) => (
            <ItemCard
              key={item.id}
              item={item}
              index={i}
              showIndex
              value={answers[item.id]}
              onChange={(v) => setAnswer(item.id, v)}
              disabled={disabled}
              result={results.get(item.id)}
              className="px-4 pt-4 pb-4"
            />
          ))}
          {footer}
        </div>
      </div>
    </div>
  );
}

export const les3Layout: TaskLayout = {
  component: Les3Layout,
  accepts: (task) => task.stimulus.some((s) => s.kind === "text" && s.body),
};
