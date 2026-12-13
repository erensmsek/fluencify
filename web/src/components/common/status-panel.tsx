import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

/**
 * Boş durum / durum paneli (Figma 31:185 "Leerer Zustand"dan türetildi): kesikli çerçeve,
 * Stimme işareti, isteğe bağlı Textmarker etiketi, başlık, metin ve eylem.
 * "Bald verfügbar", 404, hata ve "Aufgabe nicht gefunden" ekranları aynı kalıbı kullanır.
 */
export function StatusPanel({
  badge,
  title,
  text,
  children,
  className,
  headingLevel = "h2",
}: {
  badge?: ReactNode;
  title?: ReactNode;
  text?: ReactNode;
  children?: ReactNode;
  className?: string;
  /** Sayfanın tek içeriği olduğunda (404, hata) "h1": her sayfada bir ana başlık olsun. */
  headingLevel?: "h1" | "h2";
}) {
  const Heading = headingLevel;
  return (
    <div
      className={cn(
        "flex flex-col items-center gap-[18px] rounded-[20px] border border-dashed border-border-strong px-6 py-14 text-center md:py-[72px]",
        className,
      )}
    >
      {/* eslint-disable-next-line @next/next/no-img-element -- dekoratif SVG */}
      <img src="/brand/stimme-mark-sm.svg" alt="" aria-hidden width={114} height={76} />
      {badge && <span className="rounded-full bg-marker-subtle px-3 py-[5px] text-xs font-semibold">{badge}</span>}
      {(title || text) && (
        <div className="flex max-w-md flex-col gap-2">
          {title && <Heading className="font-heading text-2xl font-semibold tracking-[-0.4px]">{title}</Heading>}
          {text && <p className="text-muted-foreground">{text}</p>}
        </div>
      )}
      {children && <div className="flex flex-wrap justify-center gap-3 pt-1">{children}</div>}
    </div>
  );
}
