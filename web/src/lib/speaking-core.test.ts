import assert from "node:assert/strict";
import { test } from "node:test";

import {
  pausePositions,
  phrasings,
  speakingCategory,
  speakingRuleNotes,
  withPauses,
  type TimedWord,
} from "./speaking-core.ts";
import { segmentText } from "./writing-core.ts";

const T = "Also, ich würde das Wohnheim nehmen. Äh, weil es billig ist.";
const W: TimedWord[] = [
  ["Also,", 0, 0.4],
  ["ich", 0.5, 0.7],
  ["würde", 0.8, 1.1],
  ["das", 1.2, 1.3],
  ["Wohnheim", 1.4, 1.9],
  ["nehmen.", 2.0, 2.4],
  ["Äh,", 4.6, 4.9], // 2,2 s Pause
  ["weil", 5.0, 5.2],
  ["es", 5.3, 5.4],
  ["billig", 7.2, 7.6], // 1,8 s Pause
  ["ist.", 7.7, 7.9],
];

test("pausePositions findet lange Pausen an der richtigen Stelle", () => {
  const p = pausePositions(T, W);
  assert.deepEqual(
    p.map((x) => x.seconds),
    [2.2, 1.8],
  );
  assert.equal(T.slice(p[0].at, p[0].at + 3), "Äh,");
  assert.equal(T.slice(p[1].at, p[1].at + 6), "billig");
});

test("pausePositions überspringt unbekannte Wörter und kurze Pausen", () => {
  assert.deepEqual(pausePositions(T, W, 5), []);
  const p = pausePositions(T, [
    ["xyz", 0, 1],
    ["ich", 3, 3.2],
  ]);
  assert.equal(p.length, 1);
  assert.equal(T.slice(p[0].at, p[0].at + 3), "ich");
});

test("withPauses setzt Pausen zwischen Text und Markierungen", () => {
  const start = T.indexOf("billig ist");
  const segs = segmentText(T, [{ start, end: start + "billig ist".length }]);
  const pieces = withPauses(segs, pausePositions(T, W));
  assert.deepEqual(
    pieces.map((p) => p.kind),
    ["text", "pause", "text", "pause", "mark", "text"],
  );
  const rebuilt = pieces
    .map((p) => (p.kind === "pause" ? "|" : p.text))
    .join("");
  assert.equal(
    rebuilt,
    "Also, ich würde das Wohnheim nehmen. |Äh, weil es |billig ist.",
  );
});

test("speakingRuleNotes, speakingCategory, phrasings", () => {
  assert.deepEqual(
    speakingRuleNotes(["SHORT_ANSWER", "FLUENCY_BAND", "X", "SHORT_ANSWER"]),
    ["zuKurz", "fluessigkeit"],
  );
  assert.deepEqual(speakingRuleNotes(null), []);
  assert.equal(speakingCategory("register"), "register");
  assert.equal(speakingCategory("rechtschreibung"), "grammatik");
  assert.deepEqual(
    phrasings([{ original: "a", improved: "b" }, { original: 1 }, null]),
    [{ original: "a", improved: "b" }],
  );
});
