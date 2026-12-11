import assert from "node:assert/strict";
import { test } from "node:test";

import {
  clockOffset,
  formatCountdown,
  isWarning,
  minutes,
  percent,
  practiceHref,
  secondsLeft,
} from "./exam-core.ts";

test("Restzeit nach Serverzeit, auch bei falscher Client-Uhr", () => {
  const server = "2026-12-15T10:00:00Z";
  const deadline = "2026-12-15T10:04:00Z";
  const clientNow = Date.parse("2026-12-15T09:58:00Z"); // Client geht 2 Min. nach
  const off = clockOffset(server, clientNow);
  assert.equal(secondsLeft(deadline, clientNow, off), 240);
  assert.equal(secondsLeft(deadline, clientNow + 250_000, off), 0);
  assert.equal(secondsLeft(null, clientNow, off), 0);
});

test("Countdown-Format und Warnung", () => {
  assert.equal(formatCountdown(240), "4:00");
  assert.equal(formatCountdown(59.2), "1:00");
  assert.equal(formatCountdown(3725), "1:02:05");
  assert.equal(formatCountdown(-3), "0:00");
  assert.equal(isWarning(60), true);
  assert.equal(isWarning(61), false);
  assert.equal(minutes(3180), 53);
});

test("Übungslink und Prozent", () => {
  assert.equal(
    practiceHref("lesen", "LES-3"),
    "/ueben?fertigkeit=lesen&typ=LES-3",
  );
  assert.equal(percent(0.666), 67);
  assert.equal(percent(1.2), 100);
});
