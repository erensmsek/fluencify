"use client";

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";

import { asRecord, mark } from "@/components/items/types";
import { letter } from "@/lib/lesen-layout";
import { cn } from "@/lib/utils";
import type { ItemResult, MatchItem, Option } from "@/lib/tasks";

/**
 * Sağ paneldeki eşleştirme (LES-4 Sprachhandlungen, LES-6 Begriffspaar): üstte A–H seçenek
 * listesi, altında her hedef için bir seçim kutusu. Kullanılan seçenekler soluklaşır.
 */
export function MatchPanel({
  item,
  value,
  onChange,
  disabled,
  result,
  optionsTitle,
  selectLabel,
  renderTarget,
  selectRef,
}: {
  item: MatchItem;
  value: Record<string, string>;
  onChange: (value: Record<string, string>) => void;
  disabled: boolean;
  result?: ItemResult;
  optionsTitle: string;
  selectLabel: (n: number) => string;
  renderTarget: (target: Option, index: number) => ReactNode;
  selectRef?: (targetId: string, el: HTMLSelectElement | null) => void;
}) {
  const ti = useTranslations("items");
  const solution = asRecord(result?.solution);
  const used = new Set(Object.values(value).filter(Boolean));
  const headingId = `match-optionen-${item.id}`;

  return (
    <>
      <section
        aria-labelledby={headingId}
        className="rounded-2xl border bg-surface px-4 pt-4 pb-4"
      >
        <h2
          id={headingId}
          className="mb-2 text-[11px] font-semibold tracking-[1px] text-muted-foreground uppercase"
        >
          {optionsTitle}
        </h2>
        <ul className="flex flex-col gap-1 text-sm leading-5">
          {item.options.map((o, i) => (
            <li
              key={o.id}
              className={cn(
                "flex gap-2",
                used.has(o.id) && !result && "opacity-45",
              )}
            >
              <span className="w-4 shrink-0 font-semibold">{letter(i)}</span>
              <span>
                {o.text}
                {used.has(o.id) && (
                  <span className="sr-only"> ({ti("vergeben")})</span>
                )}
              </span>
            </li>
          ))}
        </ul>
      </section>

      <ol className="flex flex-col gap-2">
        {item.targets.map((target, i) => {
          const chosen = value[target.id] ?? "";
          const right = solution[target.id];
          return (
            <li
              key={target.id}
              className={cn(
                "flex flex-col gap-2 rounded-[10px] border bg-surface p-3",
                result && (chosen === right ? mark.correct : mark.wrong),
              )}
            >
              {renderTarget(target, i)}
              <div className="flex items-center gap-2">
                <select
                  ref={selectRef ? (el) => selectRef(target.id, el) : undefined}
                  aria-label={selectLabel(i + 1)}
                  value={chosen}
                  disabled={disabled}
                  onChange={(e) =>
                    onChange({ ...value, [target.id]: e.target.value })
                  }
                  className="w-full rounded-lg border border-border-strong bg-surface px-2 py-1.5 text-sm outline-none focus-visible:border-primary focus-visible:ring-3 focus-visible:ring-tinte-200"
                >
                  <option value="">{ti("auswaehlen")}</option>
                  {item.options.map((o, j) => (
                    <option key={o.id} value={o.id}>
                      {letter(j)} · {o.text}
                      {used.has(o.id) && o.id !== chosen
                        ? ` (${ti("vergeben")})`
                        : ""}
                    </option>
                  ))}
                </select>
                {result && chosen !== right && right && (
                  <span className="text-sm font-semibold whitespace-nowrap text-success">
                    → {letter(item.options.findIndex((o) => o.id === right))}
                  </span>
                )}
              </div>
            </li>
          );
        })}
      </ol>
    </>
  );
}

/** Hedef numarası rozeti (metindeki işaretlerle aynı). */
export function TargetNumber({ n }: { n: number }) {
  return (
    <span className="h-fit shrink-0 rounded-[4px] bg-primary px-1.5 text-[11px] leading-[18px] font-semibold text-primary-foreground">
      {n}
    </span>
  );
}
