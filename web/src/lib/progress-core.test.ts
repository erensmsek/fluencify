import assert from "node:assert/strict";
import { test } from "node:test";

import { chartRows, shortDate, skillsWithData, studyTime, trendDirection } from "./progress-core.ts";

test("Diagrammzeilen pro Datum, Fertigkeiten in fester Reihenfolge", () => {
  const series = [
    { date: "2026-12-14", skill: "sprechen", scaled: 8, count: 1 },
    { date: "2026-12-13", skill: "lesen", scaled: 12, count: 2 },
    { date: "2026-12-14", skill: "lesen", scaled: 20, count: 1 },
    { date: "2026-12-14", skill: "wortschatz", scaled: 5, count: 1 },
  ];
  assert.deepEqual(chartRows(series), [
    { date: "2026-12-13", lesen: 12 },
    { date: "2026-12-14", lesen: 20, sprechen: 8 },
  ]);
  assert.deepEqual(skillsWithData(series), ["lesen", "sprechen"]);
  assert.deepEqual(chartRows([]), []);
});

test("Trend, Lernzeit, Datum", () => {
  assert.equal(trendDirection(null), null);
  assert.equal(trendDirection(0.4), "flat");
  assert.equal(trendDirection(-0.5), "down");
  assert.equal(trendDirection(4), "up");
  assert.deepEqual(studyTime(7830), { hours: 2, minutes: 10 });
  assert.deepEqual(studyTime(59), { hours: 0, minutes: 0 });
  assert.equal(shortDate("2026-12-04"), "4.12.");
});
