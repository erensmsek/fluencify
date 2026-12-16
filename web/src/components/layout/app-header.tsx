"use client";

import { Menu, X } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useTranslations } from "next-intl";
import { Suspense, useState } from "react";

import { Button } from "@/components/ui/button";
import { Logo } from "@/components/layout/logo";
import { LehrkraftNavLink } from "@/app/(app)/lehrkraft/_components/lehrkraft-nav-link";
import { useLogout } from "@/lib/auth";
import { cn } from "@/lib/utils";

const NAV = [
  { href: "/ueben", key: "ueben" },
  { href: "/karteikarten", key: "karteikarten" },
  { href: "/erklaerungen", key: "erklaerungen" }, // P22 (A6)
  { href: "/pruefung", key: "pruefung" },
  { href: "/fortschritt", key: "fortschritt" },
  { href: "/einstufung", key: "einstufung" }, // P18 (A6)
  { href: "/profil", key: "profil" },
] as const;

/** Menü bağlantıları. Etkin sayfa vurgusu için adres gerekir. */
function NavLinks({ pathname, onNavigate }: { pathname: string; onNavigate: () => void }) {
  const t = useTranslations("nav");
  return NAV.map(({ href, key }) => {
    const active = pathname === href || pathname.startsWith(`${href}/`);
    return (
      <Link
        key={href}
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
        {t(key)}
      </Link>
    );
  });
}

function ActiveNavLinks({ onNavigate }: { onNavigate: () => void }) {
  const pathname = usePathname();
  return (
    <>
      <NavLinks pathname={pathname} onNavigate={onNavigate} />
      <LehrkraftNavLink pathname={pathname} onNavigate={onNavigate} />
    </>
  );
}

export function AppHeader() {
  const t = useTranslations("nav");
  const [open, setOpen] = useState(false);
  const logout = useLogout();

  // usePathname dinamik rotalarda (ör. /aufgabe/[id]) Suspense ister; yedek olarak vurgusuz menü.
  const close = () => setOpen(false);
  const links = (
    <Suspense fallback={<NavLinks pathname="" onNavigate={close} />}>
      <ActiveNavLinks onNavigate={close} />
    </Suspense>
  );

  return (
    <header className="sticky top-0 z-40 border-b bg-surface/95 backdrop-blur">
      {/* 9 menü öğesi 1024 px'e sığmıyor (logo "Üben"in üstüne biniyordu): tam menü xl'den itibaren, başlık şeridi orada biraz daha geniş. */}
      <div className="mx-auto flex h-14 max-w-5xl items-center justify-between gap-4 px-4 md:h-16 xl:max-w-6xl">
        <Logo href="/dashboard" className="shrink-0 md:hidden" size="sm" />
        <Logo href="/dashboard" className="shrink-0 max-md:hidden" />

        <nav aria-label={t("hauptnavigation")} className="hidden items-center gap-0.5 xl:flex">
          {links}
          <span aria-hidden className="mx-1 h-5 w-px bg-border" />
          <button
            type="button"
            onClick={() => logout.mutate()}
            className="rounded-sm px-3 py-2 text-sm font-medium text-muted-foreground transition-colors outline-none xl:px-2.5 hover:bg-subtle hover:text-foreground focus-visible:ring-3 focus-visible:ring-ring/50"
          >
            {t("abmelden")}
          </button>
        </nav>

        <Button
          variant="ghost"
          size="icon"
          className="xl:hidden"
          aria-label={open ? t("menueSchliessen") : t("menueOeffnen")}
          aria-expanded={open}
          onClick={() => setOpen((o) => !o)}
        >
          {open ? <X /> : <Menu />}
        </Button>
      </div>

      {/* Mobil menü (Figma 31:320): etkin öğe Tinte zeminde, diğerleri koyu metin, en altta Abmelden.
          Header backdrop-blur kullandığı için "fixed" burada header'a göre konumlanır; perde absolute + dvh. */}
      {open && (
        <div
          aria-hidden
          className="absolute inset-x-0 top-full -z-10 h-[calc(100dvh-3.5rem)] bg-canvas/70 xl:hidden"
          onClick={() => setOpen(false)}
        />
      )}
      {open && (
        <nav
          aria-label={t("hauptnavigation")}
          className="flex flex-col gap-1 border-t bg-surface px-4 py-3 shadow-sm xl:hidden [&>a]:rounded-[10px] [&>a]:px-3.5 [&>a]:py-3 [&>a]:text-base [&>a:not([aria-current])]:text-foreground"
        >
          {links}
          <hr className="my-1.5 border-border" />
          <button
            type="button"
            className="rounded-[10px] px-3.5 py-3 text-left text-base font-medium text-muted-foreground outline-none hover:bg-subtle focus-visible:ring-3 focus-visible:ring-ring/50"
            onClick={() => logout.mutate()}
          >
            {t("abmelden")}
          </button>
        </nav>
      )}
    </header>
  );
}
