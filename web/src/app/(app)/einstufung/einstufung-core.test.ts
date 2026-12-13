import assert from "node:assert/strict";
import { test } from "node:test";

import { maxQuestions, nextStep, progressPercent, ratioPercent, uebenHref } from "./einstufung-core.ts";

const base = { answered: 0, block_index: 0, max_blocks: 4, block_size: 5 };

test("höchstens 20 Fragen bei 4 Blöcken à 5", () => {
  assert.equal(maxQuestions(base), 20);
  assert.equal(maxQuestions({ max_blocks: 0, block_size: 5 }), 0);
});

test("Fortschritt wird begrenzt und gerundet", () => {
  assert.equal(progressPercent(0, 20), 0);
  assert.equal(progressPercent(7, 20), 35);
  assert.equal(progressPercent(25, 20), 100);
  assert.equal(progressPercent(3, 0), 0);
  assert.equal(progressPercent(1, 3), 33);
});

test("nächster Schritt: Frage, Ergebnis oder neu laden", () => {
  assert.equal(nextStep({ ...base, status: "in_progress", items: [{ id: "a" }] }), "question");
  assert.equal(nextStep({ ...base, status: "completed", items: [] }), "finish");
  assert.equal(nextStep({ ...base, status: "finished", items: [] }), "finish");
  assert.equal(nextStep({ ...base, status: "in_progress", items: [] }), "reload");
});

test("Link zum Üben-Katalog mit Niveaufilter", () => {
  assert.equal(uebenHref("B1"), "/ueben?niveau=B1");
});

test("Trefferquote in Prozent", () => {
  assert.equal(ratioPercent(4, 5), 80);
  assert.equal(ratioPercent(0, 0), 0);
  assert.equal(ratioPercent(2, 3), 67);
});
