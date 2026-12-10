"use client";

import { Mic } from "lucide-react";
import { useTranslations } from "next-intl";

import type { SpeechItem } from "@/lib/tasks";

import type { ItemProps } from "./types";

/** Konuşma kaydı P05'te gelir; şimdilik yalnızca bilgi gösterilir. */
export function Speech({ item }: ItemProps<SpeechItem, never>) {
  const t = useTranslations("items");
  return (
    <div className="flex flex-col gap-2">
      {item.prompt && <p className="font-medium">{item.prompt}</p>}
      <div className="flex items-start gap-3 rounded-xl border border-dashed border-border-strong p-4 text-sm text-muted-foreground">
        <Mic className="mt-0.5 size-4 shrink-0" />
        <p>{t("aufnahmeBald")}</p>
      </div>
    </div>
  );
}
