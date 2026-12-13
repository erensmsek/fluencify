import assert from "node:assert/strict";
import { test } from "node:test";

import { klassenBeitrittUrl, oeffentlicheBasis, quizBeitrittUrl } from "./adresse.ts";

test("NEXT_PUBLIC_QUIZ_BASE_URL hat Vorrang, ohne Schrägstrich am Ende", () => {
  assert.deepEqual(oeffentlicheBasis("http://192.168.1.20:3000/ ", "http://localhost:3000"), {
    basis: "http://192.168.1.20:3000",
    nurLokal: false,
  });
});

test("ohne Variable: Seitenadresse; localhost wird erkannt", () => {
  assert.deepEqual(oeffentlicheBasis(undefined, "http://localhost:3000"), {
    basis: "http://localhost:3000",
    nurLokal: true,
  });
  assert.equal(oeffentlicheBasis("", "http://127.0.0.1:3000").nurLokal, true);
  assert.deepEqual(oeffentlicheBasis("", "http://192.168.1.20:3000"), {
    basis: "http://192.168.1.20:3000",
    nurLokal: false,
  });
  assert.equal(oeffentlicheBasis(undefined, "https://fluencify.example").nurLokal, false);
});

test("QR-Adresse führt mit PIN direkt zur Namenseingabe", () => {
  const url = quizBeitrittUrl("http://192.168.1.20:3000", "482913");
  assert.equal(url, "http://192.168.1.20:3000/quiz?pin=482913");
  assert.equal(new URL(url).searchParams.get("pin"), "482913");
});

test("Einladungslink der Klasse enthält den Code", () => {
  assert.equal(
    klassenBeitrittUrl("http://192.168.1.20:3000", "B2KURS"),
    "http://192.168.1.20:3000/klassen/beitreten?code=B2KURS",
  );
});
