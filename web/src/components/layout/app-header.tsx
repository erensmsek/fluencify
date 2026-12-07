"use client";

import { Menu, X } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Logo } from "@/components/layout/logo";
import { useLogout } from "@/lib/auth";
import { cn } from "@/lib/utils";

const NAV = [
  { href: "/ueben", key: "ueben" },
  { href: "/pruefung", key: "pruefung" },
  { href: "/fortschritt", key: "fortschritt" },
  { href: "/profil", key: "profil" },
] as const;

export function AppHeader() {
  const t = useTranslations("nav");
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const logout = useLogout();

  const links = NAV.map(({ href, key }) => {
    const active = pathname === href || pathname.startsWith(`${href}/`);
    return (
      <Link
        key={href}
        href={href}
        onClick={() => setOpen(false)}
        aria-current={active ? "page" : undefined}
        className={cn(
          "rounded-md px-3 py-2 text-sm font-medium transition-colors hover:bg-muted",
          active ? "bg-muted text-foreground" : "text-muted-foreground",
        )}
      >
        {t(key)}
      </Link>
    );
  });

  return (
    <header className="sticky top-0 z-40 border-b bg-background/95 backdrop-blur">
      <div className="mx-auto flex h-14 max-w-5xl items-center justify-between gap-4 px-4">
        <Logo href="/dashboard" />

        <nav aria-label={t("hauptnavigation")} className="hidden items-center gap-1 md:flex">
          {links}
          <Button variant="ghost" size="sm" onClick={() => logout.mutate()} className="ml-2">
            {t("abmelden")}
          </Button>
        </nav>

        <Button
          variant="ghost"
          size="icon"
          className="md:hidden"
          aria-label={open ? t("menueSchliessen") : t("menueOeffnen")}
          aria-expanded={open}
          onClick={() => setOpen((o) => !o)}
        >
          {open ? <X /> : <Menu />}
        </Button>
      </div>

      {open && (
        <nav
          aria-label={t("hauptnavigation")}
          className="flex flex-col gap-1 border-t px-4 py-3 md:hidden"
        >
          {links}
          <Button
            variant="ghost"
            className="justify-start px-3 text-muted-foreground"
            onClick={() => logout.mutate()}
          >
            {t("abmelden")}
          </Button>
        </nav>
      )}
    </header>
  );
}
