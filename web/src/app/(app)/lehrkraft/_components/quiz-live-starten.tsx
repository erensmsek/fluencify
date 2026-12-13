"use client";

// Öğretmen: quiz önizlemesinden canlı oturum açar (P12-T03) ve tahta ekranına geçer.
import { Radio } from "lucide-react";
import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";

import { useLiveStarten } from "../_lib/quiz";

export function QuizLiveStarten({ quizId }: { quizId: string }) {
  const t = useTranslations("quiz.vorschau");
  const router = useRouter();
  const starten = useLiveStarten();

  return (
    <div className="flex flex-col gap-2 rounded-2xl border bg-primary-subtle p-5 sm:flex-row sm:items-center sm:justify-between">
      <p className="text-sm">{t("liveHinweis")}</p>
      <div className="flex flex-col items-start gap-1 sm:items-end">
        <Button
          size="lg"
          disabled={starten.isPending}
          onClick={() =>
            starten.mutate(quizId, { onSuccess: (live) => router.push(`/quiz/tafel/${live.pin}`) })
          }
        >
          <Radio />
          {t("liveStarten")}
        </Button>
        {starten.isError && (
          <p role="alert" className="text-sm text-error">
            {t("liveFehler")}
          </p>
        )}
      </div>
    </div>
  );
}
