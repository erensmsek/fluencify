// Çalıştırma: `npm test` (web/ içinde).
import assert from "node:assert/strict";
import { describe, it } from "node:test";

import { letter, markPassages, nextOpenGap, paragraphs, splitGapText } from "./lesen-layout.ts";

describe("splitGapText", () => {
  it("trennt Text und Lücken", () => {
    assert.deepEqual(splitGapText("Ich {{g1}} heute {{ g2 }}."), [
      { kind: "text", text: "Ich " },
      { kind: "gap", id: "g1" },
      { kind: "text", text: " heute " },
      { kind: "gap", id: "g2" },
      { kind: "text", text: "." },
    ]);
  });

  it("kommt mit Lücke am Anfang und ohne Lücken zurecht", () => {
    assert.deepEqual(splitGapText("{{a}} b"), [
      { kind: "gap", id: "a" },
      { kind: "text", text: " b" },
    ]);
    assert.deepEqual(splitGapText("kein Marker"), [{ kind: "text", text: "kein Marker" }]);
  });
});

describe("nextOpenGap", () => {
  const ids = ["g1", "g2", "g3"];
  it("springt zur nächsten offenen Lücke, notfalls von vorn", () => {
    assert.equal(nextOpenGap(ids, { g1: "a" }, "g1"), "g2");
    assert.equal(nextOpenGap(ids, { g1: "a", g3: "b" }, "g3"), "g2");
    assert.equal(nextOpenGap(ids, { g2: "a", g3: "b" }, "g3"), "g1");
  });
  it("gibt null zurück, wenn alles ausgefüllt ist", () => {
    assert.equal(nextOpenGap(ids, { g1: "a", g2: "b", g3: "c" }, "g2"), null);
  });
});

describe("paragraphs", () => {
  it("teilt an Leerzeilen und entfernt leere Absätze", () => {
    assert.deepEqual(paragraphs("Eins\nzwei\n\n  \nDrei\n\n"), ["Eins\nzwei", "Drei"]);
  });
});

describe("markPassages", () => {
  const body = "Erstens ist das gut. Zweitens ist das schlecht. Drittens bleibt alles offen.";

  it("markiert die Fundstellen in Textreihenfolge", () => {
    const segs = markPassages(body, [
      { id: "t2", text: "bleibt alles offen" },
      { id: "t1", text: "Zweitens ist das schlecht." },
    ]);
    assert.deepEqual(
      segs.filter((s) => s.targetId).map((s) => s.targetId),
      ["t1", "t2"],
    );
    assert.equal(segs.map((s) => s.text).join(""), body);
  });

  it("überspringt fehlende und überlappende Stellen", () => {
    const segs = markPassages(body, [
      { id: "t1", text: "ist das gut" },
      { id: "t2", text: "das gut. Zweitens" },
      { id: "t3", text: "gibt es nicht" },
    ]);
    assert.deepEqual(
      segs.filter((s) => s.targetId).map((s) => s.targetId),
      ["t1"],
    );
    assert.equal(segs.map((s) => s.text).join(""), body);
  });
});

it("letter", () => {
  assert.equal(letter(0), "A");
  assert.equal(letter(7), "H");
});
