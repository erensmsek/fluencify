// Seviye testi (P18-T04) için saf yardımcılar: React'e ve tarayıcıya bağlı değil, node --test ile sınanır.

export type PlacementState = {
  status: string; // in_progress | completed | finished
  answered: number;
  block_index: number;
  max_blocks: number;
  block_size: number;
  items: { id: string }[];
};

/** En fazla soru sayısı (blok sayısı × blok boyu). Test daha erken de bitebilir. */
export function maxQuestions(s: Pick<PlacementState, "max_blocks" | "block_size">): number {
  return Math.max(0, s.max_blocks * s.block_size);
}

/** İlerleme çubuğu yüzdesi: cevaplanan / en fazla soru, 0–100 arası tam sayı. */
export function progressPercent(answered: number, max: number): number {
  if (max <= 0) return 0;
  return Math.round(Math.min(1, Math.max(0, answered / max)) * 100);
}

/**
 * Sunucu cevabından sonraki adım: soru göster, sonucu al ya da (beklenmedik boş blokta) yeniden yükle.
 * Test sırasında doğru/yanlış gösterilmez; yalnızca bu karar verilir.
 */
export function nextStep(s: PlacementState): "question" | "finish" | "reload" {
  if (s.status !== "in_progress") return "finish";
  return s.items.length > 0 ? "question" : "reload";
}

/** Sonuç ekranındaki "Mit diesen Aufgaben beginnen": Üben kataloğu seviyeye göre filtreli. */
export function uebenHref(level: string): string {
  return `/ueben?niveau=${encodeURIComponent(level)}`;
}

/** Beceri dökümü için doğru oranı (yüzde, tam sayı). */
export function ratioPercent(correct: number, total: number): number {
  if (total <= 0) return 0;
  return Math.round((correct / total) * 100);
}
