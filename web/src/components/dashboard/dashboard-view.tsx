"use client";

import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";

import { LiveQuizKarteFuerLernende } from "@/app/(app)/lehrkraft/_components/live-quiz-karte";
import { Loading } from "@/components/common/loading";
import { HeuteListe } from "@/components/heute/heute-liste";
import { PageTitle } from "@/components/layout/page-title";
import { GoalPanel } from "@/components/progress/goal-panel";
import { SkillCards } from "@/components/progress/skill-cards";
import { buttonVariants } from "@/components/ui/button";
import { useCurrentUser } from "@/lib/auth";
import { hasProgress, useProgress } from "@/lib/progress";

import { RecentAttempts } from "./recent-attempts";

/** Übersicht (Figma 25:42). */
export function DashboardView() {
  const t = useTranslations("dashboard");
  const { data: user } = useCurrentUser();
  const progress = useProgress(30);
  if (!user || progress.isPending) return <Loading />;
  const withData = progress.data ? hasProgress(progress.data) : false;

  return (
    <div className="flex flex-col gap-7">
      <PageTitle eyebrow={t("ueberschrift")} title={t("begruessung", { name: user.display_name })} />
      <HeuteListe />
      <LiveQuizKarteFuerLernende />
      {progress.isError ? (
        /* Hata boş hesap gibi görünmesin: "Willkommen" yerine açık bir mesaj (P07-T05). */
        <p role="alert" className="rounded-2xl border border-dashed px-6 py-5 text-muted-foreground">
          {t("stand.fehler")}
        </p>
      ) : withData && progress.data ? (
        <section aria-labelledby="stand" className="flex flex-col gap-3">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h2 id="stand" className="text-h3">
              {t("stand.titel")}
            </h2>
            <Link href="/fortschritt" className="inline-flex items-center gap-1 text-sm font-medium text-primary">
              {t("stand.details")}
              <ArrowRight aria-hidden className="size-4" />
            </Link>
          </div>
          {/* En fazla 4 kısa beceri özeti; grafikler ve ayrıntı /fortschritt'te (P06-T06 kararı). */}
          <SkillCards skills={progress.data.skills} href={() => "/fortschritt"} compact />
          <GoalPanel user={user} skills={progress.data.skills} />
        </section>
      ) : (
        /* Henüz veri yoksa boş durum. Tek Tinte blok (Figma kuralı). */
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
      )}
      {/* Veri yokken de hedef ve sınava kalan gün görünsün (P06-T07). */}
      {!withData && progress.data && <GoalPanel user={user} skills={progress.data.skills} />}
      <RecentAttempts />
    </div>
  );
}
