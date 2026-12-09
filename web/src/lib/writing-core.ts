// Yazma ekranının (P04-T06) saf yardımcıları: React'e ve tarayıcıya bağlı değildir,
// bu yüzden `node --test` ile doğrudan test edilir (src/lib/writing-core.test.ts).
// Not: Node bu dosyayı tip silme (type stripping) ile çalıştırır; enum vb. kullanmayın.

// ------------------------------------------------------------------ kelime sayısı

export function countWords(text: string): number {
  return text.trim() ? text.trim().split(/\s+/).length : 0;
}

export type WordTarget = { min: number | null; max: number | null };

/** Görev tipine göre varsayılan hedef (P04-T06): SCH-1 ≥ 200, SCH-2 100–150. */
const DEFAULT_TARGETS: Record<string, WordTarget> = {
  "SCH-1": { min: 200, max: null },
  "SCH-2": { min: 100, max: 150 },
};

/** Item'da `min_words`/`max_words` varsa onlar, yoksa görev tipinin varsayılanı geçerlidir. */
export function wordTarget(
  taskType: string,
  item: { min_words: number | null; max_words: number | null },
): WordTarget {
  const fallback = DEFAULT_TARGETS[taskType] ?? { min: null, max: null };
  return { min: item.min_words ?? fallback.min, max: item.max_words ?? fallback.max };
}

export type WordState = "empty" | "under" | "ok" | "over";

export function wordState(words: number, target: WordTarget): WordState {
  if (words === 0) return "empty";
  if (target.min != null && words < target.min) return "under";
  if (target.max != null && words > target.max) return "over";
  return "ok";
}

// ------------------------------------------------------------------ umlaut girişi

export const UMLAUTS = ["ä", "ö", "ü", "Ä", "Ö", "Ü", "ß"] as const;

const UMLAUT_KEYS: Record<string, [string, string]> = {
  KeyA: ["ä", "Ä"],
  KeyO: ["ö", "Ö"],
  KeyU: ["ü", "Ü"],
  KeyS: ["ß", "ß"],
};

/**
 * Alt (Mac'te Option) + a/o/u/s kısayolu. `code` klavye düzeninden bağımsızdır (KeyA …).
 * Ctrl veya Cmd basılıysa kısayol devreye girmez (tarayıcı kısayollarını bozmamak için).
 */
export function umlautForKey(e: {
  code: string;
  altKey: boolean;
  shiftKey: boolean;
  ctrlKey: boolean;
  metaKey: boolean;
}): string | null {
  if (!e.altKey || e.ctrlKey || e.metaKey) return null;
  const pair = UMLAUT_KEYS[e.code];
  return pair ? pair[e.shiftKey ? 1 : 0] : null;
}

/** Metne imleç konumunda ekleme yapar (seçili metin varsa yerine geçer). */
export function insertAt(
  value: string,
  start: number,
  end: number,
  insert: string,
): { value: string; caret: number } {
  const s = Math.max(0, Math.min(start, value.length));
  const e = Math.max(s, Math.min(end, value.length));
  return { value: value.slice(0, s) + insert + value.slice(e), caret: s + insert.length };
}

// ------------------------------------------------------------------ taslak (localStorage)

/**
 * Tarayıcıda saklanan yazma durumu. Metin her değişiklikte kaydedilir; gönderim kimliği de
 * saklandığı için sayfa yenilense bile durum sorgulaması kaldığı yerden devam eder.
 */
export type WritingDraft = {
  text: string;
  /** Oluşturulan deneme (attempt); yeniden göndermede tekrar kullanılır. */
  attemptId: string | null;
  /** Deneme `/submit` ile kapatıldı mı? (bir kez yapılır) */
  attemptSubmitted: boolean;
  /** Son gönderim; `null` = henüz gönderilmedi. */
  submissionId: string | null;
  /** Son gönderilen metin: değişmediyse "Erneut senden" retry uç noktasını kullanır. */
  submittedText: string | null;
  /** Süre başlangıcı (ms, Date.now()); `null` = süre kapalı. */
  timerStartedAt: number | null;
  updatedAt: number;
};

const DRAFT_PREFIX = "fluencify:schreiben:";
const DRAFT_VERSION = 1;

export function draftKey(taskId: string): string {
  return `${DRAFT_PREFIX}${taskId}`;
}

export function emptyDraft(): WritingDraft {
  return {
    text: "",
    attemptId: null,
    attemptSubmitted: false,
    submissionId: null,
    submittedText: null,
    timerStartedAt: null,
    updatedAt: 0,
  };
}

const str = (v: unknown) => (typeof v === "string" ? v : null);
const num = (v: unknown) => (typeof v === "number" && Number.isFinite(v) ? v : null);

/** Bozuk veya eski biçimli kayıtlar sessizce yok sayılır. */
export function parseDraft(raw: string | null): WritingDraft | null {
  if (!raw) return null;
  let data: unknown;
  try {
    data = JSON.parse(raw);
  } catch {
    return null;
  }
  if (!data || typeof data !== "object") return null;
  const d = data as Record<string, unknown>;
  if (d.v !== DRAFT_VERSION || typeof d.text !== "string") return null;
  return {
    text: d.text,
    attemptId: str(d.attemptId),
    attemptSubmitted: d.attemptSubmitted === true,
    submissionId: str(d.submissionId),
    submittedText: str(d.submittedText),
    timerStartedAt: num(d.timerStartedAt),
    updatedAt: num(d.updatedAt) ?? 0,
  };
}

export function serializeDraft(draft: WritingDraft): string {
  return JSON.stringify({ v: DRAFT_VERSION, ...draft });
}

type KeyValueStore = Pick<Storage, "getItem" | "setItem" | "removeItem">;

/** localStorage kapalı veya dolu olabilir (gizli pencere vb.): hatalar yutulur. */
export function loadDraft(store: KeyValueStore | null | undefined, taskId: string): WritingDraft | null {
  try {
    return parseDraft(store?.getItem(draftKey(taskId)) ?? null);
  } catch {
    return null;
  }
}

export function saveDraft(store: KeyValueStore | null | undefined, taskId: string, draft: WritingDraft): boolean {
  try {
    if (!store) return false;
    store.setItem(draftKey(taskId), serializeDraft(draft));
    return true;
  } catch {
    return false;
  }
}

export function clearDraft(store: KeyValueStore | null | undefined, taskId: string): void {
  try {
    store?.removeItem(draftKey(taskId));
  } catch {
    // yok say
  }
}

// ------------------------------------------------------------------ süre

/** Kalan süre (sn, en az 0). */
export function remainingSeconds(startedAt: number, workSeconds: number, now: number): number {
  return Math.max(0, Math.ceil(workSeconds - (now - startedAt) / 1000));
}

/** 754 → "12:34"; bir saati aşarsa "1:02:03". */
export function formatClock(totalSeconds: number): string {
  const s = Math.max(0, Math.floor(totalSeconds));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = String(s % 60).padStart(2, "0");
  return h > 0 ? `${h}:${String(m).padStart(2, "0")}:${sec}` : `${String(m).padStart(2, "0")}:${sec}`;
}

// ------------------------------------------------------------------ gönderim durumu

export type SubmissionStatus = "queued" | "transcribing" | "analyzing" | "done" | "failed";

export function isFinished(status: string | undefined): boolean {
  return status === "done" || status === "failed";
}

/** Bilinen hata kodları; `de.json` → `schreiben.fehler.<kod>`. Bilinmeyenler `allgemein`. */
export const KNOWN_ERROR_CODES = [
  "TEXT_EMPTY",
  "TEXT_TOO_SHORT",
  "NOT_GERMAN",
  "LLM_UNAVAILABLE",
  "WORKER_TIMEOUT",
  "RUBRIC_MISSING",
  "TASK_NOT_FOUND",
  "RETRY_LIMIT_REACHED",
  "SUBMISSION_IN_PROGRESS",
  "NETWORK_ERROR",
] as const;
export type KnownErrorCode = (typeof KNOWN_ERROR_CODES)[number];

export function errorKey(code: string | null | undefined): KnownErrorCode | "allgemein" {
  return (KNOWN_ERROR_CODES as readonly string[]).includes(code ?? "") ? (code as KnownErrorCode) : "allgemein";
}
