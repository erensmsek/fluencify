"use client";

// Karteikarten-API (P11 vitrini): desteler, tekrar oturumu, "Gewusst / Nochmal".

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api";

export type DeckStats = { total: number; new: number; due: number; learned: number };

export type Deck = {
  id: string;
  title: string;
  description: string | null;
  level: string;
  level_to: string | null;
  topics: string[];
  stats: DeckStats;
};

export type FlashCard = {
  id: string;
  position: number;
  section: number;
  word: string;
  article: string | null;
  plural: string | null;
  pos: string;
  definition: string;
  example: string | null;
  translation_tr: string | null;
  box: number | null;
  due_at: string | null;
};

export type DeckDetail = Deck & {
  sections: { title: string; tip_tr: string | null }[];
  cards: FlashCard[];
};

export type CardsSummary = {
  due_total: number;
  new_total: number;
  learned_total: number;
  reviewed_today: number;
  streak_days: number;
  suggested_deck: Deck | null;
};

export type ReviewResult = "gewusst" | "nochmal";

export const CARDS_KEY = ["cards"] as const;

export function useDecks() {
  return useQuery({ queryKey: [...CARDS_KEY, "decks"], queryFn: () => apiFetch<Deck[]>("/api/cards/decks") });
}

export function useDeck(id: string) {
  return useQuery({
    queryKey: [...CARDS_KEY, "deck", id],
    queryFn: () => apiFetch<DeckDetail>(`/api/cards/decks/${encodeURIComponent(id)}`),
  });
}

/** Oturum başında bir kez alınır; oturum içindeki sıra istemcide yönetilir (session-core). */
export function useReviewSession(id: string, limit = 20) {
  return useQuery({
    queryKey: [...CARDS_KEY, "session", id, limit],
    queryFn: () => apiFetch<FlashCard[]>(`/api/cards/decks/${encodeURIComponent(id)}/session?limit=${limit}`),
    staleTime: Infinity,
    refetchOnWindowFocus: false,
  });
}

export function useCardsSummary() {
  return useQuery({
    queryKey: [...CARDS_KEY, "summary"],
    queryFn: () => apiFetch<CardsSummary>("/api/cards/summary"),
  });
}

export function useReviewCard() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ cardId, result }: { cardId: string; result: ReviewResult }) =>
      apiFetch<{ card_id: string; box: number; due_at: string; learned: boolean; deck_stats: DeckStats }>(
        `/api/cards/${encodeURIComponent(cardId)}/review`,
        { method: "POST", body: JSON.stringify({ result }) },
      ),
    // Oturum sorgusu (staleTime: Infinity) burada yenilenmez; yalnızca listeler ve özet.
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [...CARDS_KEY, "decks"] });
      qc.invalidateQueries({ queryKey: [...CARDS_KEY, "deck"] });
      qc.invalidateQueries({ queryKey: [...CARDS_KEY, "summary"] });
    },
  });
}
