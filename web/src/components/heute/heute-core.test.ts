import assert from "node:assert/strict";
import { test } from "node:test";

import { buildHeute, MAX_ITEMS } from "./heute-core.ts";

const today = new Date(2026, 11, 15, 10);
const deck = { id: "a1-wohnen", title: "Wohnen" };
const emptyProgress = {
  skills: ["lesen", "hoeren", "schreiben", "sprechen"].map((skill) => ({ skill, count: 0 })),
  weak_task_types: [],
  simulations: [],
};

test("Neues Konto: neue Karten und erste Leseaufgabe", () => {
  const items = buildHeute({
    cards: { due_total: 0, new_total: 150, reviewed_today: 0, suggested_deck: deck },
    progress: emptyProgress,
    today,
  });
  assert.deepEqual(
    items.map((i) => i.kind),
    ["kartenNeu", "ersteAufgabe"],
  );
  assert.equal(items[0].href, "/karteikarten/a1-wohnen/wiederholen");
  assert.equal(items[0].values.count, 10);
});

test("Fällige Karten, schwacher Typ und Simulation", () => {
  const items = buildHeute({
    cards: { due_total: 23, new_total: 40, reviewed_today: 0, suggested_deck: deck },
    progress: {
      skills: [{ skill: "lesen", count: 5 }],
      weak_task_types: [{ task_type: "LES-3", task_type_name: "Lesen Teil 3", skill: "lesen", ratio: 0.416 }],
      simulations: [{ finished_at: "2026-12-01T10:00:00Z" }],
    },
    examDate: "2027-01-20",
    today,
  });
  assert.deepEqual(
    items.map((i) => i.kind),
    ["kartenFaellig", "schwacherTyp", "simulation"],
  );
  assert.equal(items[0].values.count, 23);
  assert.equal(items[1].href, "/ueben?fertigkeit=lesen&typ=LES-3");
  assert.equal(items[1].values.prozent, 42);
  assert.equal(items[2].values.tage, 36);
  assert.ok(items.length <= MAX_ITEMS);
});

test("Karten erledigt rutscht ans Ende", () => {
  const items = buildHeute({
    cards: { due_total: 0, new_total: 100, reviewed_today: 12, suggested_deck: deck },
    progress: { ...emptyProgress, skills: [{ skill: "lesen", count: 2 }] },
    today,
  });
  assert.deepEqual(
    items.map((i) => [i.kind, i.done]),
    [
      ["neueFertigkeit", false],
      ["kartenErledigt", true],
    ],
  );
  assert.equal(items[0].values.fertigkeit, "hoeren");
});

test("Keine Simulation, wenn kürzlich eine gemacht wurde oder kein Prüfungsdatum", () => {
  const recent = buildHeute({
    progress: { ...emptyProgress, simulations: [{ finished_at: "2026-12-13T10:00:00Z" }] },
    examDate: "2027-01-20",
    today,
  });
  assert.ok(!recent.some((i) => i.kind === "simulation"));
  const noDate = buildHeute({ progress: emptyProgress, today });
  assert.ok(!noDate.some((i) => i.kind === "simulation"));
});

test("Zahlen kommen vom vorgeschlagenen Stapel, wenn vorhanden", () => {
  const items = buildHeute({
    cards: { due_total: 28, new_total: 75, reviewed_today: 0, suggested_deck: { ...deck, stats: { due: 9, new: 4 } } },
    today,
  });
  assert.equal(items[0].kind, "kartenFaellig");
  assert.equal(items[0].values.count, 9);
});

test("Ohne Daten keine Einträge", () => {
  assert.deepEqual(buildHeute({ today }), []);
});
