"use client";

import { MicOff } from "lucide-react";
import { useTranslations } from "next-intl";
import { useSyncExternalStore } from "react";

import { browserFamily, type MicErrorKind } from "@/lib/recorder-core";

const subscribe = () => () => {};

/** Mikrofon açılamadığında Almanca, tarayıcıya göre yönlendirme. */
export function MicError({ kind }: { kind: MicErrorKind }) {
  const t = useTranslations("aufnahme.fehler");
  // Sunucu çiziminde userAgent yok: "other" metni gösterilir.
  const browser = useSyncExternalStore(
    subscribe,
    () => browserFamily(navigator.userAgent),
    () => "other" as const,
  );
  return (
    <div
      role="alert"
      className="flex gap-3 rounded-xl border border-error/40 bg-error-subtle px-4 py-3 text-sm"
    >
      <MicOff aria-hidden className="mt-0.5 size-4 shrink-0 text-error" />
      <div className="flex flex-col gap-1">
        <p className="font-semibold">{t(`${kind}.titel`)}</p>
        <p>{kind === "denied" ? t(`denied.${browser}`) : t(`${kind}.text`)}</p>
      </div>
    </div>
  );
}
