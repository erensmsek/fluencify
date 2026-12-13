/**
 * Kayıt bileşeninin saf mantığı (P05-T02). Tarayıcı API'si yok: test edilebilir.
 */

/** Tercih sırası: Chrome/Firefox/Edge webm-opus, Safari mp4 (AAC). */
export const MIME_CANDIDATES = [
  "audio/webm;codecs=opus",
  "audio/webm",
  "audio/mp4",
  "audio/ogg;codecs=opus",
] as const;

/** Tarayıcının desteklediği ilk tür; hiçbiri yoksa "" (tarayıcı kendi varsayılanını seçer). */
export function pickMimeType(
  isTypeSupported: (type: string) => boolean,
): string {
  return MIME_CANDIDATES.find((t) => isTypeSupported(t)) ?? "";
}

/** Yükleme için dosya uzantısı: "audio/webm;codecs=opus" → "webm". */
export function extensionFor(mime: string): string {
  const base = mime.split(";")[0].trim();
  if (base === "audio/mp4" || base === "audio/x-m4a") return "m4a";
  if (base === "audio/ogg") return "ogg";
  if (base === "audio/mpeg") return "mp3";
  if (base === "audio/wav" || base === "audio/x-wav") return "wav";
  return "webm";
}

/** "0:05", "1:30", "12:00" (negatif değer 0 sayılır). */
export function formatClock(seconds: number): string {
  const s = Math.max(0, Math.floor(seconds));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

/**
 * AnalyserNode zaman verisinden (0–255, sessizlik 128) 0–1 arası seviye. RMS, konuşma için
 * ölçeklenir (normal konuşma ~0,4–0,8; sessiz oda < 0,05).
 */
export function levelFromSamples(samples: ArrayLike<number>): number {
  if (samples.length === 0) return 0;
  let sum = 0;
  for (let i = 0; i < samples.length; i++) {
    const v = (samples[i] - 128) / 128;
    sum += v * v;
  }
  const rms = Math.sqrt(sum / samples.length);
  return Math.min(1, rms * 4);
}

/** Mikrofonun "çalışıyor" sayılacağı seviye (Mikrofontest). */
export const SPEECH_LEVEL = 0.12;

export type MicErrorKind =
  "denied" | "notFound" | "inUse" | "insecure" | "unsupported" | "other";

/** getUserMedia / MediaRecorder hatasını arayüz mesajına eşler. */
export function micErrorKind(error: unknown): MicErrorKind {
  const name = (error as { name?: string } | null)?.name ?? "";
  switch (name) {
    case "NotAllowedError":
    case "PermissionDeniedError":
    case "SecurityError":
      return "denied";
    case "NotFoundError":
    case "DevicesNotFoundError":
    case "OverconstrainedError":
      return "notFound";
    case "NotReadableError":
    case "TrackStartError":
    case "AbortError":
      return "inUse";
    case "InsecureContextError":
      return "insecure";
    case "NotSupportedError":
    case "TypeError":
      return "unsupported";
    default:
      return "other";
  }
}

export type BrowserFamily = "chrome" | "edge" | "firefox" | "safari" | "other";

/** İzin yönlendirmesi için kaba tarayıcı tespiti (yalnızca metin seçimi, özellik tespiti değil). */
export function browserFamily(userAgent: string): BrowserFamily {
  if (/Edg\//.test(userAgent)) return "edge";
  if (/Firefox\//.test(userAgent)) return "firefox";
  if (/Chrome\/|CriOS\//.test(userAgent)) return "chrome";
  if (/Safari\//.test(userAgent)) return "safari";
  return "other";
}

/** Konuşma gönderimi hata kodları; `de.json` → `sprechen.fehler.<kod>`. Bilinmeyenler `allgemein`. */
export const SPEAKING_ERROR_CODES = [
  "NO_SPEECH",
  "AUDIO_INVALID",
  "AUDIO_MISSING",
  "AUDIO_TOO_LARGE",
  "AUDIO_TOO_LONG",
  "AUDIO_TYPE",
  "STT_UNAVAILABLE",
  "NETWORK_ERROR",
] as const;
export type SpeakingErrorCode = (typeof SPEAKING_ERROR_CODES)[number];

export function speakingErrorKey(
  code: string | null | undefined,
): SpeakingErrorCode | "allgemein" {
  return (SPEAKING_ERROR_CODES as readonly string[]).includes(code ?? "")
    ? (code as SpeakingErrorCode)
    : "allgemein";
}

/** Bu hatalarda aynı kayıt yeniden gönderilmez; öğrenci yeniden kaydeder. */
export function needsNewRecording(code: string | null | undefined): boolean {
  return [
    "NO_SPEECH",
    "AUDIO_INVALID",
    "AUDIO_MISSING",
    "AUDIO_TOO_LONG",
    "AUDIO_TYPE",
    "AUDIO_TOO_LARGE",
  ].includes(code ?? "");
}
