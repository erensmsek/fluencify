"use client";

import { cn } from "@/lib/utils";
import { useTranslations } from "next-intl";

import { wordState, type WordTarget } from "@/lib/writing-core";

const COLORS = {
  empty: "text-muted-foreground",
  under: "text-warning",
  ok: "text-success",
  over: "text-error",
} as const;

const DOTS = {
  empty: "bg-muted-foreground/40",
  under: "bg-warning",
  ok: "bg-success",
  over: "bg-error",
} as const;

/** Kelime sayısı + hedef aralığı. Renk: altında sarı, aralıkta yeşil, üstünde kırmızı. */
export function WordCounter({ words, target, id }: { words: number; target: WordTarget; id?: string }) {
  const t = useTranslations("schreiben.woerter");
  const state = wordState(words, target);
  const goal =
    target.min != null && target.max != null
      ? t("bereich", { min: target.min, max: target.max })
      : target.min != null
        ? t("mindestens", { min: target.min })
        : target.max != null
          ? t("hoechstens", { max: target.max })
          : null;

  return (
    <p id={id} aria-live="polite" className={cn("inline-flex items-center gap-2 text-sm font-medium", COLORS[state])}>
      <span aria-hidden className={cn("size-2 rounded-full", DOTS[state])} />
      <span className="tabular-nums">{t("anzahl", { n: words })}</span>
      {goal && <span className="font-normal text-muted-foreground">· {goal}</span>}
      {state === "under" && <span className="font-normal">· {t("zuKurz")}</span>}
      {state === "over" && <span className="font-normal">· {t("zuLang")}</span>}
    </p>
  );
}
