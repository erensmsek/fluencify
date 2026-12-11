"use client";

import { useState } from "react";

import { ItemCard, SplitLayout, type Pane } from "./layout-parts";
import { NumberedText } from "./les3-layout";
import type { LayoutProps, TaskLayout } from "./types";

/**
 * LES-7 Fehler in Zusammenfassung erkennen: metin ve grafik solda, özet sağda. Özet cümleleri
 * tıklanarak işaretlenir (`text_select`); fazla işarette uyarı TextSelect bileşeninde.
 */
function Les7Layout({
  task,
  answers,
  setAnswer,
  disabled,
  results,
  renderStimulus,
  footer,
}: LayoutProps) {
  const [pane, setPane] = useState<Pane>("text");
  const item = task.items[0];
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
          <ItemCard
            item={item}
            index={0}
            showIndex={false}
            value={answers[item.id]}
            onChange={(v) => setAnswer(item.id, v)}
            disabled={disabled}
            result={results.get(item.id)}
            className="px-4 pt-4 pb-4"
          />
          {footer}
        </>
      }
    />
  );
}

export const les7Layout: TaskLayout = {
  component: Les7Layout,
  accepts: (task) =>
    task.items.length === 1 && task.items[0].type === "text_select",
};
