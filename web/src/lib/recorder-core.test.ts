import assert from "node:assert/strict";
import { test } from "node:test";

import {
  browserFamily,
  extensionFor,
  formatClock,
  levelFromSamples,
  micErrorKind,
  needsNewRecording,
  pickMimeType,
  speakingErrorKey,
} from "./recorder-core.ts";

test("pickMimeType: webm/opus zuerst, Safari mp4, sonst leer", () => {
  assert.equal(
    pickMimeType(() => true),
    "audio/webm;codecs=opus",
  );
  assert.equal(
    pickMimeType((t) => t === "audio/mp4"),
    "audio/mp4",
  );
  assert.equal(
    pickMimeType(() => false),
    "",
  );
});

test("extensionFor", () => {
  assert.equal(extensionFor("audio/webm;codecs=opus"), "webm");
  assert.equal(extensionFor("audio/mp4"), "m4a");
  assert.equal(extensionFor("audio/ogg;codecs=opus"), "ogg");
  assert.equal(extensionFor(""), "webm");
});

test("formatClock", () => {
  assert.equal(formatClock(5), "0:05");
  assert.equal(formatClock(90), "1:30");
  assert.equal(formatClock(59.9), "0:59");
  assert.equal(formatClock(-3), "0:00");
});

test("levelFromSamples: Stille 0, lautes Signal begrenzt auf 1", () => {
  assert.equal(levelFromSamples(new Uint8Array(64).fill(128)), 0);
  assert.equal(levelFromSamples([]), 0);
  const loud = Uint8Array.from({ length: 64 }, (_, i) => (i % 2 ? 255 : 0));
  assert.equal(levelFromSamples(loud), 1);
  const soft = Uint8Array.from({ length: 64 }, (_, i) => (i % 2 ? 138 : 118));
  const lvl = levelFromSamples(soft);
  assert.ok(lvl > 0.2 && lvl < 0.5, String(lvl));
});

test("micErrorKind", () => {
  assert.equal(micErrorKind({ name: "NotAllowedError" }), "denied");
  assert.equal(micErrorKind({ name: "NotFoundError" }), "notFound");
  assert.equal(micErrorKind({ name: "NotReadableError" }), "inUse");
  assert.equal(micErrorKind(new TypeError("x")), "unsupported");
  assert.equal(micErrorKind(null), "other");
});

test("browserFamily", () => {
  const chrome =
    "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/131.0 Safari/537.36";
  assert.equal(browserFamily(chrome), "chrome");
  assert.equal(browserFamily(chrome + " Edg/131.0"), "edge");
  assert.equal(
    browserFamily("Mozilla/5.0 Gecko/20100101 Firefox/133.0"),
    "firefox",
  );
  assert.equal(
    browserFamily(
      "Mozilla/5.0 (Macintosh) AppleWebKit/605 Version/18.0 Safari/605.1.15",
    ),
    "safari",
  );
});

test("speakingErrorKey und needsNewRecording", () => {
  assert.equal(speakingErrorKey("NO_SPEECH"), "NO_SPEECH");
  assert.equal(speakingErrorKey("LLM_UNAVAILABLE"), "allgemein");
  assert.equal(speakingErrorKey(null), "allgemein");
  assert.equal(needsNewRecording("NO_SPEECH"), true);
  assert.equal(needsNewRecording("STT_UNAVAILABLE"), false);
});
