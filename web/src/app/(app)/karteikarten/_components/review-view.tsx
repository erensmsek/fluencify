"use client";

import { Check, RotateCcw } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useState } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { Button, buttonVariants } from "@/components/ui/button";
import { ApiError } from "@/lib/api";

import { type FlashCard, type ReviewResult, useDeck, useReviewCard, useReviewSession } from "../_lib/api";
import { answer, isFinished, progressRatio, type SessionState, startSession, headword } from "../_lib/session-core";
import { BackToDecks, DeckNotFound } from "./deck-view";
import { Flashcard, ProgressBar } from "./flashcard";

/** Tekrar oturumu (P11-T02): önce vadesi gelen, sonra yeni kartlar; "Gewusst / Nochmal". */
export function ReviewView() {
  const t = useTranslations("karteikarten");
  const { deck: id } = useParams<{ deck: string }>();
  const deck = useDeck(id);
  const session = useReviewSession(id);
  const [round, setRound] = useState(0);

  if (deck.isPending || session.isPending) return <Loading />;
  if (deck.isError || session.isError) {
    const err = deck.error ?? session.error;
    if (err instanceof ApiError && err.status === 404) return <DeckNotFound />;
    return (
      <p role="alert" className="rounded-2xl border border-dashed px-6 py-5 text-muted-foreground">
        {t("fehler")}
      </p>
    );
  }

  return (
    <div className="mx-auto flex w-full max-w-2xl flex-col gap-6">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <BackToDecks />
        <p className="text-sm text-muted-foreground">
          {deck.data.title} · {t("wiederholen")}
        </p>
      </div>
      {/* "Noch eine Runde": yeni oturum sorgusu + bileşeni sıfırla */}
      <Session
        key={`${session.dataUpdatedAt}-${round}`}
        deckId={id}
        cards={session.data}
        onAgain={() => {
          void session.refetch().then(() => setRound((r) => r + 1));
        }}
      />
    </div>
  );
}

function Session({ deckId, cards, onAgain }: { deckId: string; cards: FlashCard[]; onAgain: () => void }) {
  const t = useTranslations("karteikarten");
  const review = useReviewCard();
  const [state, setState] = useState<SessionState<FlashCard>>(() => startSession(cards));
  const [flipped, setFlipped] = useState(false);
  const current = state.queue[0];

  const rate = useCallback(
    (result: ReviewResult) => {
      if (!current) return;
      review.mutate({ cardId: current.id, result });
      setState((s) => answer(s, result));
      setFlipped(false);
    },
    [current, review],
  );

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.target instanceof HTMLElement && ["INPUT", "TEXTAREA"].includes(e.target.tagName)) return;
      if (e.key === " " && !(e.target instanceof HTMLButtonElement)) {
        e.preventDefault();
        setFlipped((f) => !f);
      } else if (flipped && e.key === "1") rate("nochmal");
      else if (flipped && e.key === "2") rate("gewusst");
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [flipped, rate]);

  if (cards.length === 0) {
    return (
      <StatusPanel title={t("sitzung.fertigTitel")} text={t("sitzung.nichtsFaellig")}>
        <Link href={`/karteikarten/${deckId}/lernen`} className={buttonVariants({ variant: "outline" })}>
          {t("sitzung.weiterLernen")}
        </Link>
      </StatusPanel>
    );
  }

  if (isFinished(state)) {
    const missed = cards.filter((c) => state.missed.includes(c.id));
    return (
      <div className="flex flex-col gap-5">
        <StatusPanel
          badge={<Check aria-hidden className="inline size-4" />}
          title={t("sitzung.fertigTitel")}
          text={t("sitzung.fertigText", { known: state.known, again: state.again })}
        >
          <div className="flex flex-wrap justify-center gap-3">
            <Button onClick={onAgain}>{t("sitzung.nochEineRunde")}</Button>
            <Link href={`/karteikarten/${deckId}`} className={buttonVariants({ variant: "outline" })}>
              {t("zumStapel")}
            </Link>
          </div>
        </StatusPanel>
        {missed.length > 0 && (
          <section className="flex flex-col gap-2">
            <h2 className="font-semibold">{t("sitzung.nochmalUeben")}</h2>
            <ul className="divide-y rounded-2xl border bg-surface">
              {missed.map((c) => (
                <li key={c.id} className="flex flex-col px-4 py-3 sm:flex-row sm:gap-4">
                  <span className="font-semibold sm:w-56 sm:shrink-0">{headword(c)}</span>
                  <span className="text-sm text-muted-foreground">{c.definition}</span>
                </li>
              ))}
            </ul>
          </section>
        )}
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-col gap-2">
        <ProgressBar value={progressRatio(state)} label={t("sitzung.position", { count: state.queue.length })} />
        <p className="text-sm text-muted-foreground" aria-live="polite">
          {t("sitzung.position", { count: state.queue.length })}
        </p>
      </div>

      <Flashcard card={current} flipped={flipped} onFlip={() => setFlipped((f) => !f)} />

      {review.isError && (
        <p role="alert" className="text-sm text-destructive">
          {t("sitzung.speicherFehler")}
        </p>
      )}

      {flipped ? (
        <div className="flex flex-col gap-2">
          <p className="text-center text-sm font-medium">{t("bewertung.frage")}</p>
          <div className="grid grid-cols-2 gap-3">
            <Button variant="outline" size="lg" onClick={() => rate("nochmal")}>
              <RotateCcw data-icon="inline-start" />
              {t("bewertung.nochmal")}
            </Button>
            <Button size="lg" onClick={() => rate("gewusst")}>
              <Check data-icon="inline-start" />
              {t("bewertung.gewusst")}
            </Button>
          </div>
        </div>
      ) : (
        <Button size="lg" variant="outline" onClick={() => setFlipped(true)}>
          {t("karte.umdrehen")}
        </Button>
      )}
      <p className="hidden text-center text-xs text-muted-foreground md:block">{t("bewertung.tastatur")}</p>
    </div>
  );
}
