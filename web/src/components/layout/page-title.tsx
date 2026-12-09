import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

/** Sayfa başlığı (Figma 06 · Ekranlar: "Üben", "Profil" …): Bricolage 40 px + gri alt metin. */
export function PageTitle({
  eyebrow,
  title,
  subtitle,
  children,
  className,
}: {
  eyebrow?: ReactNode;
  title: ReactNode;
  subtitle?: ReactNode;
  children?: ReactNode;
  className?: string;
}) {
  return (
    <div className={cn("flex flex-col gap-1.5", className)}>
      {eyebrow && <p className="text-xs font-semibold tracking-[0.1em] text-muted-foreground uppercase">{eyebrow}</p>}
      <h1 className="font-heading text-[2rem] leading-[1.1] font-bold tracking-[-1px] md:text-[2.5rem]">{title}</h1>
      {subtitle && <p className="text-base text-muted-foreground">{subtitle}</p>}
      {children}
    </div>
  );
}
