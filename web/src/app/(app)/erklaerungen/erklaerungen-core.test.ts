import assert from "node:assert/strict";
import { test } from "node:test";

import { allAnswered, blockAnchor, highlightSegments, listQuery, parseBold } from "./erklaerungen-core.ts";

test("**fett** wird in Segmente zerlegt", () => {
  assert.deepEqual(parseBold("Im **Passiv** ist **wichtig**."), [
    { text: "Im ", strong: false },
    { text: "Passiv", strong: true },
    { text: " ist ", strong: false },
    { text: "wichtig", strong: true },
    { text: ".", strong: false },
  ]);
  assert.deepEqual(parseBold("ohne Markierung"), [{ text: "ohne Markierung", strong: false }]);
  // nicht geschlossenes ** bleibt sichtbar
  assert.deepEqual(parseBold("a **b"), [{ text: "a **b", strong: false }]);
});

test("Hervorhebungen im Beispielsatz", () => {
  assert.deepEqual(highlightSegments("Ich bleibe, weil es regnet.", ["weil", "regnet"]), [
    { text: "Ich bleibe, ", strong: false },
    { text: "weil", strong: true },
    { text: " es ", strong: false },
    { text: "regnet", strong: true },
    { text: ".", strong: false },
  ]);
  // Reihenfolge in der Liste egal, fehlende Teile ignoriert
  assert.deepEqual(highlightSegments("ab ab", ["ab", "ab", "zz"]), [
    { text: "ab", strong: true },
    { text: " ", strong: false },
    { text: "ab", strong: true },
  ]);
  assert.deepEqual(highlightSegments("Satz.", []), [{ text: "Satz.", strong: false }]);
});

test("Listenabfrage ohne leere Filter", () => {
  assert.equal(listQuery({}), "");
  assert.equal(listQuery({ level: "B1", q: "  passiv " }), "?level=B1&q=passiv");
  assert.equal(listQuery({ category: "akademisch", q: "" }), "?category=akademisch");
});

test("Mini-Kontrolle vollständig?", () => {
  assert.equal(allAnswered(["a", "b"], { a: "x" }), false);
  assert.equal(allAnswered(["a", "b"], { a: "x", b: "y" }), true);
  assert.equal(allAnswered([], {}), false);
  assert.equal(blockAnchor(0), "block-1");
});
