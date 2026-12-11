"use client";

import { Info } from "lucide-react";
import { useTranslations } from "next-intl";

import { MicTest } from "@/components/speaking/mic-test";
import { Recorder } from "@/components/speaking/recorder";
import type { SpeechItem } from "@/lib/tasks";

import type { ItemProps } from "./types";

// Yükleme sınırı (P05-T03: ≤ 3 dk). Göreve özgü süre SOPI akışında (T06) `answer_seconds`'tan gelir.
const MAX_SECONDS = 180;

/**
 * Konuşma item'ı: Mikrofontest + kayıt (P05-T02). Değerlendirme (STT + KI) P05-T03…T05 ile gelir;
 * o zamana kadar kayıt yalnızca tarayıcıda dinlenir, gönderilmez.
 */
export function Speech({ item }: ItemProps<SpeechItem, never>) {
  const t = useTranslations("items");
  return (
    <div className="flex flex-col gap-3">
      {item.prompt && <p className="font-medium">{item.prompt}</p>}
      <details className="rounded-xl border px-4 py-2 text-sm">
        <summary className="cursor-pointer py-1 font-medium">
          {t("mikrofonPruefen")}
        </summary>
        <div className="pt-2 pb-2">
          <MicTest />
        </div>
      </details>
      <Recorder maxSeconds={MAX_SECONDS} />
      <p className="flex items-start gap-2 text-sm text-muted-foreground">
        <Info aria-hidden className="mt-0.5 size-4 shrink-0" />
        {t("aufnahmeLokal")}
      </p>
    </div>
  );
}
