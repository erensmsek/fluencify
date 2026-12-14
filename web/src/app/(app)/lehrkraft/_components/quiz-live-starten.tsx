"use client";

// Öğretmen: quiz önizlemesinden canlı oturum açar (P12-T03) ve tahta ekranına geçer.
// Sınıf seçilirse o sınıfın öğrencileri açık oturumu uygulamada görür (/klassen, PIN hazır).
import { Radio } from "lucide-react";
import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { useId, useState } from "react";

import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { NativeSelect } from "@/components/ui/native-select";

import { useKlassen } from "../_lib/lehrkraft";
import { offeneSitzungFuer } from "../_lib/live-quiz-anzeige";
import { useLiveSitzungen, useLiveStarten } from "../_lib/quiz";

const OHNE = "";

export function QuizLiveStarten({ quizId }: { quizId: string }) {
  const t = useTranslations("quiz.vorschau");
  const router = useRouter();
  const id = useId();
  const starten = useLiveStarten();
  const { data: klassen } = useKlassen();
  const { data: sitzungen, isPending: sitzungenLaden } = useLiveSitzungen();
  // null = kullanıcı henüz seçmedi → ilk sınıf önerilir
  const [gewaehlt, setGewaehlt] = useState<string | null>(null);
  const klasse = gewaehlt ?? klassen?.[0]?.id ?? OHNE;

  // Bu quiz zaten canlı oynanıyorsa ikinci oturum açılmasın: yerine "Laufendes Quiz" şeridi
  // (Zur Tafel / Sitzung beenden) görünür. Liste yüklenirken de düğme gösterilmez.
  if (sitzungenLaden || offeneSitzungFuer(sitzungen, quizId)) return null;

  return (
    <div className="flex flex-col gap-4 rounded-2xl border bg-primary-subtle p-5 sm:flex-row sm:items-end sm:justify-between">
      <div className="flex flex-col gap-3">
        <p className="text-sm">{t("liveHinweis")}</p>
        {klassen && klassen.length > 0 && (
          <div className="flex max-w-sm flex-col gap-1.5">
            <Label htmlFor={`${id}-klasse`}>{t("fuerKlasse")}</Label>
            <NativeSelect
              id={`${id}-klasse`}
              value={klasse}
              onChange={(e) => setGewaehlt(e.target.value)}
              aria-describedby={`${id}-klasse-hinweis`}
            >
              {klassen.map((k) => (
                <option key={k.id} value={k.id}>
                  {k.name}
                </option>
              ))}
              <option value={OHNE}>{t("ohneKlasse")}</option>
            </NativeSelect>
            <p id={`${id}-klasse-hinweis`} className="text-xs text-muted-foreground">
              {t("klasseHinweis")}
            </p>
          </div>
        )}
      </div>
      <div className="flex flex-col items-start gap-1 sm:items-end">
        <Button
          size="lg"
          disabled={starten.isPending}
          onClick={() =>
            starten.mutate(
              { quizId, classId: klasse || null },
              { onSuccess: (live) => router.push(`/quiz/tafel/${live.pin}`) },
            )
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
