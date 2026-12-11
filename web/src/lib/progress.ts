"use client";

// İlerleme özeti API'si (P06-T05/T06).

import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api";

export type Tdn = "unter3" | "3" | "4" | "5";

export type SkillSummary = {
  skill: string;
  count: number;
  avg_ratio: number | null;
  avg_ki_score: number | null;
  scaled: number | null;
  tdn: Tdn | null;
  trend: number | null;
  last_at: string | null;
};

export type TaskTypeStat = {
  task_type: string;
  task_type_name: string | null;
  skill: string;
  count: number;
  ratio: number;
};

export type ProgressSummary = {
  days: number;
  since: string;
  skills: SkillSummary[];
  series: { date: string; skill: string; scaled: number; count: number }[];
  task_types: TaskTypeStat[];
  weak_task_types: TaskTypeStat[];
  error_categories: { skill: string; category: string; count: number }[];
  simulations: {
    id: string;
    exam_set_id: string;
    title: string;
    section: string | null;
    finished_at: string;
    raw_score: number;
    max_score: number;
    scaled: number | null;
    tdn: Tdn;
  }[];
  study_seconds_total: number;
  study_seconds_window: number;
};

export function useProgress(days = 30) {
  return useQuery({
    queryKey: ["progress", days],
    queryFn: () => apiFetch<ProgressSummary>(`/api/progress/summary?days=${days}`),
  });
}

/** Panelde gösterilecek bir şey var mı? (yoksa yönlendirici boş durum) */
export function hasProgress(p: ProgressSummary): boolean {
  return p.skills.some((s) => s.count > 0) || p.simulations.length > 0;
}
