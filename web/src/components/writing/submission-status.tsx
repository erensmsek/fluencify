"use client";

import { cn } from "@/lib/utils";
import { CheckCircle2, CircleAlert, Loader2, RotateCcw } from "lucide-react";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import { errorKey } from "@/lib/writing-core";

import { useNow } from "./writing-timer";

export type Phase = "sending" | "queued" | "analyzing" | "done" | "failed";

const STEPS = ["sending", "queued", "analyzing"] as const;

/**
 * Gönderimden sonraki ilerleme: Abgegeben → Text wird geprüft … → Feedback wird erstellt …
 * Hata durumunda anlaşılır mesaj ve "Erneut senden" düğmesi gösterilir.
 */
export function SubmissionStatus({
  phase,
  errorCode,
  since,
  onResend,
  resending,
}: {
  phase: Phase;
  errorCode?: string | null;
  /** Gönderim zamanı (ISO); 60 sn'yi geçerse sabır notu gösterilir. */
  since?: string | null;
  onResend: () => void;
  resending?: boolean;
}) {
  const t = useTranslations("schreiben.status");
  const tf = useTranslations("schreiben.fehler");
  const now = useNow();
  const slow = !!since && now > 0 && now - Date.parse(since) > 60_000;

  if (phase === "failed") {
    return (
      <section role="alert" className="flex flex-col gap-3 rounded-2xl border border-error/40 bg-error-subtle p-5">
        <p className="inline-flex items-start gap-2 font-medium [&>svg]:text-error">
          <CircleAlert className="mt-0.5 size-4 shrink-0" />
          {tf(errorKey(errorCode))}
        </p>
        <p className="text-sm text-foreground/80">{t("textBleibt")}</p>
        <Button className="self-start" onClick={onResend} disabled={resending}>
          <RotateCcw />
          {resending ? t("wirdGesendet") : t("erneutSenden")}
        </Button>
      </section>
    );
  }

  const current = phase === "done" ? STEPS.length : STEPS.indexOf(phase);
  return (
    <section aria-live="polite" className="flex flex-col gap-3 rounded-2xl border bg-surface p-5">
      <ol className="flex flex-col gap-2">
        {STEPS.map((step, i) => {
          const state = i < current ? "done" : i === current ? "active" : "todo";
          return (
            <li
              key={step}
              className={cn(
                "inline-flex items-center gap-2 text-sm",
                state === "todo" && "text-muted-foreground",
                state === "active" && "font-medium",
              )}
            >
              {state === "done" ? (
                <CheckCircle2 className="size-4 text-success" />
              ) : state === "active" ? (
                <Loader2 className="size-4 animate-spin text-primary" />
              ) : (
                <span aria-hidden className="mx-1 size-2 rounded-full bg-border-strong" />
              )}
              {t(step)}
            </li>
          );
        })}
      </ol>
      {slow && phase !== "done" && <p className="text-sm text-muted-foreground">{t("dauertLaenger")}</p>}
    </section>
  );
}
