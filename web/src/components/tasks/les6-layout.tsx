"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";

import { asRecord } from "@/components/items/types";
import type { MatchItem } from "@/lib/tasks";

import { ItemFeedback } from "./item-feedback";
import { SplitLayout, type Pane } from "./layout-parts";
import { NumberedText } from "./les3-layout";
import { MatchPanel, TargetNumber } from "./match-panel";
import type { LayoutProps, TaskLayout } from "./types";

/**
 * LES-6 Aussagen einem Begriffspaar zuordnen: metin solda, sağda 8 seçenek (kavram çiftinin
 * kutupları) ve 4 ifade için seçim kutusu.
 */
function Les6Layout({
  task,
  answers,
  setAnswer,
  disabled,
  results,
  renderStimulus,
  footer,
}: LayoutProps) {
  const t = useTranslations("lesen");
  const item = task.items[0] as MatchItem;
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
          <MatchPanel
            item={item}
            value={asRecord(answers[item.id])}
            onChange={(v) => setAnswer(item.id, v)}
            disabled={disabled}
            result={result}
            optionsTitle={t("begriffe")}
            selectLabel={(n) => t("begriffFuer", { n })}
            renderTarget={(target, i) => (
              <p className="flex gap-2 text-sm leading-5">
                <TargetNumber n={i + 1} />
                <span>{target.text}</span>
              </p>
            )}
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

export const les6Layout: TaskLayout = {
  component: Les6Layout,
  accepts: (task) => task.items.length === 1 && task.items[0].type === "match",
};
