// İlerleme panelinin (P06-T06) saf yardımcıları; `node --test` ile test edilir.
// Not: Node bu dosyayı tip silme ile çalıştırır; enum vb. kullanmayın.

export const MAIN_SKILLS = ["lesen", "hoeren", "schreiben", "sprechen"] as const;
export type MainSkill = (typeof MAIN_SKILLS)[number];

export type SeriesPointLike = {
  date: string;
  skill: string;
  scaled: number;
  count: number;
};
export type ChartRow = { date: string } & Partial<Record<MainSkill, number>>;

/** Günlük seriyi grafik satırlarına çevirir: tarih başına bir satır, beceri başına bir sütun. */
export function chartRows(series: SeriesPointLike[]): ChartRow[] {
  const rows = new Map<string, ChartRow>();
  for (const p of series) {
    if (!(MAIN_SKILLS as readonly string[]).includes(p.skill)) continue;
    const row = rows.get(p.date) ?? { date: p.date };
    row[p.skill as MainSkill] = p.scaled;
    rows.set(p.date, row);
  }
  return [...rows.values()].sort((a, b) => a.date.localeCompare(b.date));
}

/** Seride verisi olan beceriler (sabit sırayla: renk beceriye bağlı, sıraya değil). */
export function skillsWithData(series: SeriesPointLike[]): MainSkill[] {
  const present = new Set(series.map((p) => p.skill));
  return MAIN_SKILLS.filter((s) => present.has(s));
}

/** Eğilim yönü: ±0,5 puandan küçük değişim "gleich" sayılır. */
export function trendDirection(trend: number | null): "up" | "down" | "flat" | null {
  if (trend === null) return null;
  if (trend >= 0.5) return "up";
  if (trend <= -0.5) return "down";
  return "flat";
}

/** Çalışma süresi: saat ve dakika (dakika aşağı yuvarlanır). */
export function studyTime(seconds: number): { hours: number; minutes: number } {
  const m = Math.floor(Math.max(0, seconds) / 60);
  return { hours: Math.floor(m / 60), minutes: m % 60 };
}

/** "2026-12-14" → "14.12." (Almanca kısa tarih, saat dilimi kaymadan). */
export function shortDate(iso: string): string {
  const [, m, d] = iso.slice(0, 10).split("-");
  return `${Number(d)}.${Number(m)}.`;
}
