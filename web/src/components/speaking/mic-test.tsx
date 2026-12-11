"use client";

import { CheckCircle2, Mic } from "lucide-react";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { SPEECH_LEVEL } from "@/lib/recorder-core";

import { LevelMeter } from "./level-meter";
import { MicError } from "./mic-error";
import { Recorder } from "./recorder";
import { useRecorder } from "./use-recorder";

/**
 * Mikrofontest (P05-T02): izin, canlı seviye ("Wir hören Sie") ve 5 sn'lik deneme kaydı.
 * SOPI akışında (T06) oturumda bir kez, kayıttan önce gösterilir.
 */
export function MicTest({ onDone }: { onDone?: () => void }) {
  const t = useTranslations("aufnahme.test");
  const ta = useTranslations("aufnahme");
  const mic = useRecorder({ maxSeconds: 5 });
  const [heard, setHeard] = useState(false);
  if (!heard && mic.level >= SPEECH_LEVEL) setHeard(true);

  return (
    <section
      aria-labelledby="mikrofontest"
      className="flex flex-col gap-3 rounded-2xl border bg-surface px-5 py-4"
    >
      <h2 id="mikrofontest" className="font-heading text-lg font-semibold">
        {t("titel")}
      </h2>
      <p className="text-sm text-muted-foreground">{t("hinweis")}</p>
      {mic.status === "error" && mic.error && <MicError kind={mic.error} />}
      {mic.status === "ready" ? (
        <>
          <div className="flex items-center gap-3">
            <LevelMeter level={mic.level} label={ta("pegel")} />
            <p className="text-sm" aria-live="polite">
              {heard ? (
                <span className="inline-flex items-center gap-1 font-medium text-success">
                  <CheckCircle2 aria-hidden className="size-4" />
                  {t("gehoert")}
                </span>
              ) : (
                t("sprechenSie")
              )}
            </p>
          </div>
          <p className="text-sm text-muted-foreground">{t("probeHinweis")}</p>
          <Recorder maxSeconds={5} className="border-dashed" />
          {onDone && (
            <Button className="self-start" onClick={onDone} disabled={!heard}>
              {t("weiter")}
            </Button>
          )}
        </>
      ) : (
        <Button
          variant="outline"
          className="self-start"
          onClick={() => void mic.requestMic()}
          disabled={mic.status === "requesting"}
        >
          <Mic />
          {mic.status === "requesting" ? ta("erlaubnis") : t("starten")}
        </Button>
      )}
    </section>
  );
}
