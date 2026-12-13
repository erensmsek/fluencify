"use client";

import { useTranslations } from "next-intl";

import { asRecord } from "@/components/items/types";
import { initials } from "@/lib/hoeren-layout";
import { cn } from "@/lib/utils";
import type { CategoryItem } from "@/lib/tasks";

import { CategoryCards } from "./category-cards";
import { HoerenFrame } from "./hoeren-parts";
import { ItemFeedback } from "./item-feedback";
import type { LayoutProps, TaskLayout } from "./types";

// Kişi rozetlerinin renkleri (tasarım sistemi beceri renkleri, sırayla).
const AVATAR = [
  "bg-lesen-subtle text-lesen",
  "bg-hoeren-subtle text-hoeren",
  "bg-schreiben-subtle text-schreiben",
  "bg-sprechen-subtle text-sprechen",
];

function Avatar({
  name,
  index,
  size = "sm",
}: {
  name: string;
  index: number;
  size?: "sm" | "lg";
}) {
  return (
    <span
      aria-hidden
      className={cn(
        "inline-flex shrink-0 items-center justify-center rounded-full font-semibold",
        AVATAR[index % AVATAR.length],
        size === "lg" ? "size-11 text-sm" : "size-5 text-[9px]",
      )}
    >
      {initials(name)}
    </span>
  );
}

/**
 * HOE-4 Aussagen Personen zuordnen: ses üstte (demoda video yerine), konuşan kişiler rozetleriyle,
 * altında 6 ifade kartı; her kartta kişi düğmeleri (`category`).
 */
function Hoe4Layout(props: LayoutProps) {
  const t = useTranslations("hoeren");
  const { task, answers, setAnswer, disabled, results } = props;
  const item = task.items[0] as CategoryItem;
  const result = results.get(item.id);
  const index = new Map(item.categories.map((c, i) => [c.id, i]));

  return (
    <HoerenFrame {...props}>
      <section
        aria-labelledby="hoe4-personen"
        className="rounded-2xl border bg-surface px-5 pt-4 pb-5"
      >
        <h2
          id="hoe4-personen"
          className="mb-3 text-[11px] font-semibold tracking-[1px] text-muted-foreground uppercase"
        >
          {t("personen")}
        </h2>
        <ul className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          {item.categories.map((c, i) => (
            <li key={c.id} className="flex items-center gap-2.5">
              <Avatar name={c.text} index={i} size="lg" />
              <span className="text-sm leading-5 font-medium">{c.text}</span>
            </li>
          ))}
        </ul>
      </section>
      {item.prompt && <p className="text-[15px] font-medium">{item.prompt}</p>}
      <CategoryCards
        item={item}
        value={asRecord(answers[item.id])}
        onChange={(v) => setAnswer(item.id, v)}
        disabled={disabled}
        result={result}
        renderCategory={(c) => (
          <>
            <Avatar name={c.text} index={index.get(c.id) ?? 0} />
            {c.text}
          </>
        )}
      />
      {result && (
        <ItemFeedback
          result={result}
          className="rounded-2xl border bg-surface px-4 pb-4"
        />
      )}
    </HoerenFrame>
  );
}

export const hoe4Layout: TaskLayout = {
  component: Hoe4Layout,
  accepts: (task) =>
    task.items.length === 1 && task.items[0].type === "category",
};
