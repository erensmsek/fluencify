/**
 * Hören düzenleri için saf mantık (P03-T04).
 *
 * Gönderimden sonra transkriptte "doğru cevabın yeri" vurgulanır. Şemada ayrı bir alan yok:
 * içerik kuralı olarak item'ın `explanation` alanında transkriptten **aynen** alıntı „…“ (veya "…")
 * içinde verilir. Alıntının içindeki "…" kısaltmadır; parçalar ayrı ayrı aranır.
 */
import { markPassages, type MarkedSegment } from "./lesen-layout.ts";

// İsteğe bağlı "3:" öneki: alıntı 3. ifadeye ait (tek item'lı HOE-4 gibi görevler).
const QUOTE = /(?:(\d+)\s*:\s*)?[„"“]([^“”"]+)[“”"]/g;

export type AnswerQuote = { text: string; label?: string };

/** `explanation` içindeki alıntılar, "…" ile bölünmüş parçalar halinde (en az 3 harf). */
export function answerQuotes(
  explanation: string | null | undefined,
): AnswerQuote[] {
  if (!explanation) return [];
  const out: AnswerQuote[] = [];
  for (const m of explanation.matchAll(QUOTE)) {
    for (const part of m[2].split(/…|\.\.\./)) {
      // Alıntının sonundaki noktalama transkriptte farklı olabilir (ör. "gewartet." ↔ "gewartet").
      const p = part.trim().replace(/[.,;:!?]+$/, "");
      if (p.length >= 3)
        out.push(m[1] ? { text: p, label: m[1] } : { text: p });
    }
  }
  return out;
}

/**
 * Transkripti item'ların alıntılarıyla işaretler. `targetId` = gösterilecek numara: alıntının
 * kendi öneki ("3:") varsa o, yoksa item'ın sırası (1'den).
 */
export function markAnswerPassages(
  transcript: string,
  items: { id: string; explanation?: string | null }[],
): MarkedSegment[] {
  const targets = items.flatMap((it, i) =>
    answerQuotes(it.explanation).map((q) => ({
      id: q.label ?? String(i + 1),
      text: q.text,
    })),
  );
  return markPassages(transcript, targets);
}

/** Ad baş harfleri (HOE-4 kişi rozetleri): "Frau Dr. Lena Berg" → "LB". */
export function initials(name: string): string {
  const words = name
    .split(/\s+/)
    .filter((w) => w && !/^(frau|herr|dr\.?|prof\.?)$/i.test(w));
  if (words.length === 0) return name.slice(0, 1).toUpperCase();
  const first = words[0][0];
  const last = words.length > 1 ? words[words.length - 1][0] : "";
  return (first + last).toUpperCase();
}
