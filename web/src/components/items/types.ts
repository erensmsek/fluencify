import type { Item, ItemResult } from "@/lib/tasks";

/** Tüm item bileşenlerinin ortak arayüzü (P02-T07). */
export type ItemProps<I extends Item, V> = {
  item: I;
  value: V | undefined;
  onChange: (value: V) => void;
  disabled?: boolean;
  /** Gönderimden sonra gelen sonuç: doğru/yanlış gösterimi için. */
  result?: ItemResult;
};

/** Doğru / yanlış / eksik (doğru ama seçilmemiş) durumları için ortak sınıflar. */
export const mark = {
  correct: "border-emerald-600 bg-emerald-50 text-emerald-950 dark:bg-emerald-950/40 dark:text-emerald-100",
  wrong: "border-red-600 bg-red-50 text-red-950 dark:bg-red-950/40 dark:text-red-100",
  missed: "border-dashed border-emerald-600",
} as const;

export function asRecord(v: unknown): Record<string, string> {
  return v && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, string>) : {};
}

export function asList(v: unknown): string[] {
  return Array.isArray(v) ? v.filter((x): x is string => typeof x === "string") : [];
}

export function countWords(text: string): number {
  return text.trim() ? text.trim().split(/\s+/).length : 0;
}
