// Tekrar oturumunun saf mantığı (P11-T02); `node --test` ile test edilir.
// Not: Node bu dosyayı tip silme ile çalıştırır; enum vb. kullanmayın.

export type SessionState<T> = {
  queue: T[];
  /** Oturumda en az bir kez gösterilmiş farklı kart sayısı (ilerleme çubuğu için). */
  total: number;
  known: number;
  again: number;
  /** "Nochmal" denen kartların kimlikleri (özet ekranı). */
  missed: string[];
};

export function startSession<T>(cards: T[]): SessionState<T> {
  return { queue: [...cards], total: cards.length, known: 0, again: 0, missed: [] };
}

/** "Nochmal" denen kart en fazla bu kadar kart sonra yeniden gelir. */
export const REQUEUE_GAP = 3;

/**
 * Baştaki kartı değerlendirir. "Gewusst" kartı sıradan çıkarır; "Nochmal" kartı birkaç kart
 * sonra tekrar sıraya koyar (aynı oturumda bilinene kadar).
 */
export function answer<T extends { id: string }>(
  state: SessionState<T>,
  result: "gewusst" | "nochmal",
): SessionState<T> {
  const [current, ...rest] = state.queue;
  if (!current) return state;
  if (result === "gewusst") {
    return { ...state, queue: rest, known: state.known + 1 };
  }
  const at = Math.min(REQUEUE_GAP, rest.length);
  const queue = [...rest.slice(0, at), current, ...rest.slice(at)];
  const missed = state.missed.includes(current.id) ? state.missed : [...state.missed, current.id];
  return { ...state, queue, again: state.again + 1, missed };
}

export function isFinished<T>(state: SessionState<T>): boolean {
  return state.queue.length === 0;
}

/** Bitmiş kart oranı (0–1): sıradan çıkan farklı kartlar / toplam. */
export function progressRatio<T>(state: SessionState<T>): number {
  if (state.total === 0) return 1;
  return Math.min(1, state.known / state.total);
}

/** Kartın ön yüzündeki başlık: isimlerde artikel ile ("die Wohnung"). */
export function headword(card: { word: string; article: string | null }): string {
  return card.article ? `${card.article} ${card.word}` : card.word;
}

/** Artikel rengi için anahtar (der/die/das); diğer türlerde null. */
export function genderKey(article: string | null): "der" | "die" | "das" | null {
  return article === "der" || article === "die" || article === "das" ? article : null;
}

/** Lernen modunda karıştırma: tohumlu (aynı tohum = aynı sıra), testlenebilir. */
export function shuffled<T>(items: T[], seed: number): T[] {
  const out = [...items];
  let s = seed >>> 0 || 1;
  for (let i = out.length - 1; i > 0; i--) {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    const j = s % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}
