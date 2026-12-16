"use client";

// Üst menüde "Meine Klassen" bağlantısı: yalnızca Lehrkraft rolündeki hesaplarda görünür (P08-T01).
// Stil, app-header.tsx'teki NavLinks ile aynı tutulur.
import Link from "next/link";
import { useTranslations } from "next-intl";

import { useCurrentUser } from "@/lib/auth";
import { cn } from "@/lib/utils";

import { isLehrkraft, useMeineKlassen } from "../_lib/lehrkraft";

export const LEHRKRAFT_HREF = "/lehrkraft";
export const KLASSEN_HREF = "/klassen";

/**
 * Öğretmende "Meine Klassen" (/lehrkraft), bir sınıfa üye öğrencide "Hausaufgaben" (/klassen).
 * Sınıfı olmayan öğrencide bağlantı görünmez (katılım öğretmenin paylaştığı bağlantıyla).
 */
export function LehrkraftNavLink({ pathname, onNavigate }: { pathname: string; onNavigate: () => void }) {
  const t = useTranslations("lehrkraft");
  const { data: user } = useCurrentUser();
  const lehrkraft = isLehrkraft(user?.role);
  const klassen = useMeineKlassen(!!user && !lehrkraft);
  const lernendeMitKlasse = !lehrkraft && (klassen.data?.length ?? 0) > 0;
  if (!lehrkraft && !lernendeMitKlasse) return null;
  const href = lehrkraft ? LEHRKRAFT_HREF : KLASSEN_HREF;
  const active = pathname === href || pathname.startsWith(`${href}/`);
  return (
    <Link
      href={href}
      onClick={onNavigate}
      aria-current={active ? "page" : undefined}
      className={cn(
        "rounded-sm px-3 py-2 text-sm font-medium transition-colors outline-none focus-visible:ring-3 focus-visible:ring-ring/50 xl:px-2.5",
        active
          ? "bg-primary-subtle font-semibold text-primary"
          : "text-muted-foreground hover:bg-subtle hover:text-foreground",
      )}
    >
      {lehrkraft ? t("nav") : t("navLernende")}
    </Link>
  );
}
