"use client";

import { cn } from "@/lib/utils";
import { useTranslations } from "next-intl";
import { Fragment } from "react";

import type { GapSelectItem } from "@/lib/tasks";

import { asRecord, mark, type ItemProps } from "./types";

const MARKER = /\{\{\s*([a-zA-Z0-9_-]+)\s*\}\}/g;

export function GapSelect({
  item,
  value,
  onChange,
  disabled,
  result,
}: ItemProps<GapSelectItem, Record<string, string>>) {
  const t = useTranslations("items");
  const answers = value ?? {};
  const solution = asRecord(result?.solution);
  const gaps = new Map(item.gaps.map((g, i) => [g.id, { ...g, n: i + 1 }]));
  const parts = item.text.split(MARKER); // [metin, gapId, metin, gapId, ...]

  return (
    <div className="flex flex-col gap-3">
      {item.prompt && <p className="font-medium">{item.prompt}</p>}
      <p className="leading-loose whitespace-pre-line">
        {parts.map((part, i) => {
          if (i % 2 === 0) return <Fragment key={i}>{part}</Fragment>;
          const gap = gaps.get(part);
          if (!gap) return null;
          const chosen = answers[gap.id] ?? "";
          const right = solution[gap.id];
          const state = result ? (chosen === right ? mark.correct : mark.wrong) : "";
          return (
            <span key={i} className="inline-flex items-baseline gap-1">
              <select
                aria-label={t("luecke", { n: gap.n })}
                value={chosen}
                disabled={disabled}
                onChange={(e) => onChange({ ...answers, [gap.id]: e.target.value })}
                className={cn(
                  "mx-0.5 rounded-md border bg-background px-1.5 py-0.5 text-sm outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
                  !chosen && !result && "border-dashed",
                  state,
                )}
              >
                <option value="">
                  {gap.n} · {t("auswaehlen")}
                </option>
                {gap.options.map((o) => (
                  <option key={o.id} value={o.id}>
                    {o.text}
                  </option>
                ))}
              </select>
              {result && chosen !== right && (
                <span className="text-sm font-medium text-emerald-700 dark:text-emerald-400">
                  → {gap.options.find((o) => o.id === right)?.text}
                </span>
              )}
            </span>
          );
        })}
      </p>
    </div>
  );
}
