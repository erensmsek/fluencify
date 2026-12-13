"use client";

import { HoerenFrame } from "./hoeren-parts";
import { ItemCard } from "./layout-parts";
import type { LayoutProps, TaskLayout } from "./types";

/**
 * HOE-7 Laut- und Schriftbild abgleichen: ses üstte, yazılı metin altta; kayıtta geçmeyen
 * kelimeler tıklanır (`text_select`, kelime başına bir segment).
 */
function Hoe7Layout(props: LayoutProps) {
  const { task, answers, setAnswer, disabled, results } = props;
  const item = task.items[0];
  return (
    <HoerenFrame {...props}>
      <ItemCard
        item={item}
        index={0}
        showIndex={false}
        value={answers[item.id]}
        onChange={(v) => setAnswer(item.id, v)}
        disabled={disabled}
        result={results.get(item.id)}
        className="font-reading text-[17px]"
      />
    </HoerenFrame>
  );
}

export const hoe7Layout: TaskLayout = {
  component: Hoe7Layout,
  accepts: (task) =>
    task.items.length === 1 &&
    task.items[0].type === "text_select" &&
    task.stimulus.some((s) => s.kind === "audio" && s.src),
};
