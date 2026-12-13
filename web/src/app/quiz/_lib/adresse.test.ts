import assert from "node:assert/strict";
import { test } from "node:test";

import { klassenBeitrittUrl, oeffentlicheBasis, quizBeitrittUrl } from "./adresse.ts";

test("Seitenadresse wird übernommen, localhost wird erkannt", () => {
  assert.deepEqual(oeffentlicheBasis("http://localhost:3000"), {
    basis: "http://localhost:3000",
    nurLokal: true,
  });
  assert.equal(oeffentlicheBasis("http://127.0.0.1:3000").nurLokal, true);
  assert.deepEqual(oeffentlicheBasis("http://192.168.1.20:3000"), {
    basis: "http://192.168.1.20:3000",
    nurLokal: false,
  });
  assert.equal(oeffentlicheBasis("https://fluencify.example/").basis, "https://fluencify.example");
  assert.equal(oeffentlicheBasis("https://fluencify.example").nurLokal, false);
});

test("QR-Adresse = <origin>/quiz?pin=<PIN> und führt direkt zur Namenseingabe", () => {
  const url = quizBeitrittUrl(oeffentlicheBasis("http://192.168.1.20:3000").basis, "482913");
  assert.equal(url, "http://192.168.1.20:3000/quiz?pin=482913");
  assert.equal(new URL(url).pathname, "/quiz");
  assert.equal(new URL(url).searchParams.get("pin"), "482913");
});

test("Einladungslink der Klasse enthält den Code", () => {
  assert.equal(
    klassenBeitrittUrl("http://192.168.1.20:3000", "B2KURS"),
    "http://192.168.1.20:3000/klassen/beitreten?code=B2KURS",
  );
});
