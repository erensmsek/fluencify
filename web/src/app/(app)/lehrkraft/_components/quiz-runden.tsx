"use client";

// Quiz önizlemesi: biten canlı oturumlar (P12-T02'de kaydedilir, P24 demo verisinde de var).
// En yeni oturum açık, eskiler katlanmış. Sıralama + soru başına doğru cevap oranı.
import { Trophy } from "lucide-react";
import { useTranslations } from "next-intl";

import { cn } from "@/lib/utils";

import { formatDatum } from "../_lib/lehrkraft";
import type { QuizRunde } from "../_lib/quiz";

export function QuizRunden({ runs }: { runs: QuizRunde[] }) {
  const t = useTranslations("quiz.vorschau.runden");
  if (runs.length === 0) return null;
  return (
    <section aria-labelledby="quiz-runden" className="flex flex-col gap-3">
      <h2 id="quiz-runden" className="font-heading text-xl font-semibold">
        {t("titel")}
      </h2>
      {runs.map((run, i) => (
        <details key={run.id} open={i === 0} className="group rounded-2xl border bg-surface">
          <summary className="flex cursor-pointer list-none items-center justify-between gap-3 px-5 py-4">
            <span className="font-medium">
              {t("datum", { datum: formatDatum(run.finished_at) ?? "", n: run.leaderboard.length })}
            </span>
            <span className="flex items-center gap-2 text-sm text-muted-foreground">
              <Trophy aria-hidden className="size-4 text-marker-600" />
              {run.leaderboard[0]?.nickname}
            </span>
          </summary>
          <div className="grid gap-6 border-t px-5 py-4 md:grid-cols-2">
            <div className="flex flex-col gap-2">
              <h3 className="text-sm font-semibold text-muted-foreground">{t("rangliste")}</h3>
              <table className="w-full text-sm">
                <thead className="sr-only">
                  <tr>
                    <th>{t("platz")}</th>
                    <th>{t("name")}</th>
                    <th>{t("richtig")}</th>
                    <th>{t("punkte")}</th>
                  </tr>
                </thead>
                <tbody>
                  {run.leaderboard.map((r) => (
                    <tr key={r.nickname} className={cn("border-b last:border-0", r.rank <= 3 && "font-semibold")}>
                      <td className="w-8 py-1.5 font-mono">{r.rank}.</td>
                      <td className="py-1.5">{r.nickname}</td>
                      <td className="py-1.5 text-right text-muted-foreground">
                        {r.correct}/{run.question_stats.length}
                      </td>
                      <td className="py-1.5 text-right font-mono tabular-nums">{r.score}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="flex flex-col gap-2">
              <h3 className="text-sm font-semibold text-muted-foreground">{t("fragen")}</h3>
              <ol className="flex flex-col gap-3">
                {run.question_stats.map((s, n) => {
                  const quote = s.players ? s.correct / s.players : 0;
                  return (
                    <li key={s.key} className="flex flex-col gap-1">
                      <div className="flex items-baseline justify-between gap-3 text-sm">
                        <span className="line-clamp-2">
                          {n + 1}. {s.prompt}
                        </span>
                        <span className="shrink-0 font-mono text-muted-foreground">
                          {t("richtigQuote", { richtig: s.correct, n: s.players })}
                        </span>
                      </div>
                      <div aria-hidden className="h-2 overflow-hidden rounded-full bg-subtle">
                        <div
                          className={cn("h-full rounded-full", quote < 0.5 ? "bg-error" : "bg-success")}
                          style={{ width: `${Math.round(quote * 100)}%` }}
                        />
                      </div>
                    </li>
                  );
                })}
              </ol>
            </div>
          </div>
        </details>
      ))}
    </section>
  );
}
