"use client";

// Konuşma gönderimi (P05-T03): deneme oluştur → denemeyi kapat → kaydı yükle (kuyruğa girer).
// Durum sorgusu yazma ile aynıdır (`useSubmission`).

import { useMutation, useQueryClient } from "@tanstack/react-query";

import { apiFetch, apiUpload } from "@/lib/api";
import { extensionFor } from "@/lib/recorder-core";
import type { SubmissionStatus } from "@/lib/writing-core";

type SendInput = {
  taskId: string;
  blob: Blob;
  mime: string;
  mode?: "practice" | "exam";
};

export function useSendSpeaking() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({
      taskId,
      blob,
      mime,
      mode = "practice",
    }: SendInput) => {
      const attempt = await apiFetch<{ id: string }>("/api/attempts", {
        method: "POST",
        body: JSON.stringify({ task_id: taskId, mode }),
      });
      // Konuşmada cevap kaydı yok: asıl içerik gönderimin transkriptidir.
      await apiFetch(`/api/attempts/${attempt.id}/submit`, {
        method: "POST",
        body: JSON.stringify({ responses: {} }),
      });
      const form = new FormData();
      form.append("attempt_id", attempt.id);
      const type = (mime || blob.type || "audio/webm").split(";")[0];
      form.append(
        "audio",
        new File([blob], `aufnahme.${extensionFor(type)}`, { type }),
      );
      return apiUpload<{ id: string; status: SubmissionStatus }>(
        "/api/submissions/speaking",
        form,
      );
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["tasks"] });
      qc.invalidateQueries({ queryKey: ["attempts"] });
    },
  });
}
