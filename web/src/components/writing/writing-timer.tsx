"use client";

import { cn } from "@/lib/utils";
import { Timer, TimerOff } from "lucide-react";
import { useTranslations } from "next-intl";
import { useEffect, useRef, useSyncExternalStore } from "react";

import { Button } from "@/components/ui/button";
import { formatClock, remainingSeconds } from "@/lib/writing-core";

// Saniyede bir güncellenen ortak saat (useSyncExternalStore). Render sırasında Date.now()
// çağırmamak için: React kuralları render'ın saf olmasını ister.
let now = 0;
let interval: ReturnType<typeof setInterval> | undefined;
const listeners = new Set<() => void>();

function subscribe(cb: () => void) {
  listeners.add(cb);
  if (!interval) {
    now = Date.now();
    interval = setInterval(() => {
      now = Date.now();
      listeners.forEach((l) => l());
    }, 1000);
  }
  return () => {
    listeners.delete(cb);
    if (listeners.size === 0 && interval) {
      clearInterval(interval);
      interval = undefined;
    }
  };
}

function getSnapshot() {
  if (!now) now = Date.now();
  return now;
}

export function useNow(): number {
  return useSyncExternalStore(subscribe, getSnapshot, () => 0);
}

type Props = {
  workSeconds: number;
  startedAt: number | null;
  /** Sınav modunda süre zorunludur ve bitince metin otomatik gönderilir (P06). */
  mode: "practice" | "exam";
  onStart: () => void;
  onStop: () => void;
  onExpire: () => void;
};

/** Alıştırmada isteğe bağlı, sınavda zorunlu geri sayım. */
export function WritingTimer({ workSeconds, startedAt, mode, onStart, onStop, onExpire }: Props) {
  const t = useTranslations("schreiben.zeit");
  const current = useNow();
  const running = startedAt != null;
  const left = running && current ? remainingSeconds(startedAt, workSeconds, current) : workSeconds;
  const expired = running && current > 0 && left === 0;
  const fired = useRef(false);

  useEffect(() => {
    if (expired && mode === "exam" && !fired.current) {
      fired.current = true;
      onExpire();
    }
  }, [expired, mode, onExpire]);

  if (!running) {
    return (
      <Button type="button" variant="outline" size="sm" onClick={onStart}>
        <Timer />
        {t("starten", { n: Math.round(workSeconds / 60) })}
      </Button>
    );
  }

  const warn = left <= 5 * 60;
  return (
    <div className="flex flex-wrap items-center gap-2">
      <p
        role="timer"
        aria-label={t("verbleibend")}
        className={cn(
          "inline-flex items-center gap-2 rounded-[10px] bg-subtle py-2 pr-3.5 pl-3 text-lg leading-[1.35] font-semibold tracking-[-0.2px] tabular-nums",
          (warn || expired) && "bg-error-subtle text-error",
        )}
      >
        <Timer className="size-[18px]" />
        {expired ? t("abgelaufen") : formatClock(left)}
      </p>
      {mode === "practice" && (
        <Button type="button" variant="ghost" size="sm" onClick={onStop}>
          <TimerOff />
          {t("stoppen")}
        </Button>
      )}
    </div>
  );
}
