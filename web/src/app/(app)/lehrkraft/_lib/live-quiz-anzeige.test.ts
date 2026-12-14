import assert from "node:assert/strict";
import { test } from "node:test";

import { liveQuizKartenModus, offeneSitzungFuer } from "./live-quiz-anzeige.ts";

test("Dashboard-Karte: für Lehrkräfte und Admins nicht sichtbar", () => {
  assert.equal(liveQuizKartenModus("lehrkraft", 0), "versteckt");
  assert.equal(liveQuizKartenModus("admin", 2), "versteckt");
});

test("Dashboard-Karte: Lernende sehen laufendes Quiz oder die schlichte Karte", () => {
  assert.equal(liveQuizKartenModus("lernende", 1), "laeuft");
  assert.equal(liveQuizKartenModus("lernende", 0), "sade");
  // Rolle (noch) unbekannt: wie Lernende behandeln, nie ein Fehler
  assert.equal(liveQuizKartenModus(undefined, 0), "sade");
});

test("Live starten: offene Sitzung desselben Quiz wird erkannt", () => {
  const sitzungen = [
    { pin: "111111", quiz_id: "q1" },
    { pin: "222222", quiz_id: "q2" },
  ];
  assert.equal(offeneSitzungFuer(sitzungen, "q2")?.pin, "222222");
  assert.equal(offeneSitzungFuer(sitzungen, "q3"), undefined);
  assert.equal(offeneSitzungFuer(undefined, "q1"), undefined);
});
