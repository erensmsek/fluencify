import Link from "next/link";

import { cn } from "@/lib/utils";

/**
 * Yazılı logo ("fluencify"). Figma 03 · Logo kuralı: üst menü ve giriş kartı gibi küçük
 * yerlerde yüzlü işaret yerine yalnızca yazı kullanılır. Renk her zaman Tinte 600
 * (action/primary'ye değil, doğrudan Tinte 600'e bağlı; karanlık temada değişmez).
 */
export function Logo({
  href = "/",
  size = "md",
  className,
}: {
  href?: string;
  size?: "sm" | "md" | "lg";
  className?: string;
}) {
  return (
    <Link
      href={href}
      className={cn(
        "rounded-md font-heading font-bold tracking-[-0.02em] text-tinte-600 outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
        size === "sm" && "text-[19px]",
        size === "md" && "text-[22px]",
        size === "lg" && "text-[32px]",
        className,
      )}
    >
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
