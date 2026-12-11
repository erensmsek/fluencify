"use client";

import { Circle, Mic, RotateCcw, Square } from "lucide-react";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import { formatClock } from "@/lib/recorder-core";
import { cn } from "@/lib/utils";

import { LevelMeter } from "./level-meter";
import { MicError } from "./mic-error";
import { useRecorder, type Recording } from "./use-recorder";

/**
 * Kayıt bileşeni (P05-T02): başlat/durdur, süre ve seviye, `maxSeconds` dolunca otomatik durma.
 * Alıştırma modunda (`allowRetake`) kayıt dinlenir ve "Neu aufnehmen" ile tekrarlanır.
 * Yükleme (P05-T03) `onRecorded` ile dışarıda yapılır. SOPI akışı (T06) bunu kullanacak.
 */
export function Recorder({
  maxSeconds,
  allowRetake = true,
  onRecorded,
  onReset,
  className,
}: {
  maxSeconds: number;
  allowRetake?: boolean;
  onRecorded?: (rec: Recording) => void;
  onReset?: () => void;
  className?: string;
}) {
  const t = useTranslations("aufnahme");
  const r = useRecorder({ maxSeconds, onRecorded });
  const progress = Math.min(1, r.elapsed / maxSeconds);
  const remaining = maxSeconds - r.elapsed;

  return (
    <div
      className={cn(
        "flex flex-col gap-3 rounded-2xl border bg-surface px-5 py-4",
        className,
      )}
    >
      {r.status === "error" && r.error && <MicError kind={r.error} />}

      {r.status === "recording" ? (
        <div className="flex flex-col gap-3">
          <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
            <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-error">
              <Circle aria-hidden className="size-3 animate-pulse fill-error" />
              {t("laeuft")}
            </span>
            <span className="font-heading text-lg tabular-nums" aria-live="off">
              {formatClock(r.elapsed)}{" "}
              <span className="text-muted-foreground">
                / {formatClock(maxSeconds)}
              </span>
            </span>
            <LevelMeter
              level={r.level}
              label={t("pegel")}
              className="ml-auto"
            />
          </div>
          <div
            role="progressbar"
            aria-label={t("restzeit", { zeit: formatClock(remaining) })}
            aria-valuemin={0}
            aria-valuemax={maxSeconds}
            aria-valuenow={Math.round(r.elapsed)}
            className="h-1.5 overflow-hidden rounded-full bg-subtle"
          >
            <div
              className="h-full rounded-full bg-error transition-[width]"
              style={{ width: `${progress * 100}%` }}
            />
          </div>
          <Button variant="outline" className="self-start" onClick={r.stop}>
            <Square className="fill-current" />
            {t("beenden")}
          </Button>
        </div>
      ) : r.status === "recorded" && r.recording ? (
        <div className="flex flex-col gap-3">
          <p className="text-sm text-muted-foreground">
            {t("fertig", { dauer: formatClock(r.recording.durationMs / 1000) })}
          </p>
          {allowRetake && (
            <>
              <audio
                controls
                src={r.recording.url}
                className="w-full"
                aria-label={t("anhoeren")}
              />
              <Button
                variant="outline"
                className="self-start"
                onClick={() => {
                  r.reset();
                  onReset?.();
                }}
              >
                <RotateCcw />
                {t("neu")}
              </Button>
            </>
          )}
        </div>
      ) : (
        <div className="flex flex-wrap items-center gap-3">
          <Button
            onClick={() => void r.start()}
            disabled={r.status === "requesting"}
          >
            <Mic />
            {r.status === "requesting" ? t("erlaubnis") : t("starten")}
          </Button>
          <span className="text-sm text-muted-foreground">
            {t("maximal", { zeit: formatClock(maxSeconds) })}
          </span>
          {r.status === "ready" && (
            <LevelMeter
              level={r.level}
              label={t("pegel")}
              className="ml-auto"
            />
          )}
        </div>
      )}
    </div>
  );
}
