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
      {item.prompt && <legend className="mb-2 font-medium">{item.prompt}</legend>}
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
              "flex cursor-pointer items-start gap-3 rounded-lg border p-3 transition-colors has-[:focus-visible]:ring-3 has-[:focus-visible]:ring-ring/50",
              !result && checked && "border-primary bg-muted",
              !result && !disabled && "hover:bg-muted/60",
              state,
            )}
          >
            <input
              type="radio"
              name={`sc-${item.id}`}
              value={o.id}
              checked={checked}
              onChange={() => onChange(o.id)}
              className="mt-1 size-4 accent-primary"
            />
            <span>
              <span className="mr-2 font-semibold">{String.fromCharCode(65 + i)}</span>
              {o.text}
            </span>
          </label>
        );
      })}
    </fieldset>
  );
}
