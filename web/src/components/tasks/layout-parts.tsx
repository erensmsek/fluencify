"use client";

// Görev düzenlerinin ortak parçaları (P03-T01).

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";

import { ItemView } from "@/components/items/item-view";
import { cn } from "@/lib/utils";
import type { Item, ItemResult } from "@/lib/tasks";

import { ItemFeedback } from "./item-feedback";

/** Tek item kartı: "Aufgabe n" etiketi, item bileşeni ve gönderimden sonra geri bildirim. */
export function ItemCard({
  item,
  index,
  showIndex,
  value,
  onChange,
  disabled,
  result,
  className,
}: {
  item: Item;
  index: number;
  showIndex: boolean;
  value: unknown;
  onChange: (value: unknown) => void;
  disabled: boolean;
  result?: ItemResult;
  className?: string;
}) {
  const t = useTranslations("aufgabe");
  return (
    <section
      aria-label={t("frage", { n: index + 1 })}
      className={cn(
        "flex flex-col gap-3 rounded-2xl border bg-surface px-5 pt-[18px] pb-5",
        className,
      )}
    >
      {showIndex && (
        <p className="text-[11px] font-semibold tracking-[1px] text-muted-foreground uppercase">
          {t("frage", { n: index + 1 })}
        </p>
      )}
      <ItemView
        item={item}
        value={value}
        onChange={onChange}
        disabled={disabled}
        result={result}
      />
      {result && <ItemFeedback result={result} />}
    </section>
  );
}

/** Okuma metni kartı (Literata). */
export function ReadingCard({
  title,
  eyebrow,
  children,
  className,
}: {
  title?: string | null;
  eyebrow?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  return (
    <article
      className={cn(
        "flex flex-col gap-3.5 rounded-2xl border bg-surface px-5 pt-6 pb-7 md:px-7",
        className,
      )}
    >
      {eyebrow && (
        <p className="inline-flex items-center gap-1.5 text-[11px] font-semibold tracking-[1px] text-muted-foreground uppercase">
          {eyebrow}
        </p>
      )}
      {title && (
        <h2 className="font-reading text-[21px] leading-snug font-semibold">
          {title}
        </h2>
      )}
      {children}
    </article>
  );
}

export type Pane = "text" | "fragen";

/**
 * Mobilde (< lg) metin ve sorular arasında geçiş: iki sütun 360 px'e sığmaz.
 * Masaüstünde gizlidir, iki bölme yan yana görünür.
 */
export function PaneSwitch({
  pane,
  onChange,
}: {
  pane: Pane;
  onChange: (p: Pane) => void;
}) {
  const t = useTranslations("lesen");
  return (
    <div
      role="tablist"
      aria-label={t("ansicht")}
      className="sticky top-[4.5rem] z-20 -mx-1 flex gap-1 rounded-xl bg-subtle p-1 shadow-sm lg:hidden"
    >
      {(["text", "fragen"] as const).map((p) => (
        <button
          key={p}
          type="button"
          role="tab"
          aria-selected={pane === p}
          onClick={() => {
            onChange(p);
            window.scrollTo({ top: 0 });
          }}
          className={cn(
            "flex-1 rounded-[10px] px-3 py-2 text-sm font-medium text-muted-foreground outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
            pane === p && "bg-surface text-foreground shadow-sm",
          )}
        >
          {t(p === "text" ? "zumText" : "zuDenFragen")}
        </button>
      ))}
    </div>
  );
}

/** Masaüstünde yapışkan, kendi içinde kaydırılan sağ panel. */
export const stickyPanel =
  "flex flex-col gap-4 lg:sticky lg:top-20 lg:max-h-[calc(100vh-6rem)] lg:self-start lg:overflow-y-auto lg:pr-1";

/**
 * Metin solda (sayfa ile kayar), görevler sağda yapışkan panelde; mobilde sekmelerle
 * (LES-3…7). `pane`/`setPane` dışarıdan verilirse düzen sekmeyi kendisi değiştirebilir.
 */
export function SplitLayout({
  text,
  panel,
  pane,
  onPaneChange,
}: {
  text: ReactNode;
  panel: ReactNode;
  pane: Pane;
  onPaneChange: (p: Pane) => void;
}) {
  return (
    <div className="flex flex-col gap-4">
      <PaneSwitch pane={pane} onChange={onPaneChange} />
      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,26rem)]">
        <div
          className={cn(
            "flex flex-col gap-4",
            pane !== "text" && "max-lg:hidden",
          )}
        >
          {text}
        </div>
        <div className={cn(stickyPanel, pane !== "fragen" && "max-lg:hidden")}>
          {panel}
        </div>
      </div>
    </div>
  );
}
