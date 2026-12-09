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
          "inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 font-mono text-sm tabular-nums",
          warn && "border-amber-500 text-amber-700 dark:text-amber-400",
          expired && "border-red-600 text-red-700 dark:text-red-400",
        )}
      >
        <Timer className="size-4" />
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
