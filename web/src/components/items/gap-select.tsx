"use client";

import { cn } from "@/lib/utils";
import { Check, X } from "lucide-react";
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
      {item.prompt && <p className="text-[15px] font-medium">{item.prompt}</p>}
      <p className="font-reading text-[17px] leading-[2.1] whitespace-pre-line">
        {parts.map((part, i) => {
          if (i % 2 === 0) return <Fragment key={i}>{part}</Fragment>;
          const gap = gaps.get(part);
          if (!gap) return null;
          const chosen = answers[gap.id] ?? "";
          const right = solution[gap.id];
          if (result) {
            const ok = chosen === right;
            const chosenText = gap.options.find((o) => o.id === chosen)?.text;
            return (
              <span key={i} className="mx-0.5 inline-flex items-baseline gap-1.5">
                <span
                  className={cn(
                    "inline-flex items-center gap-1.5 rounded-lg border py-1 pr-2 pl-2.5 text-base leading-tight font-semibold",
                    ok ? mark.correct : mark.wrong,
                  )}
                >
                  {chosenText ?? "—"}
                  {ok ? (
                    <Check aria-label={t("richtig")} className="size-3.5 text-success" />
                  ) : (
                    <X aria-label={t("falsch")} className="size-3.5 text-error" />
                  )}
                </span>
                {!ok && (
                  <span className={cn("rounded-lg border px-2 py-1 text-base leading-tight font-semibold", mark.missed)}>
                    {gap.options.find((o) => o.id === right)?.text}
                  </span>
                )}
              </span>
            );
          }
          return (
            <span key={i} className="inline-flex items-baseline gap-1">
              <select
                aria-label={t("luecke", { n: gap.n })}
                value={chosen}
                disabled={disabled}
                onChange={(e) => onChange({ ...answers, [gap.id]: e.target.value })}
                className={cn(
                  "mx-0.5 rounded-lg border border-border-strong bg-surface px-2 py-1 font-sans text-sm leading-tight outline-none focus-visible:border-primary focus-visible:ring-3 focus-visible:ring-tinte-200",
                  !chosen && "border-dashed",
                  chosen && "border-primary bg-primary-subtle",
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
            </span>
          );
        })}
      </p>
    </div>
  );
}
