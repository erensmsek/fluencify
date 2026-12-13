import assert from "node:assert/strict";
import { test } from "node:test";

import { daysUntil, goalStatus, localIsoDate, targetFor } from "./goal-core.ts";

const skills = [
  { skill: "lesen", tdn: "5" as const },
  { skill: "hoeren", tdn: "4" as const },
  { skill: "schreiben", tdn: "3" as const },
  { skill: "sprechen", tdn: null },
];

test("Teilziel geht vor Gesamtziel", () => {
  assert.equal(targetFor("schreiben", 4, { schreiben: 5 }), 5);
  assert.equal(targetFor("lesen", 4, { schreiben: 5 }), 4);
  assert.equal(targetFor("lesen", null, { schreiben: 5 }), null);
  assert.equal(targetFor("lesen", null, null), null);
});

test("Gesamtziel TDN 4: Schreiben darunter, Sprechen ohne Daten", () => {
  const s = goalStatus(4, null, skills);
  assert.equal(s.hasGoal, true);
  assert.deepEqual(
    s.rows.map((r) => [r.skill, r.state]),
    [
      ["lesen", "reached"],
      ["hoeren", "reached"],
      ["schreiben", "below"],
      ["sprechen", "noData"],
    ],
  );
  assert.deepEqual(
    s.below.map((r) => r.skill),
    ["schreiben"],
  );
  assert.deepEqual(
    s.noData.map((r) => r.skill),
    ["sprechen"],
  );
  assert.equal(s.commonTarget, 4);
});

test("unter TDN 3 liegt unter jedem Ziel", () => {
  const s = goalStatus(3, null, [{ skill: "lesen", tdn: "unter3" }]);
  assert.equal(s.rows[0].state, "below");
});

test("unterschiedliche Teilziele → kein gemeinsames Ziel", () => {
  const s = goalStatus(4, { lesen: 5 }, skills);
  assert.equal(s.commonTarget, null);
  assert.deepEqual(
    s.rows.find((r) => r.skill === "lesen"),
    { skill: "lesen", target: 5, current: "5", state: "reached" },
  );
});

test("nur Teilziele, ohne Gesamtziel", () => {
  const s = goalStatus(null, { schreiben: 4 }, skills);
  assert.deepEqual(
    s.rows.map((r) => r.skill),
    ["schreiben"],
  );
  assert.equal(s.commonTarget, 4);
});

test("ohne Ziel", () => {
  const s = goalStatus(null, null, skills);
  assert.equal(s.hasGoal, false);
  assert.equal(s.commonTarget, null);
});

test("Tage bis zur Prüfung nach lokalem Kalender", () => {
  const today = new Date(2026, 11, 12, 23, 30); // 12.12., spät abends
  assert.equal(daysUntil("2026-12-12", today), 0);
  assert.equal(daysUntil("2026-12-13", today), 1);
  assert.equal(daysUntil("2027-01-11", today), 30);
  assert.equal(daysUntil("2026-12-01", today), -11);
  assert.equal(daysUntil("2027-03-29", new Date(2027, 2, 27)), 2); // Zeitumstellung
  assert.equal(daysUntil(null, today), null);
  assert.equal(daysUntil("12.12.2026", today), null);
});

test("lokales Datum für das Datumsfeld", () => {
  assert.equal(localIsoDate(new Date(2026, 0, 5)), "2026-01-05");
});
