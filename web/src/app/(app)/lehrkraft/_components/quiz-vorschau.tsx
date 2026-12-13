"use client";

// Öğretmen: quiz önizleme (P12-T01). Doğru cevaplar işaretli, "Live starten" (T03), "Letzte Runden" (P24).
import { CheckCircle2 } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api";
import { cn } from "@/lib/utils";

import { useQuiz, useQuizLoeschen } from "../_lib/quiz";
import { LaufendeQuizze } from "./laufende-quizze";
import { QuizLiveStarten } from "./quiz-live-starten";
import { QuizRunden } from "./quiz-runden";

export function QuizVorschauView() {
  const t = useTranslations("quiz.vorschau");
  const tl = useTranslations("lehrkraft");
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const { data, isPending, error } = useQuiz(id);
  const loeschen = useQuizLoeschen();
  const [bestaetigen, setBestaetigen] = useState(false);

  if (isPending) return <Loading />;
  if (error) {
    const status = error instanceof ApiError ? error.status : 0;
    return (
      <StatusPanel
        headingLevel="h1"
        title={status === 403 ? tl("keinZugriff.titel") : status === 404 ? t("nichtGefunden") : tl("fehler")}
      />
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <Link href="/lehrkraft/quiz" className="text-sm font-medium text-primary underline-offset-4 hover:underline">
        ← {t("zurueck")}
      </Link>
      <PageTitle
        eyebrow={t("eyebrow")}
        title={data.title}
        subtitle={t("meta", { n: data.question_count, s: data.question_seconds })}
      />
      <LaufendeQuizze quizId={data.id} beenden />
      <QuizLiveStarten quizId={data.id} />
      <QuizRunden runs={data.runs ?? []} />
      <ol className="flex flex-col gap-3">
        {data.questions.map((q, i) => (
          <li key={q.key} className="flex flex-col gap-2 rounded-2xl border bg-surface p-5">
            <p className="text-sm text-muted-foreground">{t("frage", { n: i + 1 })}</p>
            <p className="font-medium">{q.prompt}</p>
            <ul className="grid gap-2 sm:grid-cols-2">
              {q.options.map((o) => (
                <li
                  key={o.id}
                  className={cn(
                    "flex items-center gap-2 rounded-lg border px-3 py-2 text-sm",
                    o.id === q.answer && "border-success bg-success-subtle font-semibold",
                  )}
                >
                  {o.id === q.answer && <CheckCircle2 aria-label={t("richtig")} className="size-4 text-success" />}
                  {o.text}
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ol>
      <div className="flex gap-2">
        {bestaetigen ? (
          <>
            <Button
              variant="outline"
              className="text-error"
              disabled={loeschen.isPending}
              onClick={() => loeschen.mutate(data.id, { onSuccess: () => router.push("/lehrkraft/quiz") })}
            >
              {t("wirklichLoeschen")}
            </Button>
            <Button variant="ghost" onClick={() => setBestaetigen(false)}>
              {t("abbrechen")}
            </Button>
          </>
        ) : (
          <Button variant="ghost" onClick={() => setBestaetigen(true)}>
            {t("loeschen")}
          </Button>
        )}
      </div>
    </div>
  );
}
