"use client";

// Öğrenci: canlı quiz'e uygulama içinden giriş (/klassen ve panel). Görünme kuralı:
// _lib/live-quiz-anzeige.ts (öğretmende gizli; açık oturum → PIN dolu, yoksa sade kart).
// Sınıfında açık oturum varsa "Jetzt läuft ein Quiz – beitreten" → /quiz?pin=… (PIN sorulmaz),
// yoksa sade "Live-Quiz beitreten" → /quiz. Misafir (hesapsız) katılım /quiz'de aynen sürer.
import { Radio, Zap } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";

import { buttonVariants } from "@/components/ui/button";
import { useCurrentUser } from "@/lib/auth";

import { useOffeneQuizze } from "../_lib/lehrkraft";
import { liveQuizKartenModus } from "../_lib/live-quiz-anzeige";

/** Panel (dashboard) için: öğretmen ve yönetici hesabında görünmez, sorgu da atılmaz. */
export function LiveQuizKarteFuerLernende() {
  const { data: user } = useCurrentUser();
  if (!user || liveQuizKartenModus(user.role, 0) === "versteckt") return null;
  return <LiveQuizKarte />;
}

export function LiveQuizKarte() {
  const t = useTranslations("lehrkraft.meine.liveQuiz");
  const { data } = useOffeneQuizze();
  const offen = data ?? [];

  if (liveQuizKartenModus(null, offen.length) === "laeuft") {
    return (
      <section aria-label={t("laeuft")} className="flex flex-col gap-2">
        {offen.map((q) => (
          <div
            key={q.pin}
            className="flex flex-col gap-3 rounded-2xl border border-primary bg-primary-subtle px-5 py-4 sm:flex-row sm:items-center sm:justify-between"
          >
            <div className="flex items-start gap-3">
              <Radio aria-hidden className="mt-0.5 size-5 shrink-0 text-primary" />
              <div className="flex flex-col gap-0.5">
                <p className="font-semibold">{t("laeuft")}</p>
                <p className="text-sm text-muted-foreground">
                  {t("laeuftText", { title: q.title, klasse: q.class_name ?? "none" })}
                </p>
              </div>
            </div>
            <Link href={`/quiz?pin=${q.pin}`} className={buttonVariants()}>
              {t("pin", { pin: q.pin })}
            </Link>
          </div>
        ))}
      </section>
    );
  }

  return (
    <div className="flex flex-col gap-3 rounded-2xl border bg-surface px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex items-start gap-3">
        <Zap aria-hidden className="mt-0.5 size-5 shrink-0 text-primary" />
        <div className="flex flex-col gap-0.5">
          <p className="font-semibold">{t("titel")}</p>
          <p className="text-sm text-muted-foreground">{t("text")}</p>
        </div>
      </div>
      <Link href="/quiz" className={buttonVariants({ variant: "outline" })}>
        {t("beitreten")}
      </Link>
    </div>
  );
}
