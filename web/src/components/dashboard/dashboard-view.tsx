"use client";

import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { PageTitle } from "@/components/layout/page-title";
import { buttonVariants } from "@/components/ui/button";
import { useCurrentUser } from "@/lib/auth";

import { RecentAttempts } from "./recent-attempts";

/** Übersicht (Figma 25:42). */
export function DashboardView() {
  const t = useTranslations("dashboard");
  const { data: user } = useCurrentUser();
  if (!user) return <Loading />;

  return (
    <div className="flex flex-col gap-7">
      <PageTitle eyebrow={t("ueberschrift")} title={t("begruessung", { name: user.display_name })} />
      {/* P07'de gerçek ilerleme verisiyle değiştirilecek boş durum. Tek Tinte blok (Figma kuralı). */}
      <section className="flex items-center justify-between gap-6 overflow-hidden rounded-[20px] bg-primary px-6 py-8 text-primary-foreground md:px-10 md:py-9">
        <div className="flex max-w-[560px] flex-col gap-3">
          <h2 className="font-heading text-2xl leading-tight font-bold tracking-[-0.5px] md:text-[28px]">
            {t("leer.titel")}
          </h2>
          <p className="text-base leading-6 text-tinte-100">{t("leer.text")}</p>
          <div className="pt-2">
            <Link href="/ueben" className={buttonVariants({ size: "lg", variant: "marker" })}>
              {t("leer.aktion")}
              <ArrowRight data-icon="inline-end" />
            </Link>
          </div>
        </div>
        {/* eslint-disable-next-line @next/next/no-img-element -- dekoratif SVG */}
        <img
          src="/brand/stimme-mark-marker.svg"
          alt=""
          aria-hidden
          width={203}
          height={134}
          className="mr-2 hidden shrink-0 opacity-95 md:block"
        />
      </section>
      <RecentAttempts />
    </div>
  );
}
