// Canlı quiz vitrini (P12) — öğretmen tarafı veri kancaları. Klasör A4'e ait.
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { ApiError, apiFetch } from "@/lib/api";

export type QuizOption = { id: string; text: string };
export type QuizFrage = {
  key: string;
  task_id: string;
  item_id: string;
  gap_id: string | null;
  prompt: string;
  options: QuizOption[];
  answer: string;
};
export type KandidatFrage = QuizFrage & { task_title: string; skill: string; level: string };
export type QuizSummary = {
  id: string;
  title: string;
  question_seconds: number;
  question_count: number;
  created_at: string;
  last_run_at: string | null;
};
export type QuizRunde = {
  id: string;
  started_at: string;
  finished_at: string;
  leaderboard: { rank: number; nickname: string; score: number; correct: number }[];
  question_stats: { key: string; prompt: string; correct: number; answered: number; players: number }[];
};
export type Quiz = QuizSummary & { questions: QuizFrage[]; runs: QuizRunde[] };

const QUIZZE_KEY = ["lehrkraft", "quiz"] as const;

export function useKandidaten(skill: string) {
  return useQuery({
    queryKey: ["lehrkraft", "quiz", "fragen", skill],
    queryFn: () =>
      apiFetch<KandidatFrage[]>(`/api/lehrkraft/quiz/fragen${skill ? `?skill=${encodeURIComponent(skill)}` : ""}`),
    staleTime: 5 * 60_000,
  });
}

export function useQuizze() {
  return useQuery({ queryKey: QUIZZE_KEY, queryFn: () => apiFetch<QuizSummary[]>("/api/lehrkraft/quiz") });
}

export function useQuiz(id: string) {
  return useQuery({
    queryKey: [...QUIZZE_KEY, id],
    queryFn: () => apiFetch<Quiz>(`/api/lehrkraft/quiz/${encodeURIComponent(id)}`),
    retry: (count, e) => !(e instanceof ApiError && [403, 404].includes(e.status)) && count < 2,
  });
}

export function useQuizAnlegen() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: { title: string; question_seconds: number; question_keys: string[] }) =>
      apiFetch<Quiz>("/api/lehrkraft/quiz", { method: "POST", body: JSON.stringify(body) }),
    onSuccess: () => qc.invalidateQueries({ queryKey: QUIZZE_KEY }),
  });
}

export function useQuizLoeschen() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => apiFetch<void>(`/api/lehrkraft/quiz/${id}`, { method: "DELETE" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: QUIZZE_KEY }),
  });
}

export const QUIZ_SEKUNDEN = [10, 15, 20, 30, 45, 60] as const;
export const EMPFOHLEN = { min: 5, max: 10, limit: 20 } as const;

export type LiveSitzung = { pin: string; title: string; state: string; players: number };

/** P12-T03: canlı oturum aç (6 haneli PIN). */
export function useLiveStarten() {
  return useMutation({
    mutationFn: (id: string) => apiFetch<LiveSitzung>(`/api/lehrkraft/quiz/${id}/live`, { method: "POST" }),
  });
}
