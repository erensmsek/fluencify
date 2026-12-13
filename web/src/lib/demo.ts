"use client";

// Demo yardımcıları (P07-T01): yalnızca sunucu DEMO_MODE=true ise görünür.

import { useQuery } from "@tanstack/react-query";

import { ApiError, apiFetch } from "@/lib/api";

export type DemoAnswer = {
  task_id: string;
  kind: "writing" | "speaking";
  text: string | null;
  audio_url: string | null;
};

export function useDemoMode(): boolean {
  const { data } = useQuery({
    queryKey: ["health"],
    queryFn: () => apiFetch<{ demo_mode?: boolean }>("/api/health"),
    staleTime: Infinity,
  });
  return data?.demo_mode === true;
}

/** Görevin hazır demo cevabı; demo kapalıysa ya da cevap yoksa null. */
export function useDemoAnswer(taskId: string): DemoAnswer | null {
  const demo = useDemoMode();
  const { data } = useQuery({
    queryKey: ["demo-answer", taskId],
    enabled: demo,
    staleTime: Infinity,
    retry: false,
    queryFn: async () => {
      try {
        return await apiFetch<DemoAnswer>(`/api/demo/answers/${encodeURIComponent(taskId)}`);
      } catch (e) {
        if (e instanceof ApiError && e.status === 404) return null;
        throw e;
      }
    },
  });
  return demo ? (data ?? null) : null;
}
