// Çalıştırma: `npm test` (web/ içinde).
import assert from "node:assert/strict";
import { describe, it } from "node:test";

import { clampSeek, formatTime, initialExamState, secondsLeft } from "./audio-phase.ts";

const NOW = 1_000_000;
const base = { durationSeconds: 60, previewSeconds: 30, reviewSeconds: 20, now: NOW };

describe("initialExamState", () => {
  it("startet mit der Vorlesezeit, wenn noch nichts gehört wurde", () => {
    assert.deepEqual(initialExamState({ ...base, playedAt: null }), {
      phase: "preview",
      previewEndsAt: NOW + 30_000,
    });
  });

  it("ohne Vorlesezeit beginnt das Hören sofort", () => {
    assert.deepEqual(initialExamState({ ...base, previewSeconds: 0, playedAt: null }), {
      phase: "listening",
      offsetSeconds: 0,
    });
  });

  it("nach einem Neuladen läuft das Audio an der aktuellen Stelle weiter, nicht von vorn", () => {
    const s = initialExamState({ ...base, playedAt: NOW - 15_000 });
    assert.equal(s.phase, "listening");
    assert.equal(s.offsetSeconds, 15);
  });

  it("nach dem Ende des Audios folgt die Bearbeitungszeit", () => {
    const s = initialExamState({ ...base, playedAt: NOW - 70_000 });
    assert.deepEqual(s, { phase: "review", reviewEndsAt: NOW + 10_000 });
  });

  it("ist alles vorbei, bleibt es vorbei", () => {
    assert.deepEqual(initialExamState({ ...base, playedAt: NOW - 90_000 }), { phase: "done" });
  });
});

describe("Hilfsfunktionen", () => {
  it("secondsLeft rundet auf und wird nie negativ", () => {
    assert.equal(secondsLeft(NOW + 1_200, NOW), 2);
    assert.equal(secondsLeft(NOW - 5_000, NOW), 0);
    assert.equal(secondsLeft(undefined, NOW), 0);
  });

  it("formatTime", () => {
    assert.equal(formatTime(0), "0:00");
    assert.equal(formatTime(75.4), "1:15");
    assert.equal(formatTime(Number.NaN), "–:––");
    assert.equal(formatTime(null), "–:––");
  });

  it("clampSeek hält die Position im gültigen Bereich", () => {
    assert.equal(clampSeek(-4, 60), 0);
    assert.equal(clampSeek(65, 60), 60);
    assert.equal(clampSeek(12, null), 12);
  });
});
