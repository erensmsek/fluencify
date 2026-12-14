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
  timing: {
    work_seconds: number | null;
    prep_seconds: number | null;
    answer_seconds: number | null;
    /** Hören: soruları okuma süresi (sınav modunda ses bundan sonra başlar) */
    preview_seconds?: number | null;
    /** Hören: ses bittikten sonra cevapları tamamlama süresi */
    review_seconds?: number | null;
    /** Sprechen (SPR-3): Lesetext bu kadar saniye görünür, sonra gizlenir */
    stimulus_visible_seconds?: number | null;
    listen_count?: number | null;
  };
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

export type AttemptMode = "practice" | "exam";

export type Attempt = {
  id: string;
  task_id: string;
  mode: AttemptMode;
  status: string;
  started_at: string;
  /** stimulus_id → ilk çalınma anı (ISO). Sınav modunda tek dinleme kuralı (P03-T03). */
  audio_played_at: Record<string, string>;
};

export type Transcript = { stimulus_id: string; kind: string; transcript: string };

/** exam_format: kullanıcının TestDaF sürümü (P16-T02); sürümden bağımsız görevler de döner. */
export type TaskFilters = { skill?: string; level?: string; task_type?: string; exam_format?: string };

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

/** Ses/video transkriptleri (alıştırma modunda dinledikten sonra). Sınav sırasında 403 döner. */
export function useTranscripts(taskId: string, enabled: boolean) {
  return useQuery({
    queryKey: ["transcripts", taskId],
    queryFn: () =>
      apiFetch<{ items: Transcript[] }>(`/api/tasks/${encodeURIComponent(taskId)}/transcripts`),
    enabled,
    retry: false,
    staleTime: 30 * 60_000,
  });
}

const examAttemptKey = (taskId: string) => ["attempt", "exam", taskId] as const;

/**
 * Sınav modu denemesi: açık deneme varsa sunucu onu döndürür (sayfa yenilendiğinde dinleme
 * durumu korunur), yoksa yenisini başlatır.
 */
export function useExamAttempt(taskId: string, enabled: boolean) {
  return useQuery({
    queryKey: examAttemptKey(taskId),
    queryFn: () =>
      apiFetch<Attempt>("/api/attempts", {
        method: "POST",
        body: JSON.stringify({ task_id: taskId, mode: "exam" }),
      }),
    enabled,
    staleTime: Number.POSITIVE_INFINITY,
    gcTime: 0,
    retry: false,
    refetchOnWindowFocus: false,
    refetchOnReconnect: false,
  });
}

/** Sesin çalmaya başladığını kaydeder; ilk zaman damgası korunur. */
export function useMarkAudioPlayed(taskId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ attemptId, stimulusId }: { attemptId: string; stimulusId: string }) =>
      apiFetch<Attempt>(
        `/api/attempts/${attemptId}/audio/${encodeURIComponent(stimulusId)}/played`,
        { method: "POST" },
      ),
    onSuccess: (attempt) => qc.setQueryData(examAttemptKey(taskId), attempt),
  });
}

/** Yeni bir sınav modu denemesi için önbelleği temizler (ör. "Nochmal" sonrasında). */
export function useResetExamAttempt(taskId: string) {
  const qc = useQueryClient();
  return () => qc.resetQueries({ queryKey: examAttemptKey(taskId) });
}

/**
 * Cevapları gönderir. `attemptId` verilmezse önce alıştırma denemesi başlatılır (iki istek,
 * tek adım); sınav modunda açık denemenin kimliği verilir.
 */
export function useSubmitTask(taskId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({
      responses,
      attemptId,
    }: {
      responses: Record<string, unknown>;
      attemptId?: string;
    }) => {
      const id =
        attemptId ??
        (
          await apiFetch<{ id: string }>("/api/attempts", {
            method: "POST",
            body: JSON.stringify({ task_id: taskId, mode: "practice" }),
          })
        ).id;
      return apiFetch<AttemptResult>(`/api/attempts/${id}/submit`, {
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
