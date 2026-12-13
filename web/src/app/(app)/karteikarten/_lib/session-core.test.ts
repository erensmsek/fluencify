import assert from "node:assert/strict";
import { test } from "node:test";

import { answer, genderKey, headword, isFinished, progressRatio, shuffled, startSession } from "./session-core.ts";

const cards = ["a", "b", "c", "d", "e"].map((id) => ({ id }));

test("Gewusst nimmt die Karte aus der Reihe", () => {
  const s = answer(startSession(cards), "gewusst");
  assert.deepEqual(
    s.queue.map((c) => c.id),
    ["b", "c", "d", "e"],
  );
  assert.equal(s.known, 1);
  assert.equal(progressRatio(s), 0.2);
});

test("Nochmal kommt nach drei Karten wieder", () => {
  const s = answer(startSession(cards), "nochmal");
  assert.deepEqual(
    s.queue.map((c) => c.id),
    ["b", "c", "d", "a", "e"],
  );
  assert.deepEqual(s.missed, ["a"]);
  assert.equal(s.again, 1);
});

test("Sitzung endet erst, wenn alles gewusst wurde", () => {
  let s = startSession(cards.slice(0, 2));
  s = answer(s, "nochmal"); // [b, a]
  s = answer(s, "gewusst"); // [a]
  assert.equal(isFinished(s), false);
  s = answer(s, "nochmal"); // [a]
  assert.deepEqual(s.missed, ["a"]);
  s = answer(s, "gewusst");
  assert.equal(isFinished(s), true);
  assert.equal(progressRatio(s), 1);
  assert.equal(s.again, 2);
});

test("Leere Sitzung ist fertig", () => {
  const s = startSession<{ id: string }>([]);
  assert.equal(isFinished(s), true);
  assert.equal(answer(s, "gewusst"), s);
});

test("Kopfwort mit Artikel", () => {
  assert.equal(headword({ word: "Wohnung", article: "die" }), "die Wohnung");
  assert.equal(headword({ word: "wohnen", article: null }), "wohnen");
  assert.equal(genderKey("das"), "das");
  assert.equal(genderKey(null), null);
});

test("Mischen ist reproduzierbar und verliert nichts", () => {
  const ids = cards.map((c) => c.id);
  const a = shuffled(ids, 42);
  assert.deepEqual(a, shuffled(ids, 42));
  assert.deepEqual([...a].sort(), ids);
  assert.notDeepEqual(shuffled(ids, 1), shuffled(ids, 2));
});
