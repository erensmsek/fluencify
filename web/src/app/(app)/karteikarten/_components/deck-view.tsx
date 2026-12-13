"use client";

import { ArrowLeft, BookOpenCheck, Layers, Lightbulb } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { buttonVariants } from "@/components/ui/button";
import { ApiError } from "@/lib/api";
import { cn } from "@/lib/utils";

import { useDeck } from "../_lib/api";
import { headword } from "../_lib/session-core";
import { LevelLabel } from "./deck-list";
import { ProgressBar } from "./flashcard";

export function BackToDecks() {
  const t = useTranslations("karteikarten");
  return (
    <Link href="/karteikarten" className="inline-flex items-center gap-1 text-sm font-medium text-primary">
      <ArrowLeft aria-hidden className="size-4" />
      {t("zurueck")}
    </Link>
  );
}

export function DeckNotFound() {
  const t = useTranslations("karteikarten");
  return (
    <StatusPanel title={t("nichtGefunden")}>
      <Link href="/karteikarten" className={buttonVariants({ variant: "outline" })}>
        {t("zurueck")}
      </Link>
    </StatusPanel>
  );
}

export function DeckView() {
  const t = useTranslations("karteikarten");
  const { deck: id } = useParams<{ deck: string }>();
  const deck = useDeck(id);

  if (deck.isPending) return <Loading />;
  if (deck.isError) {
    if (deck.error instanceof ApiError && deck.error.status === 404) return <DeckNotFound />;
    return (
      <p role="alert" className="rounded-2xl border border-dashed px-6 py-5 text-muted-foreground">
        {t("fehler")}
      </p>
    );
  }
  const d = deck.data;
  const { stats } = d;
  const toReview = stats.due + stats.new;

  return (
    <div className="flex flex-col gap-7">
      <BackToDecks />
      <PageTitle title={d.title} subtitle={t("karten", { count: stats.total })}>
        <div className="pt-1">
          <LevelLabel deck={d} />
        </div>
      </PageTitle>

      <section className="flex flex-col gap-3 rounded-[20px] border bg-surface p-5">
        <ProgressBar
          value={stats.total ? stats.learned / stats.total : 0}
          label={t("fortschritt", { learned: stats.learned, total: stats.total })}
        />
        <p className="text-sm text-muted-foreground">
          {t("fortschritt", { learned: stats.learned, total: stats.total })}
          {stats.due > 0 && <> · <strong className="text-primary">{t("faelligHinweis", { count: stats.due })}</strong></>}
        </p>
      </section>

      <div className="grid gap-4 md:grid-cols-2">
        <ModeCard
          href={`/karteikarten/${d.id}/wiederholen`}
          icon={<BookOpenCheck aria-hidden className="size-6" />}
          title={t("wiederholen")}
          text={t("wiederholenText")}
          primary={toReview > 0}
        />
        <ModeCard
          href={`/karteikarten/${d.id}/lernen`}
          icon={<Layers aria-hidden className="size-6" />}
          title={t("lernen")}
          text={t("lernenText")}
          primary={toReview === 0}
        />
      </div>

      <section aria-labelledby="wortliste" className="flex flex-col gap-5">
        <h2 id="wortliste" className="text-h3">
          {t("wortliste")}
        </h2>
        {d.sections.map((section, si) => {
          const cards = d.cards.filter((c) => c.section === si);
          if (cards.length === 0) return null;
          return (
            <div key={section.title} className="flex flex-col gap-2">
              <h3 className="font-semibold">{section.title}</h3>
              <ul className="divide-y rounded-2xl border bg-surface">
                {cards.map((c) => (
                  <li key={c.id} className="flex flex-col gap-0.5 px-4 py-3 sm:flex-row sm:items-baseline sm:gap-4">
                    <span className="font-semibold sm:w-56 sm:shrink-0">{headword(c)}</span>
                    <span className="text-sm text-muted-foreground">{c.definition}</span>
                  </li>
                ))}
              </ul>
              {section.tip_tr && (
                <p lang="tr" className="flex gap-2 rounded-xl bg-marker-subtle px-4 py-3 text-sm">
                  <Lightbulb aria-hidden className="mt-0.5 size-4 shrink-0" />
                  <span>
                    <span className="font-semibold" lang="de">
                      {t("tippSprache")}:
                    </span>{" "}
                    {section.tip_tr}
                  </span>
                </p>
              )}
            </div>
          );
        })}
      </section>
    </div>
  );
}

function ModeCard({
  href,
  icon,
  title,
  text,
  primary,
}: {
  href: string;
  icon: React.ReactNode;
  title: string;
  text: string;
  primary: boolean;
}) {
  return (
    <Link
      href={href}
      className={cn(
        "flex flex-col gap-2 rounded-[20px] border p-5 transition-colors outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
        primary
          ? "border-primary bg-primary text-primary-foreground hover:bg-primary-hover"
          : "bg-surface hover:border-primary/50",
      )}
    >
      <span className="flex items-center gap-2 font-heading text-xl font-semibold">
        {icon}
        {title}
      </span>
      <span className={cn("text-sm", primary ? "text-tinte-100" : "text-muted-foreground")}>{text}</span>
    </Link>
  );
}
