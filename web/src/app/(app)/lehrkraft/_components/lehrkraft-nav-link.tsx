"use client";

// Üst menüde "Meine Klassen" bağlantısı: yalnızca Lehrkraft rolündeki hesaplarda görünür (P08-T01).
// Stil, app-header.tsx'teki NavLinks ile aynı tutulur.
import Link from "next/link";
import { useTranslations } from "next-intl";

import { useCurrentUser } from "@/lib/auth";
import { cn } from "@/lib/utils";

import { isLehrkraft } from "../_lib/lehrkraft";

export const LEHRKRAFT_HREF = "/lehrkraft";

export function LehrkraftNavLink({ pathname, onNavigate }: { pathname: string; onNavigate: () => void }) {
  const t = useTranslations("lehrkraft");
  const { data: user } = useCurrentUser();
  if (!isLehrkraft(user?.role)) return null;
  const active = pathname === LEHRKRAFT_HREF || pathname.startsWith(`${LEHRKRAFT_HREF}/`);
  return (
    <Link
      href={LEHRKRAFT_HREF}
      onClick={onNavigate}
      aria-current={active ? "page" : undefined}
      className={cn(
        "rounded-sm px-3 py-2 text-sm font-medium transition-colors outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
        active
          ? "bg-primary-subtle font-semibold text-primary"
          : "text-muted-foreground hover:bg-subtle hover:text-foreground",
      )}
    >
      {t("nav")}
    </Link>
  );
}
