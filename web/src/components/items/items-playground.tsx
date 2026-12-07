"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import type { Item, ItemResult } from "@/lib/tasks";

import { initialValue, ItemView } from "./item-view";

// Sabit örnekler (yalnızca /dev/items için). Gerçek görevler API'den gelir.
const SAMPLES: { item: Item; solution: unknown }[] = [
  {
    item: {
      id: "sc",
      type: "single_choice",
      prompt: "Wann beginnt das Seminar?",
      max_points: 1,
      options: [
        { id: "a", text: "Um 9 Uhr" },
        { id: "b", text: "Um 10 Uhr" },
        { id: "c", text: "Um 11 Uhr" },
      ],
    },
    solution: "b",
  },
  {
    item: {
      id: "gap",
      type: "gap_select",
      prompt: "Welches Wort passt?",
      max_points: 2,
      text: "Ich lerne Deutsch, {{g1}} ich in Berlin studieren möchte. {{g2}} habe ich wenig Zeit.",
      gaps: [
        { id: "g1", options: [{ id: "a", text: "weil" }, { id: "b", text: "denn" }, { id: "c", text: "trotz" }] },
        { id: "g2", options: [{ id: "a", text: "Leider" }, { id: "b", text: "Obwohl" }, { id: "c", text: "Weil" }] },
      ],
    },
    solution: { g1: "a", g2: "a" },
  },
  {
    item: {
      id: "order",
      type: "order",
      prompt: "Ordnen Sie die Sätze.",
      max_points: 3,
      parts: [
        { id: "c", text: "Dann kaufe ich Brötchen." },
        { id: "a", text: "Ich stehe um 7 Uhr auf." },
        { id: "d", text: "Zum Schluss frühstücke ich." },
        { id: "b", text: "Danach gehe ich zur Bäckerei." },
      ],
    },
    solution: ["a", "b", "c", "d"],
  },
  {
    item: {
      id: "match",
      type: "match",
      prompt: "Welche Äußerung passt?",
      max_points: 2,
      targets: [
        { id: "t1", text: "Sie kommen zu spät." },
        { id: "t2", text: "Sie haben etwas nicht verstanden." },
      ],
      options: [
        { id: "o1", text: "Entschuldigung für die Verspätung." },
        { id: "o2", text: "Könnten Sie das wiederholen?" },
        { id: "o3", text: "Guten Appetit!" },
      ],
    },
    solution: { t1: "o1", t2: "o2" },
  },
  {
    item: {
      id: "cat",
      type: "category",
      prompt: "Richtig oder falsch?",
      max_points: 2,
      categories: [
        { id: "r", text: "richtig" },
        { id: "f", text: "falsch" },
        { id: "n", text: "steht nicht im Text" },
      ],
      statements: [
        { id: "s1", text: "Die Bibliothek ist am Sonntag geschlossen." },
        { id: "s2", text: "Man kann Bücher online verlängern." },
      ],
    },
    solution: { s1: "r", s2: "n" },
  },
  {
    item: {
      id: "ts",
      type: "text_select",
      prompt: "Markieren Sie die zwei falschen Sätze.",
      max_points: 2,
      select_count: 2,
      segments: [
        { id: "z1", text: "Berlin ist die Hauptstadt Deutschlands.", selectable: true },
        { id: "z2", text: "Der Rhein fließt durch Wien.", selectable: true },
        { id: "z3", text: "In Deutschland gibt es 16 Bundesländer.", selectable: true },
        { id: "z4", text: "Hamburg liegt in Bayern.", selectable: true },
      ],
    },
    solution: ["z2", "z4"],
  },
  {
    item: { id: "sa", type: "short_answer", prompt: "In welcher Stadt studiert Lena?", max_points: 1, max_words: 3 },
    solution: ["München", "in München"],
  },
  {
    item: { id: "ot", type: "open_text", prompt: "Ihre E-Mail:", max_points: 0, min_words: 80, max_words: 150 },
    solution: null,
  },
  { item: { id: "sp", type: "speech", prompt: "Sprechen Sie jetzt.", max_points: 0 }, solution: null },
];

function fakeResult(item: Item, solution: unknown, value: unknown): ItemResult {
  const correct = JSON.stringify(solution) === JSON.stringify(value);
  return {
    item_id: item.id,
    type: item.type,
    response: value,
    points: correct ? item.max_points : 0,
    max_points: item.max_points,
    is_correct: correct && item.max_points > 0,
    needs_review: false,
    auto_scored: item.max_points > 0,
    solution,
    explanation: null,
  };
}

export function ItemsPlayground() {
  const t = useTranslations("dev.items");
  const [values, setValues] = useState<Record<string, unknown>>(() =>
    Object.fromEntries(SAMPLES.map((s) => [s.item.id, initialValue(s.item)])),
  );
  const [showResult, setShowResult] = useState(false);

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">{t("titel")}</h1>
        <Button variant="outline" onClick={() => setShowResult((v) => !v)}>
          {showResult ? t("ergebnisAus") : t("ergebnisZeigen")}
        </Button>
      </div>
      {SAMPLES.map(({ item, solution }) => (
        <section key={item.id} className="flex flex-col gap-3 rounded-xl border p-4">
          <p className="font-mono text-xs text-muted-foreground">{item.type}</p>
          <ItemView
            item={item}
            value={values[item.id]}
            onChange={(v) => setValues((s) => ({ ...s, [item.id]: v }))}
            disabled={showResult}
            result={showResult ? fakeResult(item, solution, values[item.id]) : undefined}
          />
          <p className="font-mono text-xs break-all text-muted-foreground">
            {t("wert")}: {JSON.stringify(values[item.id]) ?? "–"}
          </p>
        </section>
      ))}
    </div>
  );
}
