// Çalıştırma: `npm test` (web/ içinde). Node'un yerleşik test aracı; ek paket gerekmez.
import assert from "node:assert/strict";
import { describe, it } from "node:test";

import {
  clearDraft,
  countWords,
  draftKey,
  emptyDraft,
  errorKey,
  formatClock,
  insertAt,
  isFinished,
  loadDraft,
  parseDraft,
  remainingSeconds,
  saveDraft,
  serializeDraft,
  umlautForKey,
  wordState,
  wordTarget,
} from "./writing-core.ts";

function memoryStore() {
  const data = new Map<string, string>();
  return {
    data,
    getItem: (k: string) => data.get(k) ?? null,
    setItem: (k: string, v: string) => void data.set(k, v),
    removeItem: (k: string) => void data.delete(k),
  };
}

describe("kelime sayısı ve hedef", () => {
  it("boşlukları doğru sayar", () => {
    assert.equal(countWords(""), 0);
    assert.equal(countWords("   \n "), 0);
    assert.equal(countWords("Sehr geehrte  Frau\nDr. Krüger,"), 5);
  });

  it("SCH-1 ≥ 200, SCH-2 100–150 varsayılanları", () => {
    const none = { min_words: null, max_words: null };
    assert.deepEqual(wordTarget("SCH-1", none), { min: 200, max: null });
    assert.deepEqual(wordTarget("SCH-2", none), { min: 100, max: 150 });
    assert.deepEqual(wordTarget("GEN-WRITE", none), { min: null, max: null });
  });

  it("item değerleri varsayılanın önüne geçer", () => {
    assert.deepEqual(wordTarget("SCH-2", { min_words: 80, max_words: null }), { min: 80, max: 150 });
  });

  it("renk durumu", () => {
    const t = { min: 100, max: 150 };
    assert.equal(wordState(0, t), "empty");
    assert.equal(wordState(99, t), "under");
    assert.equal(wordState(100, t), "ok");
    assert.equal(wordState(150, t), "ok");
    assert.equal(wordState(151, t), "over");
    assert.equal(wordState(500, { min: 200, max: null }), "ok");
  });
});

describe("umlaut", () => {
  const key = (code: string, extra: Partial<Parameters<typeof umlautForKey>[0]> = {}) =>
    umlautForKey({ code, altKey: true, shiftKey: false, ctrlKey: false, metaKey: false, ...extra });

  it("Alt + a/o/u/s", () => {
    assert.equal(key("KeyA"), "ä");
    assert.equal(key("KeyO", { shiftKey: true }), "Ö");
    assert.equal(key("KeyS"), "ß");
  });

  it("Alt yoksa, Ctrl/Cmd varsa veya başka tuşta devreye girmez", () => {
    assert.equal(key("KeyA", { altKey: false }), null);
    assert.equal(key("KeyA", { ctrlKey: true }), null);
    assert.equal(key("KeyA", { metaKey: true }), null);
    assert.equal(key("KeyL"), null);
  });

  it("imleç konumuna ekler, seçimi değiştirir", () => {
    assert.deepEqual(insertAt("Mdchen", 1, 1, "ä"), { value: "Mädchen", caret: 2 });
    assert.deepEqual(insertAt("Strasse", 4, 6, "ß"), { value: "Straße", caret: 5 });
    assert.deepEqual(insertAt("ab", 99, 99, "ü"), { value: "abü", caret: 3 });
  });
});

describe("taslak", () => {
  it("kaydedilip geri okunur (yenileme senaryosu)", () => {
    const store = memoryStore();
    const draft = { ...emptyDraft(), text: "Liebe Anna,\n\nwie geht's?", submissionId: "s1", updatedAt: 5 };
    assert.equal(saveDraft(store, "t1", draft), true);
    assert.ok(store.data.has(draftKey("t1")));
    assert.deepEqual(loadDraft(store, "t1"), draft);
    assert.equal(loadDraft(store, "baska"), null);
    clearDraft(store, "t1");
    assert.equal(loadDraft(store, "t1"), null);
  });

  it("bozuk veya eski biçimli kayıtları yok sayar", () => {
    assert.equal(parseDraft(null), null);
    assert.equal(parseDraft("{kaputt"), null);
    assert.equal(parseDraft(JSON.stringify({ v: 99, text: "x" })), null);
    assert.equal(parseDraft(JSON.stringify({ v: 1 })), null);
    const ok = parseDraft(JSON.stringify({ v: 1, text: "Hallo", timerStartedAt: "gestern" }));
    assert.equal(ok?.text, "Hallo");
    assert.equal(ok?.timerStartedAt, null);
  });

  it("localStorage hata verirse çökmez", () => {
    const broken = {
      getItem: () => {
        throw new Error("blocked");
      },
      setItem: () => {
        throw new Error("quota");
      },
      removeItem: () => {
        throw new Error("blocked");
      },
    };
    assert.equal(loadDraft(broken, "t1"), null);
    assert.equal(saveDraft(broken, "t1", emptyDraft()), false);
    assert.doesNotThrow(() => clearDraft(broken, "t1"));
    assert.equal(saveDraft(null, "t1", emptyDraft()), false);
  });

  it("serileştirme sürüm taşır", () => {
    assert.equal(JSON.parse(serializeDraft(emptyDraft())).v, 1);
  });
});

describe("süre ve durum", () => {
  it("kalan süre", () => {
    assert.equal(remainingSeconds(0, 3600, 0), 3600);
    assert.equal(remainingSeconds(0, 3600, 1_500), 3599);
    assert.equal(remainingSeconds(0, 60, 120_000), 0);
  });

  it("saat biçimi", () => {
    assert.equal(formatClock(0), "00:00");
    assert.equal(formatClock(754), "12:34");
    assert.equal(formatClock(3723), "1:02:03");
  });

  it("bitmiş durumlar ve hata anahtarları", () => {
    assert.equal(isFinished("done"), true);
    assert.equal(isFinished("failed"), true);
    assert.equal(isFinished("analyzing"), false);
    assert.equal(errorKey("LLM_UNAVAILABLE"), "LLM_UNAVAILABLE");
    assert.equal(errorKey("SOMETHING_NEW"), "allgemein");
    assert.equal(errorKey(null), "allgemein");
  });
});
