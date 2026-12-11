// SOPI akışının (P05-T06) saf mantığı: aşamalar, süreler, uyaranın görünürlüğü.
// Akış şeması: docs/phases/P05-sprechen.md › P05-T01 devir notu. `node --test` ile test edilir.
// Not: Node bu dosyayı tip silme ile çalıştırır; enum vb. kullanmayın.

/**
 * intro    : görev metni + "Start" (mikrofon izni burada alınır)
 * reading  : SPR-3 okuma süresi (`stimulus_visible_seconds`); sonra metin gizlenir
 * partner  : muhatabın sesli girişi (audio stimulus, bir kez)
 * prep     : hazırlık geri sayımı (not alanı açık)
 * answer   : sinyal sesi → kayıt otomatik başlar, süre dolunca durur
 * done     : kayıt bitti (alıştırma: dinle / yeniden kaydet / gönder; sınav: hemen gönderilir)
 */
export type SopiPhase =
  "intro" | "reading" | "partner" | "prep" | "answer" | "done";

export type SopiStimulus = {
  kind: string;
  src?: string | null;
  body?: string | null;
};

export type SopiTask = {
  timing: {
    prep_seconds: number | null;
    answer_seconds: number | null;
    stimulus_visible_seconds?: number | null;
  };
  stimulus: SopiStimulus[];
};

/** Yükleme sınırı (API: ≤ 3 dk). */
export const MAX_ANSWER_SECONDS = 180;
/** answer_seconds yoksa (GEN alıştırmaları) kullanılan konuşma süresi. */
export const DEFAULT_ANSWER_SECONDS = 90;

const isPartnerAudio = (s: SopiStimulus) => s.kind === "audio" && !!s.src;
const isReadingText = (s: SopiStimulus) => s.kind === "text" && !!s.body;

export function hasReadingPhase(task: SopiTask): boolean {
  return (
    !!task.timing.stimulus_visible_seconds && task.stimulus.some(isReadingText)
  );
}

/** Bu görevde sırayla geçilecek aşamalar. */
export function sopiPhases(task: SopiTask): SopiPhase[] {
  const out: SopiPhase[] = ["intro"];
  if (hasReadingPhase(task)) out.push("reading");
  if (task.stimulus.some(isPartnerAudio)) out.push("partner");
  if (task.timing.prep_seconds) out.push("prep");
  out.push("answer", "done");
  return out;
}

export function nextPhase(phases: SopiPhase[], current: SopiPhase): SopiPhase {
  const i = phases.indexOf(current);
  return i < 0 || i === phases.length - 1 ? "done" : phases[i + 1];
}

/** Zamanlı aşamanın süresi (sn); zamansız aşamalar (intro, partner, done) için null. */
export function phaseSeconds(task: SopiTask, phase: SopiPhase): number | null {
  if (phase === "reading") return task.timing.stimulus_visible_seconds ?? null;
  if (phase === "prep") return task.timing.prep_seconds ?? null;
  if (phase === "answer") return answerSeconds(task);
  return null;
}

export function answerSeconds(task: SopiTask): number {
  return Math.min(
    task.timing.answer_seconds ?? DEFAULT_ANSWER_SECONDS,
    MAX_ANSWER_SECONDS,
  );
}

/**
 * Uyaran bu aşamada gösterilir mi?
 * - Okuma metni (SPR-3): yalnızca okuma aşamasında; intro'da da gizli (süre "Start" ile başlar).
 * - Muhatap sesi: yalnızca partner aşamasında (bir kez çalınır).
 * - Diğerleri (görsel, grafik, kısa metin): intro'dan sonra hep görünür.
 */
export function stimulusVisible(
  task: SopiTask,
  stimulus: SopiStimulus,
  phase: SopiPhase,
): boolean {
  if (isPartnerAudio(stimulus)) return phase === "partner";
  if (isReadingText(stimulus) && hasReadingPhase(task))
    return phase === "reading";
  return phase !== "intro" || !hasReadingPhase(task);
}

/** Alıştırma ve sınav modunda izin verilen eylemler (sınav bayrağı P06'da kullanılır). */
export function sopiControls(exam: boolean) {
  return {
    /** okuma/hazırlık süresini atla, muhatap sesini geç */
    skip: !exam,
    /** kaydı süre dolmadan bitir */
    stopEarly: !exam,
    /** kaydı dinle, yeniden kaydet (göndermeden önce) */
    review: !exam,
    /** kayıt bitince sormadan gönder */
    autoSubmit: exam,
  };
}

/** Geri sayım metni için kalan süre (0'ın altına inmez, yukarı yuvarlanır). */
export function remainingSeconds(total: number, elapsed: number): number {
  return Math.max(0, Math.ceil(total - elapsed));
}
