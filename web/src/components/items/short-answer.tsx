"use client";

import { cn } from "@/lib/utils";
import { useTranslations } from "next-intl";
import { useId } from "react";

import { Input } from "@/components/ui/input";
import type { ShortAnswerItem } from "@/lib/tasks";

import { asList, countWords, mark, type ItemProps } from "./types";

export function ShortAnswer({
  item,
  value,
  onChange,
  disabled,
  result,
}: ItemProps<ShortAnswerItem, string>) {
  const t = useTranslations("items");
  const id = useId();
  const text = value ?? "";
  const words = countWords(text);
  const tooLong = item.max_words != null && words > item.max_words;
  const solution = asList(result?.solution);
  const state = result ? (result.is_correct ? mark.correct : mark.wrong) : "";

  return (
    <div className="flex flex-col gap-2">
      {item.prompt && (
        <label htmlFor={id} className="font-medium">
          {item.prompt}
        </label>
      )}
      <Input
        id={id}
        value={text}
        disabled={disabled}
        placeholder={t("antwortPlatzhalter")}
        autoComplete="off"
        spellCheck={false}
        onChange={(e) => onChange(e.target.value)}
        aria-invalid={tooLong || undefined}
        className={cn(state)}
      />
      {item.max_words != null && (
        <p className={cn("text-xs text-muted-foreground", tooLong && "text-destructive")}>
          {t("woerter", { n: words })} · {t("maxWoerter", { n: item.max_words })}
        </p>
      )}
      {result && !result.is_correct && solution.length > 0 && (
        <p className="text-sm">
          <span className="font-medium">{t("moeglicheAntworten")}:</span> {solution.join(" · ")}
        </p>
      )}
    </div>
  );
}
