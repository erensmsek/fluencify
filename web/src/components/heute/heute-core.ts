// "Heute für Sie" listesinin basit kuralları (P20 vitrini; P19 plan algoritması yok).
// Saf fonksiyon, `node --test` ile test edilir. Not: tip silme ile çalışır; enum kullanmayın.
//
// Kurallar (en fazla 3 öğe, bu sırayla):
// 1. Karteikarten: vadesi gelen kart varsa tekrar; yoksa bugün tekrar yapıldıysa "erledigt";
//    yoksa yeni kartlarla başlama.
// 2. Alıştırma: en zayıf görev tipi; hiç veri yoksa ilk Lesen görevi; hiç denenmemiş beceri.
// 3. Sınav tarihi varsa ve son 7 günde simülasyon yoksa: Prüfungssimulation.

import { daysUntil } from "../../lib/goal-core.ts";
import { MAIN_SKILLS } from "../../lib/progress-core.ts";

export type HeuteKind =
  | "kartenFaellig"
  | "kartenNeu"
  | "kartenErledigt"
  | "schwacherTyp"
  | "neueFertigkeit"
  | "ersteAufgabe"
  | "simulation";

export type HeuteItem = {
  kind: HeuteKind;
  /** Beceri ikonu/rengi için ("wortschatz" = kartlar, "pruefung" = simülasyon). */
  skill: string;
  href: string;
  minutes: number;
  done: boolean;
  /** de.json'daki metinlerin değişkenleri. */
  values: Record<string, string | number>;
};

export type HeuteCards = {
  due_total: number;
  new_total: number;
  reviewed_today: number;
  /** Önerilen deste; `stats` varsa sayılar bu desteye göre (oturum da yalnızca bu deste). */
  suggested_deck: { id: string; title: string; stats?: { due: number; new: number } } | null;
};

export type HeuteProgress = {
  skills: { skill: string; count: number }[];
  weak_task_types: { task_type: string; task_type_name: string | null; skill: string; ratio: number }[];
  simulations: { finished_at: string }[];
};

export const MAX_ITEMS = 3;
const NEW_CARDS_PER_DAY = 10;
const SIM_EVERY_DAYS = 7;

export function buildHeute(input: {
  cards?: HeuteCards | null;
  progress?: HeuteProgress | null;
  examDate?: string | null;
  today?: Date;
}): HeuteItem[] {
  const today = input.today ?? new Date();
  const items: HeuteItem[] = [];
  const cardItem = cardRule(input.cards);
  if (cardItem) items.push(cardItem);
  const practice = practiceRule(input.progress);
  if (practice) items.push(practice);
  const sim = simulationRule(input.progress, input.examDate ?? null, today);
  if (sim) items.push(sim);
  // Bitmiş öğeler sona: ilk açık öğe "Starten" ana butonunu alır.
  return [...items.filter((i) => !i.done), ...items.filter((i) => i.done)].slice(0, MAX_ITEMS);
}

function cardRule(cards: HeuteCards | null | undefined): HeuteItem | null {
  if (!cards || !cards.suggested_deck) return null;
  const deck = cards.suggested_deck;
  const due = deck.stats?.due ?? cards.due_total;
  const fresh = deck.stats?.new ?? cards.new_total;
  if (due > 0) {
    return {
      kind: "kartenFaellig",
      skill: "wortschatz",
      href: `/karteikarten/${deck.id}/wiederholen`,
      minutes: Math.max(2, Math.min(15, Math.ceil(Math.min(due, 20) / 4))),
      done: false,
      values: { deck: deck.title, count: due },
    };
  }
  if (cards.reviewed_today > 0) {
    return {
      kind: "kartenErledigt",
      skill: "wortschatz",
      href: "/karteikarten",
      minutes: 0,
      done: true,
      values: { count: cards.reviewed_today },
    };
  }
  if (fresh > 0) {
    return {
      kind: "kartenNeu",
      skill: "wortschatz",
      href: `/karteikarten/${deck.id}/wiederholen`,
      minutes: Math.ceil(Math.min(NEW_CARDS_PER_DAY, fresh) / 2),
      done: false,
      values: { deck: deck.title, count: Math.min(NEW_CARDS_PER_DAY, fresh) },
    };
  }
  return null;
}

function practiceRule(progress: HeuteProgress | null | undefined): HeuteItem | null {
  if (!progress) return null;
  const weak = progress.weak_task_types[0];
  if (weak) {
    return {
      kind: "schwacherTyp",
      skill: weak.skill,
      href: `/ueben?fertigkeit=${weak.skill}&typ=${encodeURIComponent(weak.task_type)}`,
      minutes: 12,
      done: false,
      values: { typ: weak.task_type_name ?? weak.task_type, prozent: Math.round(weak.ratio * 100) },
    };
  }
  const counts = new Map(progress.skills.map((s) => [s.skill, s.count]));
  const anyData = [...counts.values()].some((c) => c > 0) || progress.simulations.length > 0;
  if (!anyData) {
    return { kind: "ersteAufgabe", skill: "lesen", href: "/ueben?fertigkeit=lesen", minutes: 10, done: false, values: {} };
  }
  const untried = MAIN_SKILLS.find((s) => (counts.get(s) ?? 0) === 0);
  if (untried) {
    return {
      kind: "neueFertigkeit",
      skill: untried,
      href: `/ueben?fertigkeit=${untried}`,
      minutes: 10,
      done: false,
      values: { fertigkeit: untried },
    };
  }
  return null;
}

function simulationRule(progress: HeuteProgress | null | undefined, examDate: string | null, today: Date): HeuteItem | null {
  const days = daysUntil(examDate, today);
  if (days === null || days < 0) return null;
  const recent = (progress?.simulations ?? []).some(
    (s) => (today.getTime() - new Date(s.finished_at).getTime()) / 86_400_000 < SIM_EVERY_DAYS,
  );
  if (recent) return null;
  return { kind: "simulation", skill: "pruefung", href: "/pruefung", minutes: 60, done: false, values: { tage: days } };
}
