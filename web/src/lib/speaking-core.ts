// Konuşma geri bildiriminin (P05-T07) saf yardımcıları; `node --test` ile test edilir.
// Not: Node bu dosyayı tip silme ile çalıştırır; enum vb. kullanmayın.

import type { Segment } from "./writing-core.ts";

export const SPEAKING_CRITERIA = [
  "inhalt",
  "aufgabenerfuellung",
  "situationsangemessenheit",
  "kohaerenz",
  "sprachliche_mittel",
  "korrektheit",
  "fluessigkeit",
] as const;

export const SPEAKING_CATEGORIES = [
  "grammatik",
  "wortschatz",
  "register",
  "kohaerenz",
  "aufgabe",
] as const;
export type SpeakingCategory = (typeof SPEAKING_CATEGORIES)[number];

export function speakingCategory(c: string): SpeakingCategory {
  return (SPEAKING_CATEGORIES as readonly string[]).includes(c)
    ? (c as SpeakingCategory)
    : "grammatik";
}

/** [Wort, Start, Ende] wie in `speech_metrics.details.words` (API). */
export type TimedWord = [string, number, number];

export type Pause = { at: number; seconds: number };

/** Uzun duraklama sınırı (api/app/ai/speech_metrics.yaml → pauses.long_seconds ile aynı). */
export const LONG_PAUSE_SECONDS = 1.5;

/**
 * Kelime zamanlarından transkriptteki uzun duraklamaların yeri (UTF-16 konumu: duraklamadan
 * sonraki kelimenin başı). Kelimeler transkriptte sırayla aranır; bulunamayan kelime atlanır.
 */
export function pausePositions(
  transcript: string,
  words: TimedWord[],
  minSeconds = LONG_PAUSE_SECONDS,
): Pause[] {
  const lower = transcript.toLowerCase();
  const out: Pause[] = [];
  let cursor = 0;
  let prevEnd: number | null = null;
  for (const [raw, start, end] of words) {
    const token = raw
      .trim()
      .toLowerCase()
      .replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, "");
    if (!token) continue;
    const pos = lower.indexOf(token, cursor);
    if (pos === -1) {
      prevEnd = end;
      continue;
    }
    if (prevEnd !== null && start - prevEnd >= minSeconds && pos > 0) {
      out.push({ at: pos, seconds: Math.round((start - prevEnd) * 10) / 10 });
    }
    cursor = pos + token.length;
    prevEnd = end;
  }
  return out;
}

export type TranscriptPiece =
  | { kind: "text"; text: string; key: string }
  | { kind: "mark"; text: string; annotation: number; key: string }
  | { kind: "pause"; seconds: number; key: string };

/** İşaretli parçaların arasına duraklama işaretlerini koyar (işaret içine düşen duraklama işaretten önce gösterilir). */
export function withPauses(
  segments: Segment[],
  pauses: Pause[],
): TranscriptPiece[] {
  const out: TranscriptPiece[] = [];
  const rest = [...pauses].sort((a, b) => a.at - b.at);
  for (const s of segments) {
    const end = s.start + s.text.length;
    if (s.annotation != null) {
      while (rest.length && rest[0].at < end) {
        const p = rest.shift()!;
        out.push({ kind: "pause", seconds: p.seconds, key: `p${p.at}` });
      }
      out.push({
        kind: "mark",
        text: s.text,
        annotation: s.annotation,
        key: `m${s.start}`,
      });
      continue;
    }
    let from = s.start;
    while (rest.length && rest[0].at < end) {
      const p = rest.shift()!;
      const cut = Math.max(p.at, from);
      if (cut > from)
        out.push({
          kind: "text",
          text: s.text.slice(from - s.start, cut - s.start),
          key: `t${from}`,
        });
      out.push({ kind: "pause", seconds: p.seconds, key: `p${p.at}` });
      from = cut;
    }
    if (from < end)
      out.push({
        kind: "text",
        text: s.text.slice(from - s.start),
        key: `t${from}`,
      });
  }
  return out;
}

/** Sert kurallar → `de.json` → `sprechen.feedback.regeln.<anahtar>`. */
export function speakingRuleNotes(
  applied: unknown,
): ("zuKurz" | "themaVerfehlt" | "quelle" | "fluessigkeit")[] {
  if (!Array.isArray(applied)) return [];
  const map: Record<
    string,
    "zuKurz" | "themaVerfehlt" | "quelle" | "fluessigkeit"
  > = {
    SHORT_ANSWER: "zuKurz",
    OFF_TOPIC: "themaVerfehlt",
    SOURCE_ERRORS: "quelle",
    FLUENCY_BAND: "fluessigkeit",
  };
  return [
    ...new Set(
      applied
        .filter((r): r is string => typeof r === "string" && r in map)
        .map((r) => map[r]),
    ),
  ];
}

/** "Bessere Formulierung" çiftleri; bozuk girdiler atılır. */
export function phrasings(
  v: unknown,
): { original: string; improved: string }[] {
  if (!Array.isArray(v)) return [];
  return v.filter(
    (p): p is { original: string; improved: string } =>
      !!p &&
      typeof p === "object" &&
      typeof p.original === "string" &&
      typeof p.improved === "string",
  );
}
