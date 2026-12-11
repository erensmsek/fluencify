"use client";

import { cn } from "@/lib/utils";
import { useTranslations } from "next-intl";

import type { TextSelectItem } from "@/lib/tasks";

import { asList, mark, type ItemProps } from "./types";

/** Metinde cümle/kelime işaretleme. Fazla işaret puan düşürür (02 §5). */
export function TextSelect({
  item,
  value,
  onChange,
  disabled,
  result,
}: ItemProps<TextSelectItem, string[]>) {
  const t = useTranslations("items");
  const selected = new Set(value ?? []);
  const solution = new Set(asList(result?.solution));

  function toggle(id: string) {
    const next = new Set(selected);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    onChange([...next]);
  }

  return (
    <div className="flex flex-col gap-3">
      {item.prompt && <p className="font-medium">{item.prompt}</p>}
      <p className="leading-loose">
        {item.segments.map((s) => {
          if (!s.selectable) return <span key={s.id}>{s.text} </span>;
          const on = selected.has(s.id);
          const state = result
            ? on
              ? solution.has(s.id)
                ? mark.correct
                : mark.wrong
              : solution.has(s.id)
                ? mark.missed
                : "border-transparent"
            : on
              ? "border-primary bg-primary/10"
              : "border-transparent hover:bg-subtle";
          return (
            <span key={s.id}>
              <button
                type="button"
                aria-pressed={on}
                disabled={disabled}
                onClick={() => toggle(s.id)}
                className={cn(
                  "rounded border px-0.5 text-left outline-none focus-visible:ring-3 focus-visible:ring-ring/50 disabled:cursor-default",
                  state,
                )}
              >
                {s.text}
              </button>{" "}
            </span>
          );
        })}
      </p>
      <p className="text-sm text-muted-foreground" aria-live="polite">
        {t("markiert", { n: selected.size, max: item.select_count })}
      </p>
      {/* Fazla işaret puan düşürür (doğru − fazla); öğrenci bunu göndermeden önce bilmeli (P03-T02). */}
      {!result && selected.size > item.select_count && (
        <p
          role="alert"
          className="rounded-lg bg-warning-subtle px-3 py-2 text-sm text-foreground"
        >
          {t("zuVieleMarkiert", { max: item.select_count })}
        </p>
      )}
    </div>
  );
}
