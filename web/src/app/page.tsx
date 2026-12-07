import Link from "next/link";
import { useTranslations } from "next-intl";

import { AppFooter } from "@/components/layout/app-footer";
import { Logo } from "@/components/layout/logo";
import { buttonVariants } from "@/components/ui/button";

export default function HomePage() {
  const t = useTranslations("start");
  return (
    <main className="flex flex-1 flex-col">
      <header className="mx-auto flex h-14 w-full max-w-5xl items-center justify-between px-4">
        <Logo />
        <Link href="/login" className={buttonVariants({ variant: "ghost" })}>
          {t("anmelden")}
        </Link>
      </header>
      <section className="mx-auto flex max-w-2xl flex-1 flex-col items-center justify-center gap-6 px-4 py-16 text-center">
        <h1 className="text-3xl font-bold tracking-tight sm:text-5xl">{t("titel")}</h1>
        <p className="text-lg text-muted-foreground">{t("text")}</p>
        <div className="flex w-full flex-col gap-3 sm:w-auto sm:flex-row">
          <Link href="/register" className={buttonVariants({ size: "lg" })}>
            {t("registrieren")}
          </Link>
          <Link href="/login" className={buttonVariants({ size: "lg", variant: "outline" })}>
            {t("anmelden")}
          </Link>
        </div>
      </section>
      <AppFooter />
    </main>
  );
}
