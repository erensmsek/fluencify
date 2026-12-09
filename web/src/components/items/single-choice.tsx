"use client";

import { cn } from "@/lib/utils";

import type { SingleChoiceItem } from "@/lib/tasks";

import { mark, type ItemProps } from "./types";

export function SingleChoice({
  item,
  value,
  onChange,
  disabled,
  result,
}: ItemProps<SingleChoiceItem, string>) {
  const solution = result?.solution as string | undefined;
  return (
    <fieldset className="flex flex-col gap-2" disabled={disabled}>
      {item.prompt && <legend className="mb-3 text-[15px] leading-[22px] font-medium">{item.prompt}</legend>}
      {item.options.map((o, i) => {
        const checked = value === o.id;
        const state = result
          ? o.id === solution
            ? mark.correct
            : checked
              ? mark.wrong
              : ""
          : "";
        return (
          <label
            key={o.id}
            className={cn(
              "flex cursor-pointer items-center gap-3 rounded-[10px] border bg-surface py-2.5 pr-3.5 pl-3 text-sm leading-5 transition-colors has-[:focus-visible]:ring-3 has-[:focus-visible]:ring-tinte-200",
              !result && checked && "border-primary bg-primary-subtle shadow-[inset_0_0_0_0.5px_var(--primary)]",
              !result && !checked && !disabled && "hover:border-border-strong hover:bg-subtle/60",
              state,
            )}
          >
            <input
              type="radio"
              name={`sc-${item.id}`}
              value={o.id}
              checked={checked}
              onChange={() => onChange(o.id)}
              className="size-[18px] shrink-0 accent-primary"
            />
            <span
              className={cn(
                "w-3 shrink-0 text-[13px] font-semibold text-muted-foreground",
                !result && checked && "text-primary",
              )}
            >
              {String.fromCharCode(65 + i)}
            </span>
            <span className="flex-1">{o.text}</span>
          </label>
        );
      })}
    </fieldset>
  );
}
