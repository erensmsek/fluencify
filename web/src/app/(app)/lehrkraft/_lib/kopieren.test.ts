import assert from "node:assert/strict";
import { test } from "node:test";

import { kopieren } from "./kopieren.ts";

function fakeDokument(ok: boolean | "wirft") {
  const kinder: unknown[] = [];
  const kopiert: string[] = [];
  let aktuell = "";
  const dokument = {
    createElement: () => {
      const el = {
        value: "",
        style: {} as Record<string, string>,
        setAttribute() {},
        select() {
          aktuell = el.value;
        },
        setSelectionRange() {},
      };
      return el as unknown as HTMLTextAreaElement;
    },
    body: {
      appendChild: (el: unknown) => kinder.push(el),
      removeChild: (el: unknown) => kinder.splice(kinder.indexOf(el), 1),
    },
    execCommand: () => {
      if (ok === "wirft") throw new Error("nicht unterstützt");
      if (ok) kopiert.push(aktuell);
      return ok;
    },
  };
  return { dokument, kinder, kopiert };
}

const LINK = "http://192.168.1.20:3000/klassen/beitreten?code=B2KURS";

test("sicherer Kontext: Clipboard-API", async () => {
  const geschrieben: string[] = [];
  const res = await kopieren(LINK, {
    clipboard: { writeText: async (t) => void geschrieben.push(t) },
    sicher: true,
    dokument: fakeDokument(true).dokument,
  });
  assert.equal(res, "clipboard");
  assert.deepEqual(geschrieben, [LINK]);
});

test("http://LAN-IP: keine Clipboard-API → execCommand-Ersatz, Feld wird wieder entfernt", async () => {
  const fake = fakeDokument(true);
  const res = await kopieren(LINK, { clipboard: undefined, sicher: false, dokument: fake.dokument });
  assert.equal(res, "execCommand");
  assert.deepEqual(fake.kopiert, [LINK]);
  assert.equal(fake.kinder.length, 0);
});

test("Clipboard verweigert → Ersatzweg", async () => {
  const fake = fakeDokument(true);
  const res = await kopieren(LINK, {
    clipboard: { writeText: () => Promise.reject(new Error("NotAllowedError")) },
    sicher: true,
    dokument: fake.dokument,
  });
  assert.equal(res, "execCommand");
});

test("nichts klappt → 'fehler' statt stillem Scheitern", async () => {
  assert.equal(await kopieren(LINK, { sicher: false, dokument: fakeDokument(false).dokument }), "fehler");
  const wirft = fakeDokument("wirft");
  assert.equal(await kopieren(LINK, { sicher: false, dokument: wirft.dokument }), "fehler");
  assert.equal(wirft.kinder.length, 0);
  assert.equal(await kopieren(LINK, {}), "fehler");
});
