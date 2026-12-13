"use client";

import { HoerenFrame } from "./hoeren-parts";
import { ItemCard } from "./layout-parts";
import type { LayoutProps, TaskLayout } from "./types";

/** HOE-6 Multiple-Choice: ses üstte, 5 soru altta; gönderimden sonra işaretli transkript. */
function Hoe6Layout(props: LayoutProps) {
  const { task, answers, setAnswer, disabled, results } = props;
  return (
    <HoerenFrame {...props}>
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
        />
      ))}
    </HoerenFrame>
  );
}

export const hoe6Layout: TaskLayout = {
  component: Hoe6Layout,
  accepts: (task) => task.stimulus.some((s) => s.kind === "audio" && s.src),
};
