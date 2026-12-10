import { cn } from "@/lib/utils";

/**
 * Kriter satırı (Figma 05 · Bileşenler › Criterion Row): ad + "4 / 5", 8 px çubuk, kısa açıklama.
 */
export function CriterionRow({
  name,
  score,
  max = 5,
  hint,
  scoreLabel,
  className,
}: {
  name: string;
  score: number;
  max?: number;
  hint?: string;
  /** Ekran okuyucu için puan metni (ör. "4 von 5 Punkten"). */
  scoreLabel: string;
  className?: string;
}) {
  const ratio = Math.max(0, Math.min(1, score / max));
  return (
    <div className={cn("flex flex-col gap-2", className)}>
      <div className="flex items-baseline justify-between gap-2">
        <h3 className="text-[15px] font-medium">{name}</h3>
        <span className="text-sm font-semibold text-primary tabular-nums" aria-label={scoreLabel}>
          {score} / {max}
        </span>
      </div>
      <span aria-hidden className="block h-2 overflow-hidden rounded bg-subtle">
        <span className="block h-full rounded bg-primary" style={{ width: `${ratio * 100}%` }} />
      </span>
      {hint && <p className="text-[13px] leading-[1.45] text-muted-foreground">{hint}</p>}
    </div>
  );
}
