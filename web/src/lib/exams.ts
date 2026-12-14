"use client";

// Sınav oturumu API'si (P06-T01/T02).

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api";
import type { AttemptResult, TaskPublic } from "@/lib/tasks";

export type ExamSetTask = {
  task_id: string;
  task_type: string;
  title: string;
  seconds: number;
};

export type ExamSet = {
  id: string;
  kind: string;
  section: string | null;
  exam_format: string;
  title: string;
  total_seconds: number;
  tasks: ExamSetTask[];
};

export type ExamSession = {
  id: string;
  exam_set_id: string;
  title: string;
  section: string | null;
  status: "active" | "finished";
  index: number;
  total: number;
  task: TaskPublic | null;
  attempt_id: string | null;
  deadline: string | null;
  remaining_seconds: number | null;
  task_seconds: number | null;
  server_time: string;
  draft: Record<string, unknown> | null;
  audio_played_at: Record<string, string>;
  speed: number;
  /** Kâğıt modu (P16-T04); dijital oturumlarda null. */
  papier?: PapierState | null;
};

/** Sunucunun kâğıt modu durumu (P16-T04, `ExamSessionOut.papier`). */
export type PapierState = {
  phase: "booklet" | "transfer";
  phase_seconds: number;
  tasks: TaskPublic[];
  answers: Record<string, Record<string, unknown>>;
  transferred: string[];
};

export type ExamTaskResult = {
  index: number;
  task_id: string;
  task_type: string;
  skill: string;
  title: string;
  attempt_id: string | null;
  raw_score: number;
  max_score: number;
};

export type ExamResult = {
  id: string;
  exam_set_id: string;
  title: string;
  section: string | null;
  started_at: string;
  finished_at: string | null;
  raw_score: number;
  max_score: number;
  estimate: {
    method: string;
    scaled: number | null;
    tdn: "unter3" | "3" | "4" | "5";
  };
  by_type: ExamTypeStat[];
  tasks: ExamTaskResult[];
};

export type ExamTypeStat = {
  task_type: string;
  task_type_name: string | null;
  skill: string;
  raw_score: number;
  max_score: number;
  ratio: number;
  weak: boolean;
};

const sessionKey = (id: string) => ["exam-session", id] as const;

export function useExamSets() {
  return useQuery({
    queryKey: ["exam-sets"],
    queryFn: () =>
      apiFetch<{ items: ExamSet[] }>("/api/exam-sets").then((r) => r.items),
  });
}

export function useExamSet(id: string) {
  return useQuery({
    queryKey: ["exam-sets", id],
    queryFn: () =>
      apiFetch<ExamSet>(`/api/exam-sets/${encodeURIComponent(id)}`),
  });
}

export function useStartExam() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({
      examSetId,
      speed = 1,
    }: {
      examSetId: string;
      speed?: number;
    }) =>
      apiFetch<ExamSession>("/api/exam-sessions", {
        method: "POST",
        body: JSON.stringify({ exam_set_id: examSetId, speed }),
      }),
    onSuccess: (s) => qc.setQueryData(sessionKey(s.id), s),
  });
}

export function useExamSession(id: string) {
  return useQuery({
    queryKey: sessionKey(id),
    queryFn: () => apiFetch<ExamSession>(`/api/exam-sessions/${id}/current`),
    refetchOnWindowFocus: true,
    retry: false,
  });
}

type AnswerInput = { taskIndex: number; responses: Record<string, unknown> };

export function useSaveExamAnswer(id: string) {
  return useMutation({
    mutationFn: ({ taskIndex, responses }: AnswerInput) =>
      apiFetch<ExamSession>(`/api/exam-sessions/${id}/answer`, {
        method: "POST",
        body: JSON.stringify({ task_index: taskIndex, responses }),
      }),
  });
}

export function useNextExamTask(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ taskIndex, responses }: AnswerInput) =>
      apiFetch<ExamSession>(`/api/exam-sessions/${id}/next`, {
        method: "POST",
        body: JSON.stringify({ task_index: taskIndex, responses }),
      }),
    onSuccess: (s) => qc.setQueryData(sessionKey(id), s),
    // 409 TASK_CLOSED (süre sunucuda doldu): güncel durumu çek
    onError: () => qc.invalidateQueries({ queryKey: sessionKey(id) }),
  });
}

export function useExamResult(id: string, enabled: boolean) {
  return useQuery({
    queryKey: ["exam-result", id],
    queryFn: () => apiFetch<ExamResult>(`/api/exam-sessions/${id}/result`),
    enabled,
  });
}

/** Biten oturumdaki bir görevin sonucu (çözümler ve açıklamalarla, P06-T04). */
export function useExamAttemptReview(attemptId: string | null) {
  return useQuery({
    queryKey: ["attempt-result", attemptId],
    queryFn: () => apiFetch<AttemptResult>(`/api/attempts/${attemptId}`),
    enabled: !!attemptId,
  });
}
