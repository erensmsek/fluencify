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

/** Doğru / yanlış / eksik (doğru ama seçilmemiş) durumları için ortak sınıflar (Figma 30:170, 30:208, 30:213). */
export const mark = {
  correct: "border-success bg-success-subtle text-foreground",
  wrong: "border-error bg-error-subtle text-foreground",
  missed: "border-dashed border-success text-success",
} as const;

export function asRecord(v: unknown): Record<string, string> {
  return v && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, string>) : {};
}

export function asList(v: unknown): string[] {
  return Array.isArray(v) ? v.filter((x): x is string => typeof x === "string") : [];
}

// Kelime sayımı yazma ekranıyla (P04-T06) ortak.
export { countWords } from "@/lib/writing-core";
