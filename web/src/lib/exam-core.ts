// Sınav kabuğunun (P06-T02) saf yardımcıları; `node --test` ile test edilir.
// Not: Node bu dosyayı tip silme ile çalıştırır; enum vb. kullanmayın.

/** Son bu kadar saniyede kalan süre vurgulanır. */
export const WARN_SECONDS = 60;

/**
 * Sunucu saatiyle istemci saati arasındaki fark (ms). Geri sayım istemcide akar ama bitiş anı
 * sunucunundur; istemci saati yanlış olsa da kalan süre doğru gösterilir.
 */
export function clockOffset(
  serverTimeIso: string,
  clientNowMs: number,
): number {
  return Date.parse(serverTimeIso) - clientNowMs;
}

/** Bitiş anına kalan saniye (0'ın altına inmez). */
export function secondsLeft(
  deadlineIso: string | null,
  clientNowMs: number,
  offsetMs: number,
): number {
  if (!deadlineIso) return 0;
  return Math.max(
    0,
    (Date.parse(deadlineIso) - (clientNowMs + offsetMs)) / 1000,
  );
}

/** "12:05" / "1:02:03" biçiminde geri sayım (yukarı yuvarlanır). */
export function formatCountdown(seconds: number): string {
  const s = Math.max(0, Math.ceil(seconds));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = String(s % 60).padStart(2, "0");
  return h > 0 ? `${h}:${String(m).padStart(2, "0")}:${sec}` : `${m}:${sec}`;
}

export function isWarning(seconds: number): boolean {
  return seconds <= WARN_SECONDS;
}

/** Toplam süre metni için dakika (yukarı yuvarlanır). */
export function minutes(seconds: number): number {
  return Math.ceil(seconds / 60);
}

/** Zayıf görev tipinin alıştırma listesine bağlantı (P06-T04). */
export function practiceHref(skill: string, taskType: string): string {
  return `/ueben?${new URLSearchParams({ fertigkeit: skill, typ: taskType })}`;
}

/** 0–1 oranını tam sayı yüzdeye çevirir. */
export function percent(ratio: number): number {
  return Math.round(Math.max(0, Math.min(1, ratio)) * 100);
}
