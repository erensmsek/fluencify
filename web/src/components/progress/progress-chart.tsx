"use client";

import { useTranslations } from "next-intl";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { SkillChip } from "@/components/ui/skill";
import { chartRows, shortDate, skillsWithData, type MainSkill } from "@/lib/progress-core";
import type { ProgressSummary } from "@/lib/progress";

// Renk beceriye bağlı (sıraya değil): filtre ya da eksik veri kalan çizgileri yeniden boyamaz.
const SKILL_VAR: Record<MainSkill, string> = {
  lesen: "var(--skill-lesen)",
  hoeren: "var(--skill-hoeren)",
  schreiben: "var(--skill-schreiben)",
  sprechen: "var(--skill-sprechen)",
};
// Y ekseni TDN sınırlarında: 5 = TDN 3, 10 = TDN 4, 16 = TDN 5
const Y_TICKS = [0, 5, 10, 16, 20];

/**
 * Günlük tahmini puan (0–20) çizgi grafiği (P06-T06). Beceri kimliği renk + ikonlu lejant +
 * ipucu metniyle taşınır (renk tek başına anlam taşımaz); aynı veri tablo olarak da açılabilir.
 */
export function ProgressChart({ series }: { series: ProgressSummary["series"] }) {
  const t = useTranslations("fortschritt.verlauf");
  const tf = useTranslations("fertigkeiten");
  const rows = chartRows(series);
  // Zaman ekseni gerçek tarihe göre: çalışılmayan günler boşluk olarak görünür
  const points = rows.map((r) => ({
    ...r,
    t: Date.parse(`${r.date}T00:00:00Z`),
  }));
  const dayLabel = (t: number) => shortDate(new Date(t).toISOString());
  const skills = skillsWithData(series);
  if (rows.length === 0) return <p className="text-sm text-muted-foreground">{t("leer")}</p>;

  return (
    <div className="flex flex-col gap-3">
      {skills.length > 1 && (
        <ul aria-label={t("legende")} className="flex flex-wrap gap-2">
          {skills.map((s) => (
            <li key={s}>
              <SkillChip skill={s} label={tf(s)} />
            </li>
          ))}
        </ul>
      )}
      <div className="h-64 w-full" role="img" aria-label={t("aria", { n: rows.length })}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={points} margin={{ top: 8, right: 12, bottom: 0, left: -20 }}>
            <CartesianGrid vertical={false} stroke="var(--border)" />
            <XAxis
              dataKey="t"
              type="number"
              scale="time"
              domain={["dataMin", "dataMax"]}
              tickFormatter={dayLabel}
              tick={{ fill: "var(--muted-foreground)", fontSize: 12 }}
              tickLine={false}
              axisLine={{ stroke: "var(--border)" }}
              minTickGap={16}
            />
            <YAxis
              domain={[0, 20]}
              ticks={Y_TICKS}
              tick={{ fill: "var(--muted-foreground)", fontSize: 12 }}
              tickLine={false}
              axisLine={false}
              width={44}
            />
            <Tooltip
              cursor={{
                stroke: "var(--muted-foreground)",
                strokeDasharray: "3 3",
              }}
              content={({ active, payload, label }) =>
                active && payload?.length ? (
                  <div className="rounded-lg border bg-surface px-3 py-2 text-sm shadow-md">
                    <p className="font-medium">{dayLabel(Number(label))}</p>
                    <ul className="mt-1 flex flex-col gap-0.5">
                      {payload.map((p) => (
                        <li key={String(p.dataKey)} className="flex items-center gap-2">
                          <span
                            aria-hidden
                            className="size-2.5 rounded-full"
                            style={{
                              background: SKILL_VAR[p.dataKey as MainSkill],
                            }}
                          />
                          {tf(String(p.dataKey))}
                          <span className="ml-auto pl-3 tabular-nums">
                            {t("punkte", {
                              n: Number(p.value).toLocaleString("de-DE"),
                            })}
                          </span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ) : null
              }
            />
            {skills.map((s) => (
              <Line
                key={s}
                type="linear"
                dataKey={s}
                name={tf(s)}
                stroke={SKILL_VAR[s]}
                strokeWidth={2}
                connectNulls
                dot={{
                  r: 4,
                  fill: SKILL_VAR[s],
                  stroke: "var(--card)",
                  strokeWidth: 2,
                }}
                activeDot={{ r: 6, stroke: "var(--card)", strokeWidth: 2 }}
                isAnimationActive={false}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
      <details className="text-sm">
        <summary className="cursor-pointer text-muted-foreground">{t("tabelle")}</summary>
        <table className="mt-2 w-full text-left tabular-nums">
          <thead>
            <tr className="border-b">
              <th className="py-1 pr-3 font-medium">{t("datum")}</th>
              {skills.map((s) => (
                <th key={s} className="py-1 pr-3 font-medium">
                  {tf(s)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.date} className="border-b last:border-0">
                <td className="py-1 pr-3">{shortDate(r.date)}</td>
                {skills.map((s) => (
                  <td key={s} className="py-1 pr-3">
                    {r[s]?.toLocaleString("de-DE") ?? "–"}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  );
}
