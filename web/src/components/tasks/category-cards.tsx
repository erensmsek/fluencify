"use client";

import { Check } from "lucide-react";
import type { ReactNode } from "react";

import { asRecord, mark } from "@/components/items/types";
import { cn } from "@/lib/utils";
import type { CategoryItem, ItemResult, Option } from "@/lib/tasks";

import { TargetNumber } from "./match-panel";

/**
 * `category` item'ı kartlar halinde (LES-5, HOE-4): her ifade bir kart, altında kategori
 * düğmeleri (radyo grubu). 4 sütunlu tablo dar panele ve telefona sığmadığı için kart.
 */
export function CategoryCards({
  item,
  value,
  onChange,
  disabled,
  result,
  renderCategory,
}: {
  item: CategoryItem;
  value: Record<string, string>;
  onChange: (value: Record<string, string>) => void;
  disabled: boolean;
  result?: ItemResult;
  /** Düğme içeriği (ör. HOE-4'te kişi rozeti + ad); yoksa kategori metni. */
  renderCategory?: (category: Option) => ReactNode;
}) {
  const solution = asRecord(result?.solution);
  return (
    <ol className="flex flex-col gap-2">
      {item.statements.map((st, i) => {
        const chosen = value[st.id];
        return (
          <li
            key={st.id}
            className={cn(
              "flex flex-col gap-2.5 rounded-[10px] border bg-surface p-3",
              result &&
                (chosen === solution[st.id] ? mark.correct : mark.wrong),
            )}
          >
            <p
              className="flex gap-2 text-sm leading-5"
              id={`aussage-${item.id}-${st.id}`}
            >
              <TargetNumber n={i + 1} />
              <span>{st.text}</span>
            </p>
            <div
              role="radiogroup"
              aria-labelledby={`aussage-${item.id}-${st.id}`}
              className="flex flex-wrap gap-1.5"
            >
              {item.categories.map((c) => {
                const on = chosen === c.id;
                const isRight = !!result && solution[st.id] === c.id;
                return (
                  <button
                    key={c.id}
                    type="button"
                    role="radio"
                    aria-checked={on}
                    aria-label={c.text}
                    disabled={disabled}
                    onClick={() => onChange({ ...value, [st.id]: c.id })}
                    className={cn(
                      "inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[13px] font-medium outline-none focus-visible:ring-3 focus-visible:ring-tinte-200 disabled:cursor-default",
                      !result &&
                        (on
                          ? "border-primary bg-primary text-primary-foreground"
                          : "bg-surface hover:bg-subtle"),
                      result &&
                        on &&
                        !isRight &&
                        "border-error bg-error-subtle text-foreground",
                      isRight &&
                        "border-success bg-success-subtle text-foreground",
                    )}
                  >
                    {isRight && (
                      <Check aria-hidden className="size-3.5 text-success" />
                    )}
                    {renderCategory ? renderCategory(c) : c.text}
                  </button>
                );
              })}
            </div>
          </li>
        );
      })}
    </ol>
  );
}
