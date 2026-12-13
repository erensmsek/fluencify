"use client";

// Öğretmen: açık canlı oturumlar → "Zur Tafel" (tahtayı aynı PIN'le yeniden açar, oyun sürer).
// Panelde (hepsi), sınıf detayında (o sınıfa bağlı olanlar) ve quiz önizlemesinde (o quiz'in
// oturumları, "Sitzung beenden" ile) gösterilir. Açık oturum yoksa hiçbir şey çizmez.
import { MonitorPlay, Radio } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { Button, buttonVariants } from "@/components/ui/button";

import { type LiveSitzung, useLiveSitzungen, useSitzungBeenden } from "../_lib/quiz";

export function LaufendeQuizze({
  quizId,
  classId,
  beenden = false,
}: {
  quizId?: string;
  classId?: string;
  beenden?: boolean;
}) {
  const t = useTranslations("quiz.laufend");
  const { data } = useLiveSitzungen();
  const liste = (data ?? []).filter(
    (s) => (!quizId || s.quiz_id === quizId) && (!classId || s.class_id === classId),
  );
  if (liste.length === 0) return null;
  return (
    <section aria-label={t("titel")} className="flex flex-col gap-2">
      {liste.map((s) => (
        <Zeile key={s.pin} sitzung={s} beenden={beenden} />
      ))}
    </section>
  );
}

function Zeile({ sitzung: s, beenden }: { sitzung: LiveSitzung; beenden: boolean }) {
  const t = useTranslations("quiz.laufend");
  const ende = useSitzungBeenden();
  const [fragen, setFragen] = useState(false);
  return (
    <div className="flex flex-col gap-3 rounded-2xl border border-primary bg-primary-subtle px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex items-start gap-3">
        <Radio aria-hidden className="mt-0.5 size-5 shrink-0 text-primary" />
        <div className="flex flex-col gap-0.5">
          <p className="font-semibold">
            {t("titel")}: {s.title}
          </p>
          <p className="text-sm text-muted-foreground">
            {t("pin")} <span className="font-mono font-bold tracking-widest text-foreground">{s.pin}</span>
            {" · "}
            {t("spieler", { n: s.players })}
            {s.class_name && <> · {t("klasse", { name: s.class_name })}</>}
          </p>
        </div>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <Link href={`/quiz/tafel/${s.pin}`} className={buttonVariants({ size: "sm" })}>
          <MonitorPlay />
          {t("zurTafel")}
        </Link>
        {beenden &&
          (fragen ? (
            <>
              <Button
                size="sm"
                variant="outline"
                className="text-error"
                disabled={ende.isPending}
                onClick={() => ende.mutate(s.pin)}
              >
                {t("wirklichBeenden")}
              </Button>
              <Button size="sm" variant="ghost" onClick={() => setFragen(false)}>
                {t("abbrechen")}
              </Button>
            </>
          ) : (
            <Button size="sm" variant="ghost" onClick={() => setFragen(true)}>
              {t("beenden")}
            </Button>
          ))}
        {ende.isError && (
          <p role="alert" className="w-full text-sm text-error">
            {t("fehler")}
          </p>
        )}
      </div>
    </div>
  );
}
