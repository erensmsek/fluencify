"use client";

import { cn } from "@/lib/utils";

/** Mikrofon seviyesi: 12 çubuk, konuşma düzeyinde yeşil. */
export function LevelMeter({
  level,
  label,
  className,
}: {
  level: number;
  label: string;
  className?: string;
}) {
  const bars = 12;
  const lit = Math.round(level * bars);
  return (
    <div
      role="meter"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(level * 100)}
      className={cn("flex h-6 items-end gap-[3px]", className)}
    >
      {Array.from({ length: bars }, (_, i) => (
        <span
          key={i}
          className={cn(
            "w-1.5 rounded-sm transition-colors duration-75",
            i < lit
              ? i >= bars - 2
                ? "bg-warning"
                : "bg-success"
              : "bg-subtle",
          )}
          style={{ height: `${30 + (i / (bars - 1)) * 70}%` }}
        />
      ))}
    </div>
  );
}
