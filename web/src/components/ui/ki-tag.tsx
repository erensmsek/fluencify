import { Sparkles } from "lucide-react";

import { cn } from "@/lib/utils";

/**
 * "KI-Einschätzung" etiketi (Figma 05 · Bileşenler › KI-Einschätzung Tag).
 * Yapay zekâ puanı gösterilen her yerde zorunlu (proje kuralı). Kesikli çerçeve:
 * kesin sonuç değil, tahmin.
 */
export function KiTag({ label, className }: { label: string; className?: string }) {
  return (
    <span
      className={cn(
        "inline-flex w-fit items-center gap-1.5 rounded-full border border-dashed border-tdn-3 bg-primary-subtle py-1 pr-3 pl-2.5 text-label-s text-primary",
        className,
      )}
    >
      <Sparkles aria-hidden className="size-3.5" />
      {label}
    </span>
  );
}
