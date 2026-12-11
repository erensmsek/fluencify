"use client";

import { CheckCircle2, CircleAlert, XCircle } from "lucide-react";
import { useTranslations } from "next-intl";

import { cn } from "@/lib/utils";
import type { ItemResult } from "@/lib/tasks";

/** Gönderimden sonra item'ın sonucu: doğru/kısmen/yanlış, puan, açıklama. */
export function ItemFeedback({
  result,
  className,
}: {
  result: ItemResult;
  className?: string;
}) {
  const t = useTranslations("aufgabe.ergebnis");
  if (!result.auto_scored) return null;
  const state = result.is_correct
    ? "richtig"
    : result.points > 0
      ? "teilweise"
      : "falsch";
  const Icon =
    state === "richtig"
      ? CheckCircle2
      : state === "teilweise"
        ? CircleAlert
        : XCircle;
  return (
    <div
      className={cn(
        "mt-1 flex flex-col gap-2 border-t pt-4 text-sm",
        className,
      )}
    >
      <p
        className={cn(
          "inline-flex items-center gap-1.5 font-semibold",
          state === "richtig" && "text-success",
          state === "teilweise" && "text-warning",
          state === "falsch" && "text-error",
        )}
      >
        <Icon className="size-4" />
        {t(state)}
        {result.max_points > 1 && (
          <span className="font-normal text-muted-foreground">
            ·{" "}
            {t("punkteItem", { points: result.points, max: result.max_points })}
          </span>
        )}
      </p>
      {result.needs_review && <p className="text-warning">{t("pruefen")}</p>}
      {result.explanation && (
        <p className="leading-[21px]">
          <span className="font-medium">{t("erklaerung")}:</span>{" "}
          {result.explanation}
        </p>
      )}
    </div>
  );
}
