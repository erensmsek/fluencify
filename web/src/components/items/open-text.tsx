"use client";

import { cn } from "@/lib/utils";
import { useTranslations } from "next-intl";
import { useId } from "react";

import { Textarea } from "@/components/ui/textarea";
import type { OpenTextItem } from "@/lib/tasks";

import { countWords, type ItemProps } from "./types";

/** Serbest yazma. Otomatik puanlanmaz; KI-Einschätzung P04'te gelir. */
export function OpenText({ item, value, onChange, disabled, result }: ItemProps<OpenTextItem, string>) {
  const t = useTranslations("items");
  const id = useId();
  const text = value ?? "";
  const words = countWords(text);
  const outside =
    (item.min_words != null && words > 0 && words < item.min_words) ||
    (item.max_words != null && words > item.max_words);

  return (
    <div className="flex flex-col gap-2">
      {item.prompt && (
        <label htmlFor={id} className="font-medium">
          {item.prompt}
        </label>
      )}
      <Textarea
        id={id}
        value={text}
        disabled={disabled}
        rows={12}
        lang="de"
        placeholder={t("textPlatzhalter")}
        onChange={(e) => onChange(e.target.value)}
        className="min-h-60"
      />
      <p className={cn("text-xs text-muted-foreground", outside && "text-amber-700 dark:text-amber-400")}>
        {t("woerter", { n: words })}
        {item.min_words != null && item.max_words != null &&
          ` · ${t("empfohlen", { min: item.min_words, max: item.max_words })}`}
      </p>
      {result && <p className="rounded-lg bg-muted p-3 text-sm">{t("kiFolgt")}</p>}
    </div>
  );
}
