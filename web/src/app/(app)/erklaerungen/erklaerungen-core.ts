// Konu anlatımları (P22) için saf yardımcılar: React'e bağlı değil, node --test ile sınanır.

export const LEVELS = ["A1", "A2", "B1", "B2", "C1"] as const;
export const CATEGORIES = ["grammatik", "wortschatz", "akademisch", "pruefung"] as const;

export type Segment = { text: string; strong: boolean };

/** "**kalın**" işaretli metni parçalara ayırır (HTML yok, dangerouslySetInnerHTML gerekmez). */
export function parseBold(text: string): Segment[] {
  const parts = text.split("**");
  // Kapanmamış ** varsa son parça düz metin sayılır.
  if (parts.length % 2 === 0) {
    const last = parts.pop() ?? "";
    parts[parts.length - 1] += `**${last}`;
  }
  return parts
    .map((t, i) => ({ text: t, strong: i % 2 === 1 }))
    .filter((s) => s.text.length > 0);
}

/**
 * Örnek cümlede vurgulanacak parçaları işaretler. Her parça cümlede ilk bulunduğu yerde,
 * çakışmadan vurgulanır; bulunamayan parça yok sayılır.
 */
export function highlightSegments(text: string, highlights: string[]): Segment[] {
  const ranges: [number, number][] = [];
  for (const h of highlights) {
    if (!h) continue;
    let from = 0;
    while (from <= text.length) {
      const start = text.indexOf(h, from);
      if (start < 0) break;
      const end = start + h.length;
      if (!ranges.some(([s, e]) => start < e && end > s)) {
        ranges.push([start, end]);
        break;
      }
      from = start + 1;
    }
  }
  ranges.sort((a, b) => a[0] - b[0]);
  const out: Segment[] = [];
  let pos = 0;
  for (const [s, e] of ranges) {
    if (s > pos) out.push({ text: text.slice(pos, s), strong: false });
    out.push({ text: text.slice(s, e), strong: true });
    pos = e;
  }
  if (pos < text.length) out.push({ text: text.slice(pos), strong: false });
  return out;
}

/** Liste sayfasının API sorgusu: boş filtreler gönderilmez. */
export function listQuery(f: { level?: string; category?: string; q?: string }): string {
  const p = new URLSearchParams();
  if (f.level) p.set("level", f.level);
  if (f.category) p.set("category", f.category);
  const q = f.q?.trim();
  if (q) p.set("q", q);
  const s = p.toString();
  return s ? `?${s}` : "";
}

/** Mini kontrolde bütün sorular cevaplandı mı? */
export function allAnswered(ids: string[], answers: Record<string, string>): boolean {
  return ids.length > 0 && ids.every((id) => Boolean(answers[id]));
}

/** Blok bağlantısı için kararlı HTML id'si. */
export function blockAnchor(index: number): string {
  return `block-${index + 1}`;
}
