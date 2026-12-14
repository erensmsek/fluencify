// Sunum modunun (P13-T04) saf yardımcıları; `node --test` ile test edilir.
// Not: Node bu dosyayı tip silme ile çalıştırır; enum vb. kullanmayın.

export type Step = { kind: "stimulus" } | { kind: "item"; index: number };

/** Adımlar: önce metin/ses (varsa), sonra her soru tek tek. */
export function buildSteps(task: { stimulus: unknown[]; items: unknown[] }): Step[] {
  const steps: Step[] = task.stimulus.length > 0 ? [{ kind: "stimulus" }] : [];
  task.items.forEach((_, index) => steps.push({ kind: "item", index }));
  return steps;
}

export type KeyAction = "next" | "prev" | "solution" | "fullscreen" | "first" | "last" | null;

/** Klavye kısayolları (projeksiyonda tıklayıcı/kumanda da bu tuşları gönderir). */
export function keyAction(key: string): KeyAction {
  switch (key) {
    case "ArrowRight":
    case "PageDown":
    case " ":
    case "Enter":
      return "next";
    case "ArrowLeft":
    case "PageUp":
    case "Backspace":
      return "prev";
    case "l":
    case "L":
    case "s":
    case "S":
      return "solution";
    case "f":
    case "F":
      return "fullscreen";
    case "Home":
      return "first";
    case "End":
      return "last";
    default:
      return null;
  }
}

export function clampStep(i: number, total: number): number {
  return Math.max(0, Math.min(total - 1, i));
}

/**
 * Çözümü ItemView'in sonuç görünümüyle göstermek için sahte bir "doğru cevap" sonucu.
 * Cevap = çözüm, tam puan: bileşen doğru seçeneği yeşil işaretler.
 */
export function solutionResult(
  item: { id: string; type: string },
  solution: unknown,
  explanation: string | null,
) {
  return {
    item_id: item.id,
    type: item.type,
    response: solution,
    points: 1,
    max_points: 1,
    is_correct: true,
    needs_review: false,
    auto_scored: true,
    solution,
    explanation,
  };
}
