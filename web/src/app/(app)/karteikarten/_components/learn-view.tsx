"use client";

import { ChevronLeft, ChevronRight, Shuffle, ListOrdered } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { useEffect, useMemo, useState } from "react";

import { Loading } from "@/components/common/loading";
import { Button, buttonVariants } from "@/components/ui/button";
import { ApiError } from "@/lib/api";

import { useDeck } from "../_lib/api";
import { shuffled } from "../_lib/session-core";
import { BackToDecks, DeckNotFound } from "./deck-view";
import { Flashcard, ProgressBar } from "./flashcard";

/** "Lernen" modu (P11-T03 vitrini): kartları puanlamadan çevirerek gezme. */
export function LearnView() {
  const t = useTranslations("karteikarten");
  const { deck: id } = useParams<{ deck: string }>();
  const deck = useDeck(id);
  const [index, setIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [seed, setSeed] = useState<number | null>(null);

  const cards = useMemo(() => {
    const list = deck.data?.cards ?? [];
    return seed === null ? list : shuffled(list, seed);
  }, [deck.data, seed]);
  const total = cards.length;
  const atEnd = index >= total - 1;

  useEffect(() => {
    function go(delta: number) {
      setIndex((i) => Math.max(0, Math.min(total - 1, i + delta)));
      setFlipped(false);
    }
    function onKey(e: KeyboardEvent) {
      if (e.key === "ArrowRight") go(1);
      else if (e.key === "ArrowLeft") go(-1);
      else if (e.key === " " && !(e.target instanceof HTMLButtonElement)) {
        e.preventDefault();
        setFlipped((f) => !f);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [total]);

  if (deck.isPending) return <Loading />;
  if (deck.isError) {
    if (deck.error instanceof ApiError && deck.error.status === 404) return <DeckNotFound />;
    return (
      <p role="alert" className="rounded-2xl border border-dashed px-6 py-5 text-muted-foreground">
        {t("fehler")}
      </p>
    );
  }
  const card = cards[Math.min(index, total - 1)];
  if (!card) return <DeckNotFound />;
  const section = deck.data.sections[card.section];

  function move(delta: number) {
    setIndex((i) => Math.max(0, Math.min(total - 1, i + delta)));
    setFlipped(false);
  }

  return (
    <div className="mx-auto flex w-full max-w-2xl flex-col gap-6">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <BackToDecks />
        <p className="text-sm text-muted-foreground">
          {deck.data.title} · {t("lernen")}
        </p>
      </div>

      <div className="flex flex-col gap-2">
        <ProgressBar value={(index + 1) / total} label={t("lernmodus.position", { current: index + 1, total })} />
        <div className="flex items-center justify-between gap-2 text-sm text-muted-foreground">
          <span aria-live="polite">{t("lernmodus.position", { current: index + 1, total })}</span>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => {
              setSeed(seed === null ? Date.now() % 100000 : null);
              setIndex(0);
              setFlipped(false);
            }}
          >
            {seed === null ? <Shuffle data-icon="inline-start" /> : <ListOrdered data-icon="inline-start" />}
            {seed === null ? t("lernmodus.mischen") : t("lernmodus.sortiert")}
          </Button>
        </div>
      </div>

      {section && <p className="-mb-3 text-sm font-medium text-muted-foreground">{section.title}</p>}
      <Flashcard card={card} flipped={flipped} onFlip={() => setFlipped((f) => !f)} />

      <div className="grid grid-cols-2 gap-3">
        <Button variant="outline" size="lg" onClick={() => move(-1)} disabled={index === 0}>
          <ChevronLeft data-icon="inline-start" />
          {t("lernmodus.zurueck")}
        </Button>
        <Button variant={atEnd ? "outline" : "default"} size="lg" onClick={() => move(1)} disabled={atEnd}>
          {t("lernmodus.weiter")}
          <ChevronRight data-icon="inline-end" />
        </Button>
      </div>

      {atEnd && (
        <div className="flex flex-col items-center gap-3 rounded-2xl bg-primary-subtle px-5 py-4 text-center">
          <p className="font-medium">{t("lernmodus.ende")}</p>
          <Link href={`/karteikarten/${deck.data.id}/wiederholen`} className={buttonVariants()}>
            {t("lernmodus.jetztWiederholen")}
          </Link>
        </div>
      )}
      <p className="hidden text-center text-xs text-muted-foreground md:block">{t("lernmodus.tastatur")}</p>
    </div>
  );
}
