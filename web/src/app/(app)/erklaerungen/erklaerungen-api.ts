"use client";

// Konu anlatımları API'si (api/app/erklaerungen/router.py).

import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api";

import { listQuery } from "./erklaerungen-core";

export type ListItem = {
  id: string;
  title: string;
  level: string;
  category: string;
  summary: string;
  topics: string[];
  viewed: boolean;
  check_correct: number | null;
  check_total: number | null;
};

export type Block =
  | { type: "text"; text: string }
  | { type: "table"; caption: string | null; header: string[]; rows: string[][] }
  | { type: "example"; text: string; highlight: string[]; note: string | null }
  | { type: "merke"; title: string | null; text: string }
  | { type: "fehler"; wrong: string; right: string; note: string | null }
  | { type: "hinweis_tr"; text: string };

export type CheckQuestion = { id: string; prompt: string; options: { id: string; text: string }[] };

export type Erklaerung = Omit<ListItem, "viewed" | "check_correct" | "check_total"> & {
  related_tasks: string[];
  blocks: Block[];
  check: CheckQuestion[];
  last_check: { correct: number; total: number } | null;
};

export type CheckOut = {
  correct: number;
  total: number;
  results: { item_id: string; correct: boolean; answer: string; explanation: string; block: number | null }[];
};

export function useErklaerungen(f: { level: string; category: string; q: string }) {
  return useQuery({
    queryKey: ["erklaerungen", f.level, f.category, f.q.trim()],
    queryFn: () => apiFetch<ListItem[]>(`/api/erklaerungen${listQuery(f)}`),
    placeholderData: (prev) => prev,
  });
}

export function useErklaerung(id: string) {
  return useQuery({
    queryKey: ["erklaerung", id],
    queryFn: () => apiFetch<Erklaerung>(`/api/erklaerungen/${encodeURIComponent(id)}`),
    retry: false,
  });
}

export function submitCheck(id: string, answers: Record<string, string>) {
  return apiFetch<CheckOut>(`/api/erklaerungen/${encodeURIComponent(id)}/check`, {
    method: "POST",
    body: JSON.stringify({
      answers: Object.entries(answers).map(([item_id, option_id]) => ({ item_id, option_id })),
    }),
  });
}
