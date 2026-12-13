import assert from "node:assert/strict";
import { test } from "node:test";

import { answerQuotes, initials, markAnswerPassages } from "./hoeren-layout.ts";

test("answerQuotes: deutsche und gerade Anführungszeichen, Kürzungen mit …", () => {
  const texts = (e: string | null) => answerQuotes(e).map((q) => q.text);
  assert.deepEqual(texts("„Das Portal wird gerade gewartet.“"), [
    "Das Portal wird gerade gewartet",
  ]);
  assert.deepEqual(
    texts("„Bis zum fünfzehnten Februar. Danach kostet es eine Gebühr …“"),
    ["Bis zum fünfzehnten Februar. Danach kostet es eine Gebühr"],
  );
  assert.deepEqual(texts('Sie sagt "erst am Montag ... im Büro".'), [
    "erst am Montag",
    "im Büro",
  ]);
  assert.deepEqual(texts("keine Zitate"), []);
  assert.deepEqual(texts(null), []);
  assert.deepEqual(texts("„ja“"), []);
});

test("answerQuotes: Nummer vor dem Zitat = Aussage", () => {
  assert.deepEqual(answerQuotes("1: „ich arbeite“ 2: „in der Mensa“"), [
    { text: "ich arbeite", label: "1" },
    { text: "in der Mensa", label: "2" },
  ]);
});

test("markAnswerPassages: markiert Fundstellen pro Item, überspringt Fehlendes", () => {
  const transcript =
    "A: Das Portal wird gerade gewartet. B: Bis wann? A: Bis zum Freitag.";
  const segs = markAnswerPassages(transcript, [
    { id: "i1", explanation: "„Das Portal wird gerade gewartet.“" },
    { id: "i2", explanation: "„Bis zum Freitag“" },
    { id: "i3", explanation: "„steht nicht im Text“" },
    { id: "i4" },
  ]);
  assert.equal(segs.map((s) => s.text).join(""), transcript);
  assert.deepEqual(
    segs.filter((s) => s.targetId).map((s) => [s.targetId, s.text]),
    [
      ["1", "Das Portal wird gerade gewartet"],
      ["2", "Bis zum Freitag"],
    ],
  );
});

test("initials", () => {
  assert.equal(initials("Lena Berg"), "LB");
  assert.equal(initials("Frau Dr. Lena Berg"), "LB");
  assert.equal(initials("Tarek"), "T");
});
