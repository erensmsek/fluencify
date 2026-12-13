import assert from "node:assert/strict";
import { test } from "node:test";

import {
  answerSeconds,
  nextPhase,
  phaseSeconds,
  remainingSeconds,
  sopiControls,
  sopiPhases,
  stimulusVisible,
  type SopiTask,
} from "./sopi-core.ts";

const spr2: SopiTask = {
  timing: { prep_seconds: 60, answer_seconds: 90 },
  stimulus: [],
};
const text = { kind: "text", body: "Lesetext …" };
const spr3: SopiTask = {
  timing: {
    prep_seconds: 30,
    answer_seconds: 120,
    stimulus_visible_seconds: 240,
  },
  stimulus: [text],
};
const audio = { kind: "audio", src: "/media/audio/x.mp3" };
const image = { kind: "image", src: "/media/img/x.png" };
const spr1: SopiTask = {
  timing: { prep_seconds: 30, answer_seconds: 45 },
  stimulus: [image, audio],
};

test("Phasen je Aufgabentyp", () => {
  assert.deepEqual(sopiPhases(spr2), ["intro", "prep", "answer", "done"]);
  assert.deepEqual(sopiPhases(spr3), [
    "intro",
    "reading",
    "prep",
    "answer",
    "done",
  ]);
  assert.deepEqual(sopiPhases(spr1), [
    "intro",
    "partner",
    "prep",
    "answer",
    "done",
  ]);
  assert.deepEqual(
    sopiPhases({
      timing: { prep_seconds: null, answer_seconds: null },
      stimulus: [],
    }),
    ["intro", "answer", "done"],
  );
});

test("nextPhase und Zeiten", () => {
  const p = sopiPhases(spr3);
  assert.equal(nextPhase(p, "intro"), "reading");
  assert.equal(nextPhase(p, "reading"), "prep");
  assert.equal(nextPhase(p, "done"), "done");
  assert.equal(phaseSeconds(spr3, "reading"), 240);
  assert.equal(phaseSeconds(spr3, "prep"), 30);
  assert.equal(phaseSeconds(spr3, "answer"), 120);
  assert.equal(phaseSeconds(spr3, "intro"), null);
  assert.equal(
    answerSeconds({
      timing: { prep_seconds: null, answer_seconds: 600 },
      stimulus: [],
    }),
    180,
  );
  assert.equal(
    answerSeconds({
      timing: { prep_seconds: null, answer_seconds: null },
      stimulus: [],
    }),
    90,
  );
});

test("Lesetext nur in der Lesephase, Partner-Audio nur in der Partnerphase", () => {
  assert.equal(stimulusVisible(spr3, text, "intro"), false);
  assert.equal(stimulusVisible(spr3, text, "reading"), true);
  assert.equal(stimulusVisible(spr3, text, "prep"), false);
  assert.equal(stimulusVisible(spr3, text, "answer"), false);
  assert.equal(stimulusVisible(spr1, audio, "partner"), true);
  assert.equal(stimulusVisible(spr1, audio, "prep"), false);
  assert.equal(stimulusVisible(spr1, image, "intro"), true);
  assert.equal(stimulusVisible(spr1, image, "answer"), true);
  // Text ohne Lesezeit (z. B. kurze Situation) bleibt sichtbar
  const plain = {
    timing: { prep_seconds: 30, answer_seconds: 60 },
    stimulus: [text],
  };
  assert.equal(stimulusVisible(plain, text, "answer"), true);
});

test("Prüfungsmodus schaltet Überspringen, Abbrechen und Wiederholen ab", () => {
  assert.deepEqual(sopiControls(true), {
    skip: false,
    stopEarly: false,
    review: false,
    autoSubmit: true,
  });
  assert.deepEqual(sopiControls(false), {
    skip: true,
    stopEarly: true,
    review: true,
    autoSubmit: false,
  });
  assert.equal(remainingSeconds(60, 12.2), 48);
  assert.equal(remainingSeconds(60, 75), 0);
});
