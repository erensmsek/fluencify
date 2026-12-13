// Lesen düzenlerinin (P03-T01) saf mantığı: React'siz, `npm test` ile test edilir.

/** Boşluk işareti `{{g1}}` (api/app/content/schema.py › GapSelectItem ile aynı). */
const GAP_MARKER = /\{\{\s*([a-zA-Z0-9_-]+)\s*\}\}/g;

export type GapSegment = { kind: "text"; text: string } | { kind: "gap"; id: string };

/** Boşluklu metni düz metin ve boşluk parçalarına ayırır. */
export function splitGapText(text: string): GapSegment[] {
  const out: GapSegment[] = [];
  let last = 0;
  for (const m of text.matchAll(GAP_MARKER)) {
    if (m.index! > last) out.push({ kind: "text", text: text.slice(last, m.index) });
    out.push({ kind: "gap", id: m[1] });
    last = m.index! + m[0].length;
  }
  if (last < text.length) out.push({ kind: "text", text: text.slice(last) });
  return out;
}

/** Sıradaki cevaplanmamış boşluk (`current`'tan sonra, gerekirse baştan); hepsi doluysa null. */
export function nextOpenGap(
  gapIds: string[],
  answers: Record<string, string | undefined>,
  current: string,
): string | null {
  const start = gapIds.indexOf(current);
  for (let k = 1; k <= gapIds.length; k++) {
    const id = gapIds[(start + k) % gapIds.length];
    if (!answers[id]) return id;
  }
  return null;
}

/** Metni boş satırlardan paragraflara böler (LES-3: numaralı paragraflar). */
export function paragraphs(body: string): string[] {
  return body
    .split(/\n\s*\n/)
    .map((p) => p.trim())
    .filter(Boolean);
}

export type MarkedSegment = { text: string; targetId?: string };

/**
 * LES-4: metindeki işaretli bölümler. Her hedefin metni (`targets[].text`) metinde aynen geçer;
 * ilk geçtiği yer işaretlenir. Bulunamayan veya başka bir işaretle çakışan hedef atlanır
 * (düzen yine çalışır, yalnızca o bölüm metinde vurgulanmaz).
 */
export function markPassages(body: string, targets: { id: string; text: string }[]): MarkedSegment[] {
  const found: { start: number; end: number; id: string }[] = [];
  for (const t of targets) {
    const needle = t.text.trim();
    if (!needle) continue;
    const start = body.indexOf(needle);
    if (start < 0) continue;
    const end = start + needle.length;
    if (found.some((f) => start < f.end && end > f.start)) continue;
    found.push({ start, end, id: t.id });
  }
  found.sort((a, b) => a.start - b.start);
  const out: MarkedSegment[] = [];
  let last = 0;
  for (const f of found) {
    if (f.start > last) out.push({ text: body.slice(last, f.start) });
    out.push({ text: body.slice(f.start, f.end), targetId: f.id });
    last = f.end;
  }
  if (last < body.length) out.push({ text: body.slice(last) });
  return out;
}

/** Seçenek harfi: 0 → A, 7 → H. */
export const letter = (i: number) => String.fromCharCode(65 + i);
