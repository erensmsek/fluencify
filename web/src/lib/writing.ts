"use client";

// Yazma gönderimi API'si için tipler ve TanStack Query kancaları (P04-T06).
// Tipler api/app/submissions/schemas.py ile aynı tutulmalı.

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api";
import { isFinished, type SubmissionStatus } from "@/lib/writing-core";

export type Annotation = {
  start: number;
  end: number;
  category: string;
  source: string;
  original: string;
  suggestion: string | null;
  explanation: string | null;
};

/** Arayüzde her zaman "KI-Einschätzung" olarak etiketlenir (CLAUDE.md §3). */
export type WritingFeedback = {
  score: number | null;
  criteria: Record<string, unknown>;
  summary: string | null;
  improved_version: string | null;
  provider: string | null;
  model: string | null;
  from_cache: boolean;
  annotations: Annotation[];
};

export type Submission = {
  id: string;
  attempt_id: string;
  kind: "writing" | "speaking";
  status: SubmissionStatus;
  text: string | null;
  error_code: string | null;
  attempts_count: number;
  can_retry: boolean;
  created_at: string;
  finished_at: string | null;
  feedback: WritingFeedback | null;
  /** Konuşma (P05): STT'den hemen sonra dolar, değerlendirme bitmeden. */
  transcript?: string | null;
  duration_sec?: number | null;
  speech_metrics?: SpeechMetrics | null;
  /** Bu kullanıcı geri bildirimi "Feedback melden" ile bildirdi mi? */
  reported: boolean;
};

/** Akıcılık ölçüleri; arayüzde "Flüssigkeit (Schätzung)". Telaffuz ölçülmez. */
export type SpeechMetrics = {
  speaking_seconds: number;
  word_count: number;
  words_per_minute: number;
  pause_count: number;
  long_pause_count: number;
  filler_count: number;
  speaking_time_ratio: number;
  mean_word_confidence: number | null;
  fluency_band: "niedrig" | "mittel" | "hoch";
  fillers: string[];
  /** [Wort, Start, Ende] (s) – für Pausen im Transkript. */
  words?: [string, number, number][];
};

const POLL_MS = 2000;

/** Gönderimi `done`/`failed` olana kadar 2 sn'de bir sorgular. */
export function useSubmission(id: string | null) {
  return useQuery({
    queryKey: ["submission", id],
    queryFn: () =>
      apiFetch<Submission>(`/api/submissions/${encodeURIComponent(id!)}`),
    enabled: !!id,
    refetchInterval: (q) =>
      isFinished(q.state.data?.status) ? false : POLL_MS,
    // Sekme arka plandayken de sorgulamaya devam et: öğrenci beklerken başka sekmeye geçebilir.
    refetchIntervalInBackground: true,
    retry: 2,
  });
}

/** Gönderim adımları arasında saklanan ilerleme (taslakla birlikte localStorage'a yazılır). */
export type SendProgress = {
  attemptId: string | null;
  attemptSubmitted: boolean;
};

type SendInput = {
  taskId: string;
  itemId: string;
  text: string;
  progress: SendProgress;
  /** Her adım bitince çağrılır: sayfa o sırada yenilense bile adım tekrarlanmaz. */
  onProgress: (p: SendProgress) => void;
};

/**
 * Metni gönderir. Üç adım: deneme oluştur → denemeyi kapat (cevap kaydı, geçmişte görünsün)
 * → yazma gönderimi (kuyruğa girer). Daha önce tamamlanan adımlar atlanır; böylece hata sonrası
 * "Erneut senden" aynı denemeyi kullanır. Yazma görevlerinde asıl metin `submissions.text`'tir.
 */
export function useSendWriting() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({
      taskId,
      itemId,
      text,
      progress,
      onProgress,
    }: SendInput) => {
      const p = { ...progress };
      if (!p.attemptId) {
        // Not: API şimdilik yalnızca "practice" kabul ediyor; sınav modu P06'da eklenecek.
        const attempt = await apiFetch<{ id: string }>("/api/attempts", {
          method: "POST",
          body: JSON.stringify({ task_id: taskId, mode: "practice" }),
        });
        p.attemptId = attempt.id;
        onProgress({ ...p });
      }
      if (!p.attemptSubmitted) {
        await apiFetch(`/api/attempts/${p.attemptId}/submit`, {
          method: "POST",
          body: JSON.stringify({ responses: { [itemId]: text } }),
        });
        p.attemptSubmitted = true;
        onProgress({ ...p });
      }
      return apiFetch<{ id: string; status: SubmissionStatus }>(
        "/api/submissions/writing",
        {
          method: "POST",
          body: JSON.stringify({ attempt_id: p.attemptId, text }),
        },
      );
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["tasks"] });
      qc.invalidateQueries({ queryKey: ["attempts"] });
    },
  });
}

/** Başarısız gönderimi aynı metinle yeniden kuyruğa alır (en fazla 3 deneme, API sınırı). */
export function useRetrySubmission() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) =>
      apiFetch<Submission>(`/api/submissions/${encodeURIComponent(id)}/retry`, {
        method: "POST",
      }),
    onSuccess: (sub) => qc.setQueryData(["submission", sub.id], sub),
  });
}

export const REPORT_REASONS = [
  "bewertung",
  "fehlermarkierung",
  "unverstaendlich",
  "sonstiges",
] as const;
export type ReportReason = (typeof REPORT_REASONS)[number];

/** "Feedback melden": gerekçe ve isteğe bağlı yorumla kaydedilir (P04-T07). */
export function useReportFeedback(submissionId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: { reason: ReportReason; comment?: string }) =>
      apiFetch<{ id: string }>(
        `/api/submissions/${encodeURIComponent(submissionId)}/report`,
        {
          method: "POST",
          body: JSON.stringify(body),
        },
      ),
    onSuccess: () =>
      qc.setQueryData<Submission>(["submission", submissionId], (s) =>
        s ? { ...s, reported: true } : s,
      ),
  });
}
