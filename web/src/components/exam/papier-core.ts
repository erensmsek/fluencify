// Kâğıt sınav modunun (P16-T04) saf yardımcıları; `node --test` ile test edilir.
// Not: Node bu dosyayı tip silme ile çalıştırır; enum vb. kullanmayın.

type Option = { id: string; text: string };
type AnyItem = { type: string; options?: Option[] };

/** Kitapçıktaki cevabın Antwortbogen'daki kısa gösterimi: seçenek harfi veya kısa metni. */
export function answerLabel(item: AnyItem, value: unknown): string | null {
  if (value === null || value === undefined || value === "") return null;
  if (item.type === "single_choice" && item.options) {
    const i = item.options.findIndex((o) => o.id === value);
    if (i < 0) return null;
    const text = item.options[i].text;
    return text.length <= 24 ? text : String.fromCharCode(65 + i);
  }
  if (typeof value === "string") return value;
  if (typeof value === "object" && Object.keys(value as object).length === 0) return null;
  return "✓";
}

/** Henüz Antwortbogen'a aktarılmamış görev sayısı. */
export function openTransfers(taskIds: string[], transferred: string[]): number {
  const done = new Set(transferred);
  return taskIds.filter((id) => !done.has(id)).length;
}
