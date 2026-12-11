"use client";

// Katalog ve deneme API'si için tipler ve TanStack Query kancaları (P02-T04/T05).
// Tipler api/app/content/public.py ve api/app/attempts/schemas.py ile aynı tutulmalı.

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api";

// Katalog sekmeleri: dört sınav becerisi + Wortschatz/Grammatik alıştırmaları.
export const SKILLS = ["lesen", "hoeren", "schreiben", "sprechen", "wortschatz", "grammatik"] as const;
export type Skill = (typeof SKILLS)[number];
export const LEVELS = ["A1", "A2", "B1", "B2", "C1"] as const;
export type Level = (typeof LEVELS)[number];

export type Option = { id: string; text: string };

type ItemBase = { id: string; prompt: string | null; max_points: number };

export type SingleChoiceItem = ItemBase & { type: "single_choice"; options: Option[] };
export type GapSelectItem = ItemBase & {
  type: "gap_select";
  text: string;
  gaps: { id: string; options: Option[] }[];
};
export type OrderItem = ItemBase & { type: "order"; parts: Option[] };
export type MatchItem = ItemBase & { type: "match"; targets: Option[]; options: Option[] };
export type CategoryItem = ItemBase & {
  type: "category";
  categories: Option[];
  statements: Option[];
};
export type TextSelectItem = ItemBase & {
  type: "text_select";
  segments: { id: string; text: string; selectable: boolean }[];
  select_count: number;
};
export type ShortAnswerItem = ItemBase & { type: "short_answer"; max_words: number | null };
export type OpenTextItem = ItemBase & {
  type: "open_text";
  min_words: number | null;
  max_words: number | null;
};
export type SpeechItem = ItemBase & { type: "speech" };

export type Item =
  | SingleChoiceItem
  | GapSelectItem
  | OrderItem
  | MatchItem
  | CategoryItem
  | TextSelectItem
  | ShortAnswerItem
  | OpenTextItem
  | SpeechItem;

export type Stimulus = {
  id: string;
  kind: string;
  title: string | null;
  body: string | null;
  src: string | null;
  alt: string | null;
  /** Grafik verisi (chart); görsel yoksa tablo olarak gösterilir. */
  data?: unknown;
};

export type LastAttempt = { raw_score: number | null; max_score: number; submitted_at: string | null };

export type TaskSummary = {
  id: string;
  task_type: string;
  task_type_name: string | null;
  exam_format: "digital" | "papier" | null;
  skill: Skill;
  level: Level;
  topics: string[];
  title: string;
  work_seconds: number | null;
  max_score: number;
  is_example: boolean;
  last_attempt: LastAttempt | null;
};

export type TaskList = { items: TaskSummary[]; total: number; limit: number; offset: number };

export type TaskPublic = Omit<TaskSummary, "last_attempt" | "work_seconds" | "is_example"> & {
  instructions: string;
  timing: { work_seconds: number | null; prep_seconds: number | null; answer_seconds: number | null };
  stimulus: Stimulus[];
  items: Item[];
  strategy_id: string | null;
};

export type StrategyCard = {
  id: string;
  title: string;
  ziel: string;
  schritte: string[];
  typische_fehler: string[];
  zeitmanagement: string | null;
  redemittel: string[];
};

export type ItemResult = {
  item_id: string;
  type: Item["type"];
  response: unknown;
  points: number;
  max_points: number;
  is_correct: boolean;
  needs_review: boolean;
  auto_scored: boolean;
  solution: unknown;
  explanation: string | null;
};

export type AttemptResult = {
  id: string;
  task_id: string;
  mode: string;
  status: string;
  raw_score: number | null;
  max_score: number;
  submitted_at: string | null;
  items: ItemResult[];
};

export type AttemptSummary = {
  id: string;
  task_id: string;
  task_title: string;
  task_type: string;
  skill: Skill;
  level: Level;
  raw_score: number | null;
  max_score: number;
  submitted_at: string | null;
};

export type TaskFilters = { skill?: string; level?: string; task_type?: string };

function query(params: Record<string, string | undefined>) {
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) if (v) qs.set(k, v);
  return qs.toString();
}

export function useTasks(filters: TaskFilters) {
  return useQuery({
    queryKey: ["tasks", filters],
    queryFn: () => apiFetch<TaskList>(`/api/tasks?${query({ ...filters, limit: "100" })}`),
  });
}

export function useTask(id: string) {
  return useQuery({
    queryKey: ["task", id],
    queryFn: () => apiFetch<TaskPublic>(`/api/tasks/${encodeURIComponent(id)}`),
    staleTime: 5 * 60_000,
  });
}

export function useStrategy(taskType: string | null | undefined, enabled: boolean) {
  return useQuery({
    queryKey: ["strategy", taskType],
    queryFn: () => apiFetch<StrategyCard>(`/api/strategies/${encodeURIComponent(taskType!)}`),
    enabled: enabled && !!taskType,
    retry: false,
    staleTime: 30 * 60_000,
  });
}

export function useRecentAttempts(limit = 5) {
  return useQuery({
    queryKey: ["attempts", "recent", limit],
    queryFn: () => apiFetch<{ items: AttemptSummary[] }>(`/api/attempts?limit=${limit}`),
  });
}

/** Deneme başlatır ve cevapları gönderir (iki istek, tek adım). */
export function useSubmitTask(taskId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (responses: Record<string, unknown>) => {
      const attempt = await apiFetch<{ id: string }>("/api/attempts", {
        method: "POST",
        body: JSON.stringify({ task_id: taskId, mode: "practice" }),
      });
      return apiFetch<AttemptResult>(`/api/attempts/${attempt.id}/submit`, {
        method: "POST",
        body: JSON.stringify({ responses }),
      });
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["tasks"] });
      qc.invalidateQueries({ queryKey: ["attempts"] });
    },
  });
}
