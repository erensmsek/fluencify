import { cn } from "@/lib/utils";

/**
 * Seviye rozeti (Figma 05 · Bileşenler › Level Badge). A1 → C1 Tinte tonunda koyulaşır
 * (Crescendo motifi: seviye yükseldikçe ses güçlenir).
 */
const LEVEL_CLASS: Record<string, string> = {
  A1: "bg-tinte-100 text-tinte-900",
  A2: "bg-tinte-200 text-tinte-900",
  B1: "bg-tinte-300 text-graphit-900",
  B2: "bg-tinte-500 text-white",
  C1: "bg-tinte-700 text-white",
};

export function LevelBadge({ level, size = "md", className }: { level: string; size?: "sm" | "md"; className?: string }) {
  return (
    <span
      className={cn(
        "inline-flex shrink-0 items-center justify-center font-medium",
        size === "md" ? "size-9 rounded-[10px] text-sm" : "size-6 rounded-md text-[11px]",
        LEVEL_CLASS[level] ?? "bg-subtle text-foreground",
        className,
      )}
    >
      {level}
    </span>
  );
}
