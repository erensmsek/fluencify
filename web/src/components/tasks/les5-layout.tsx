"use client";

import { useState } from "react";

import { asRecord } from "@/components/items/types";
import type { CategoryItem } from "@/lib/tasks";

import { CategoryCards } from "./category-cards";
import { ItemFeedback } from "./item-feedback";
import { SplitLayout, type Pane } from "./layout-parts";
import { NumberedText } from "./les3-layout";
import type { LayoutProps, TaskLayout } from "./types";

/**
 * LES-5 Aussagen Kategorien zuordnen: metin solda, sağda 7 ifade kartı. Her kartta 4 kategori
 * düğmesi (radyo grubu). 4 sütunlu tablo 26 rem'lik panele ve 360 px'e sığmadığı için kart.
 */
function Les5Layout({
  task,
  answers,
  setAnswer,
  disabled,
  results,
  renderStimulus,
  footer,
}: LayoutProps) {
  const item = task.items[0] as CategoryItem;
  const value = asRecord(answers[item.id]);
  const result = results.get(item.id);
  const [pane, setPane] = useState<Pane>("text");

  return (
    <SplitLayout
      pane={pane}
      onPaneChange={setPane}
      text={task.stimulus.map((s) =>
        s.kind === "text" && s.body ? (
          <NumberedText key={s.id} stimulus={s} />
        ) : (
          renderStimulus(s)
        ),
      )}
      panel={
        <>
          {item.prompt && (
            <p className="text-[15px] font-medium">{item.prompt}</p>
          )}
          <CategoryCards
            item={item}
            value={value}
            onChange={(v) => setAnswer(item.id, v)}
            disabled={disabled}
            result={result}
          />
          {result && (
            <ItemFeedback
              result={result}
              className="rounded-2xl border bg-surface px-4 pb-4"
            />
          )}
          {footer}
        </>
      }
    />
  );
}

export const les5Layout: TaskLayout = {
  component: Les5Layout,
  accepts: (task) =>
    task.items.length === 1 && task.items[0].type === "category",
};
