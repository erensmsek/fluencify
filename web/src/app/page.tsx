import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";

import { AppFooter } from "@/components/layout/app-footer";
import { Logo, StimmeMark } from "@/components/layout/logo";
import { buttonVariants } from "@/components/ui/button";
import { SkillChip } from "@/components/ui/skill";

/** Startseite (Figma 06 · Ekranlar › Web · Startseite). */
export default function HomePage() {
  const t = useTranslations("start");
  const tApp = useTranslations("app");
  const tf = useTranslations("fertigkeiten");
  return (
    <main className="flex flex-1 flex-col">
      <header className="border-b bg-surface">
        <div className="mx-auto flex h-14 w-full max-w-5xl items-center justify-between px-4 md:h-16">
          <Logo className="md:hidden" size="sm" />
          <Logo className="max-md:hidden" />
          <Link href="/login" className={buttonVariants({ variant: "tertiary" })}>
            {t("anmelden")}
          </Link>
        </div>
      </header>
      <section className="mx-auto flex max-w-[720px] flex-1 flex-col items-center justify-center gap-7 px-4 py-16 text-center md:py-24">
        <StimmeMark className="w-[120px] md:w-[163px]" />
        <div className="flex flex-col items-center gap-4">
          <h1 className="text-display-l md:text-display-xl">{t("titel")}</h1>
          <p className="text-body-l text-muted-foreground md:text-[19px] md:leading-[30px]">{t("text")}</p>
        </div>
        <div className="flex w-full flex-col gap-3 sm:w-auto sm:flex-row">
          <Link href="/register" className={buttonVariants({ size: "lg" })}>
            {t("registrieren")}
            <ArrowRight data-icon="inline-end" />
          </Link>
          <Link href="/login" className={buttonVariants({ size: "lg", variant: "outline" })}>
            {t("anmelden")}
          </Link>
        </div>
        <ul className="flex flex-wrap justify-center gap-2 pt-3" aria-label={tf("alle")}>
          {(["lesen", "hoeren", "schreiben", "sprechen"] as const).map((s) => (
            <li key={s}>
              <SkillChip skill={s} label={tf(s)} />
            </li>
          ))}
        </ul>
        <p className="text-body-s text-muted-foreground">{tApp("beschreibung")}</p>
      </section>
      <AppFooter />
    </main>
  );
}
