import Link from "next/link";

import { cn } from "@/lib/utils";

/**
 * Logo kilidi (Figma 03 · Logo › Önerilen logo sistemi › Yatay kilit): "Die Stimme"
 * işareti + "fluencify" yazısı. Oranlar Figma'daki gibi: işaret yüksekliği yazı
 * boyutunun 1,5 katı, aradaki boşluk ≈ 0,34 katı. Kullanıcı kararı (2026-12-10):
 * ikon üst menüde ve giriş sayfalarında da görünür (Figma'daki "küçükte yalnızca yazı"
 * kuralının yerine). `mark={false}` yalnızca yazıyı gösterir.
 * Renk her zaman Tinte 600 (doğrudan Tinte 600'e bağlı; karanlık temada değişmez).
 */
const LOGO_SIZE = {
  sm: { text: "text-[19px]", mark: "h-[28px]", gap: "gap-1.5" },
  md: { text: "text-[22px]", mark: "h-[33px]", gap: "gap-2" },
  lg: { text: "text-[32px]", mark: "h-[48px]", gap: "gap-2.5" },
} as const;

export function Logo({
  href = "/",
  size = "md",
  mark = true,
  className,
}: {
  href?: string;
  size?: keyof typeof LOGO_SIZE;
  mark?: boolean;
  className?: string;
}) {
  const s = LOGO_SIZE[size];
  return (
    <Link
      href={href}
      className={cn(
        "inline-flex items-center rounded-md font-heading leading-none font-bold tracking-[-0.02em] text-tinte-600 outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
        s.text,
        s.gap,
        className,
      )}
    >
      {mark && (
        // eslint-disable-next-line @next/next/no-img-element -- küçük SVG, next/image gerekmez
        <img
          src="/brand/stimme-lockup-mark.svg"
          alt=""
          aria-hidden
          width={147}
          height={96}
          className={cn("w-auto shrink-0", s.mark)}
        />
      )}
      fluencify
    </Link>
  );
}

/**
 * "Die Stimme" işareti: tek çizgili konuşan profil, dudaktan çıkan ses dalgası.
 * Yalnızca ≥ 48 px yükseklikte kullanılır (Figma: minimum boyut kuralı).
 */
export function StimmeMark({ className }: { className?: string }) {
  return (
    // eslint-disable-next-line @next/next/no-img-element -- SVG, boyutu sabit; next/image gerekmez
    <img
      src="/brand/stimme-mark.svg"
      alt=""
      aria-hidden
      width={163}
      height={108}
      className={cn("h-auto w-[163px]", className)}
    />
  );
}
