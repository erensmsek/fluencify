// Canlı quiz kartı ve "Live starten" için görünme kuralları. Saf fonksiyonlar: tarayıcısız test edilir.

/** Öğretmen menüsü ve sayfaları bu rollere açıktır (API'de de aynı kural: classes/deps.py). */
export const LEHRKRAFT_ROLES = ["lehrkraft", "admin"] as const;

export type LiveQuizKartenModus = "versteckt" | "laeuft" | "sade";

/**
 * Öğrencinin "Live-Quiz beitreten" kartı (panel ve /klassen):
 * - öğretmen/yönetici → gösterilmez
 * - sınıfında açık oturum var → "Jetzt läuft ein Quiz – beitreten" (PIN dolu)
 * - yoksa → sade kart (/quiz)
 */
export function liveQuizKartenModus(
  role: string | null | undefined,
  offeneQuizze: number,
): LiveQuizKartenModus {
  if (role != null && (LEHRKRAFT_ROLES as readonly string[]).includes(role)) return "versteckt";
  return offeneQuizze > 0 ? "laeuft" : "sade";
}

/** Bu quiz için açık bir canlı oturum var mı? (Varsa "Live starten" yerine "Laufendes Quiz" şeridi.) */
export function offeneSitzungFuer<T extends { quiz_id: string }>(
  sitzungen: readonly T[] | undefined,
  quizId: string,
): T | undefined {
  return sitzungen?.find((s) => s.quiz_id === quizId);
}
