"use client";

import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { LevelBadge } from "@/components/ui/level-badge";

import { type Deck, useDecks } from "../_lib/api";
import { ProgressBar } from "./flashcard";

export function DeckList() {
  const t = useTranslations("karteikarten");
  const decks = useDecks();

  return (
    <div className="flex flex-col gap-7">
      <PageTitle title={t("titel")} subtitle={t("untertitel")} />
      {decks.isPending ? (
        <Loading />
      ) : decks.isError ? (
        <p role="alert" className="rounded-2xl border border-dashed px-6 py-5 text-muted-foreground">
          {t("fehler")}
        </p>
      ) : decks.data.length === 0 ? (
        <StatusPanel text={t("leer")} />
      ) : (
        <ul className="grid gap-4 sm:grid-cols-2">
          {decks.data.map((deck) => (
            <li key={deck.id}>
              <DeckTile deck={deck} />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export function LevelLabel({ deck }: { deck: Pick<Deck, "level" | "level_to"> }) {
  return (
    <span className="flex items-center gap-1">
      <LevelBadge level={deck.level} size="sm" />
      {deck.level_to && (
        <>
          <span aria-hidden className="text-muted-foreground">
            –
          </span>
          <LevelBadge level={deck.level_to} size="sm" />
        </>
      )}
    </span>
  );
}

function DeckTile({ deck }: { deck: Deck }) {
  const t = useTranslations("karteikarten");
  const { stats } = deck;
  const ratio = stats.total ? stats.learned / stats.total : 0;
  return (
    <Link
      href={`/karteikarten/${deck.id}`}
      className="flex h-full flex-col gap-4 rounded-[20px] border bg-surface p-5 transition-colors outline-none hover:border-primary/50 focus-visible:ring-3 focus-visible:ring-ring/50"
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex flex-col gap-1.5">
          <LevelLabel deck={deck} />
          <h2 className="font-heading text-xl font-semibold tracking-[-0.3px]">{deck.title}</h2>
          <p className="text-sm text-muted-foreground">{t("karten", { count: stats.total })}</p>
        </div>
        <ArrowRight aria-hidden className="mt-1 size-5 text-primary" />
      </div>
      <div className="mt-auto flex flex-col gap-2">
        <ProgressBar value={ratio} label={t("fortschritt", { learned: stats.learned, total: stats.total })} />
        <div className="flex flex-wrap gap-x-4 gap-y-1 text-sm">
          <span>
            <strong>{stats.new}</strong> {t("stats.neu")}
          </span>
          <span className={stats.due > 0 ? "font-semibold text-primary" : undefined}>
            <strong>{stats.due}</strong> {t("stats.faellig")}
          </span>
          <span>
            <strong>{stats.learned}</strong> {t("stats.gelernt")}
          </span>
        </div>
      </div>
    </Link>
  );
}
