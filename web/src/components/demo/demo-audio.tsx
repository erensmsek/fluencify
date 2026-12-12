"use client";

import { FileAudio, Sparkles } from "lucide-react";
import { useTranslations } from "next-intl";
import { useId, useState } from "react";

import type { Recording } from "@/components/speaking/use-recorder";
import { Button } from "@/components/ui/button";
import { useDemoAnswer, useDemoMode } from "@/lib/demo";

async function toRecording(blob: Blob, mime: string): Promise<Recording> {
  const url = URL.createObjectURL(blob);
  const durationMs = await new Promise<number>((resolve) => {
    const a = new Audio();
    a.preload = "metadata";
    a.onloadedmetadata = () => resolve(Number.isFinite(a.duration) ? a.duration * 1000 : 0);
    a.onerror = () => resolve(0);
    a.src = url;
  });
  return { blob, url, mime, durationMs };
}

/**
 * Demo (P07-T01): mikrofon yerine hazır kayıt (sunucudaki demo cevabı) ya da seçilen ses dosyası
 * gönderilir. Yalnızca DEMO_MODE'da ve alıştırma modunda görünür.
 */
export function DemoAudio({ taskId, onSubmit }: { taskId: string; onSubmit: (rec: Recording) => void }) {
  const t = useTranslations("demo");
  const demo = useDemoMode();
  const answer = useDemoAnswer(taskId);
  const inputId = useId();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);
  if (!demo) return null;

  const send = async (load: () => Promise<Recording>) => {
    setBusy(true);
    setError(false);
    try {
      onSubmit(await load());
    } catch {
      setError(true);
      setBusy(false);
    }
  };

  return (
    <div className="flex flex-col gap-2 rounded-[10px] border border-dashed px-3 py-3 text-sm">
      <span className="text-muted-foreground">{t("audioHinweis")}</span>
      <div className="flex flex-wrap items-center gap-2">
        {answer?.audio_url && (
          <Button
            size="sm"
            variant="outline"
            disabled={busy}
            onClick={() =>
              void send(async () => {
                const res = await fetch(answer.audio_url!);
                if (!res.ok) throw new Error(String(res.status));
                const blob = await res.blob();
                return toRecording(blob, blob.type || "audio/mpeg");
              })
            }
          >
            <Sparkles />
            {t("aufnahmeVerwenden")}
          </Button>
        )}
        <label
          htmlFor={inputId}
          className="inline-flex h-8 cursor-pointer items-center gap-1.5 rounded-lg border px-3 text-[0.8125rem] font-medium focus-within:ring-3 focus-within:ring-tinte-200"
        >
          <FileAudio aria-hidden className="size-3.5" />
          {t("dateiHochladen")}
          <input
            id={inputId}
            type="file"
            accept="audio/*"
            className="sr-only"
            disabled={busy}
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) void send(() => toRecording(file, file.type || "audio/mpeg"));
            }}
          />
        </label>
      </div>
      {error && <p className="text-error">{t("fehler")}</p>}
    </div>
  );
}
