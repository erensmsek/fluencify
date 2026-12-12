// Profil hedefinin (P06-T07) saf yardımcıları; `node --test` ile test edilir.
// Not: Node bu dosyayı tip silme ile çalıştırır; enum vb. kullanmayın.

import { MAIN_SKILLS, type MainSkill } from "./progress-core.ts";

export type TdnValue = "unter3" | "3" | "4" | "5";
export type GoalState = "below" | "reached" | "noData";

export type GoalRow = {
  skill: MainSkill;
  target: number;
  current: TdnValue | null;
  state: GoalState;
};

export type GoalStatus = {
  /** En az bir bölüm için hedef var mı? */
  hasGoal: boolean;
  /** Hedefi olan bölümler, sabit sırada (Lesen, Hören, Schreiben, Sprechen). */
  rows: GoalRow[];
  below: GoalRow[];
  noData: GoalRow[];
  /** Bütün hedefler aynıysa o değer (başlıkta "Ziel TDN 4"), değilse null. */
  commonTarget: number | null;
};

const RANK: Record<TdnValue, number> = { unter3: 2, "3": 3, "4": 4, "5": 5 };

/** Bölüm hedefi varsa o, yoksa genel hedef. */
export function targetFor(
  skill: MainSkill,
  general: number | null,
  bySkill: Partial<Record<string, number>> | null,
): number | null {
  return bySkill?.[skill] ?? general ?? null;
}

export function goalStatus(
  general: number | null,
  bySkill: Partial<Record<string, number>> | null,
  skills: { skill: string; tdn: TdnValue | null }[],
): GoalStatus {
  const current = new Map(skills.map((s) => [s.skill, s.tdn]));
  const rows: GoalRow[] = [];
  for (const skill of MAIN_SKILLS) {
    const target = targetFor(skill, general, bySkill);
    if (target == null) continue;
    const tdn = current.get(skill) ?? null;
    const state: GoalState = tdn == null ? "noData" : RANK[tdn] >= target ? "reached" : "below";
    rows.push({ skill, target, current: tdn, state });
  }
  const targets = new Set(rows.map((r) => r.target));
  return {
    hasGoal: rows.length > 0,
    rows,
    below: rows.filter((r) => r.state === "below"),
    noData: rows.filter((r) => r.state === "noData"),
    commonTarget: targets.size === 1 ? [...targets][0] : null,
  };
}

/** "2026-12-24" → yerel takvime göre bugünden kaç gün sonra (geçmişte negatif). Tarih yoksa null. */
export function daysUntil(isoDate: string | null, today: Date = new Date()): number | null {
  if (!isoDate) return null;
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(isoDate);
  if (!m) return null;
  const target = Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
  const base = Date.UTC(today.getFullYear(), today.getMonth(), today.getDate());
  return Math.round((target - base) / 86_400_000);
}

/** Tarih alanı için bugünün yerel tarihi: "YYYY-MM-DD". */
export function localIsoDate(d: Date = new Date()): string {
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}
