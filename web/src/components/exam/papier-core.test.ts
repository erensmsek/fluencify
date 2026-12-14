import assert from "node:assert/strict";
import { test } from "node:test";

import { answerLabel, openTransfers } from "./papier-core.ts";

const lv3 = {
  type: "single_choice",
  options: [
    { id: "j", text: "Ja" },
    { id: "n", text: "Nein" },
    { id: "x", text: "Text sagt dazu nichts" },
  ],
};
const lv2 = {
  type: "single_choice",
  options: [
    { id: "a", text: "Es kommen so viele Leute, dass man eine Nummer ziehen muss." },
    { id: "b", text: "Es ist nur noch selten geöffnet, weil Helfer fehlen." },
    { id: "c", text: "Es ist in eine größere Werkstatt umgezogen." },
  ],
};

test("kurze Optionen erscheinen als Text, lange als Buchstabe", () => {
  assert.equal(answerLabel(lv3, "x"), "Text sagt dazu nichts");
  assert.equal(answerLabel(lv2, "b"), "B");
});

test("leere oder unbekannte Antworten ergeben null", () => {
  assert.equal(answerLabel(lv3, null), null);
  assert.equal(answerLabel(lv3, ""), null);
  assert.equal(answerLabel(lv3, "z"), null);
  assert.equal(answerLabel({ type: "match" }, {}), null);
  assert.equal(answerLabel({ type: "match" }, { t1: "o2" }), "✓");
});

test("offene Übertragungen zählen", () => {
  assert.equal(openTransfers(["lv2", "lv3"], ["lv3"]), 1);
  assert.equal(openTransfers(["lv2", "lv3"], ["lv2", "lv3"]), 0);
});
