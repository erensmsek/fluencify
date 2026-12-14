import assert from "node:assert/strict";
import { test } from "node:test";

import { buildSteps, clampStep, keyAction, solutionResult } from "./present-core.ts";

test("erst der Text, dann jede Frage einzeln", () => {
  assert.deepEqual(buildSteps({ stimulus: [{}], items: [{}, {}] }), [
    { kind: "stimulus" },
    { kind: "item", index: 0 },
    { kind: "item", index: 1 },
  ]);
  assert.deepEqual(buildSteps({ stimulus: [], items: [{}] }), [{ kind: "item", index: 0 }]);
});

test("Tastenkürzel", () => {
  assert.equal(keyAction("ArrowRight"), "next");
  assert.equal(keyAction(" "), "next");
  assert.equal(keyAction("PageUp"), "prev");
  assert.equal(keyAction("l"), "solution");
  assert.equal(keyAction("F"), "fullscreen");
  assert.equal(keyAction("x"), null);
});

test("Schritte bleiben im gültigen Bereich", () => {
  assert.equal(clampStep(-1, 3), 0);
  assert.equal(clampStep(5, 3), 2);
  assert.equal(clampStep(1, 3), 1);
});

test("Lösung wird als richtige Antwort dargestellt", () => {
  const r = solutionResult({ id: "i1", type: "single_choice" }, "b", "Weil …");
  assert.equal(r.response, "b");
  assert.equal(r.is_correct, true);
  assert.equal(r.explanation, "Weil …");
});
