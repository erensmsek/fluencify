// Ses oynatıcının saf mantığı (P03-T03). React'ten bağımsız, `npm test` ile test edilir.
//
// Sınav modu aşamaları: preview (soruları okuma) → listening (tek dinleme) → review (cevapları
// tamamlama) → done. Aşamalar AudioPlayer'dan `onPhaseChange` ile dışarı verilir (P06 kullanır).

export type AudioPhase = "preview" | "listening" | "review" | "done";

export const PLAYBACK_RATES = [0.75, 1] as const;
export const SKIP_SECONDS = 10;

export type ExamState = {
  phase: AudioPhase;
  /** preview: sesin başlayacağı an (ms) */
  previewEndsAt?: number;
  /** listening: sesin kaldığı yer (sn). Sayfa yenilendiyse ses baştan değil buradan sürer. */
  offsetSeconds?: number;
  /** review: geri sayımın bittiği an (ms) */
  reviewEndsAt?: number;
};

/**
 * Sınav modunda başlangıç durumunu hesaplar.
 *
 * - Ses hiç çalınmadıysa (`playedAt` yok): preview, `now + previewSeconds` anında başlar.
 * - Çalınmaya başlandıysa: geçen süreye göre listening (ses kaldığı yerden), review veya done.
 *   Böylece sayfa yenilense bile ses **baştan** oynamaz (tek dinleme kuralı).
 */
export function initialExamState(opts: {
  playedAt: number | null;
  durationSeconds: number | null;
  previewSeconds: number;
  reviewSeconds: number;
  now: number;
}): ExamState {
  const { playedAt, durationSeconds, previewSeconds, reviewSeconds, now } = opts;
  if (playedAt == null) {
    return previewSeconds > 0
      ? { phase: "preview", previewEndsAt: now + previewSeconds * 1000 }
      : { phase: "listening", offsetSeconds: 0 };
  }
  const elapsed = Math.max(0, (now - playedAt) / 1000);
  const duration = durationSeconds ?? 0;
  if (elapsed < duration) return { phase: "listening", offsetSeconds: elapsed };
  const reviewEndsAt = playedAt + (duration + reviewSeconds) * 1000;
  return reviewEndsAt > now ? { phase: "review", reviewEndsAt } : { phase: "done" };
}

/** Kalan saniye (yukarı yuvarlanmış, en az 0). */
export function secondsLeft(endsAt: number | undefined, now: number): number {
  if (endsAt == null) return 0;
  return Math.max(0, Math.ceil((endsAt - now) / 1000));
}

/** 0 → "0:00", 75.4 → "1:15". Bilinmeyen süre için "–:––". */
export function formatTime(seconds: number | null | undefined): string {
  if (seconds == null || !Number.isFinite(seconds) || seconds < 0) return "–:––";
  const s = Math.floor(seconds);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

/** İleri/geri sarma: 0 ile süre arasında tutar. */
export function clampSeek(target: number, duration: number | null): number {
  const max = duration != null && Number.isFinite(duration) ? duration : Number.POSITIVE_INFINITY;
  return Math.min(Math.max(0, target), max);
}
