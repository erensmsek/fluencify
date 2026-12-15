import { expect, test, type Page } from "@playwright/test";

import { register } from "./helpers";

// P22-T08: Erklärungen uçtan uca – liste ve arama (boş durum dahil) → anlatım → mini kontrol
// (yanlış cevapta "Diesen Teil noch einmal lesen") → "Jetzt üben" ile alıştırma.
// Gereken içerik: content/erklaerungen/konnektoren.yaml ve örnek görev ex-gap-select
// (`python -m app.content.seed --include-examples`).

const SHOTS = process.env.E2E_SCREENSHOTS; // ör. ../docs/phases/img/p22 – boşsa ekran görüntüsü alınmaz

async function shot(page: Page, name: string) {
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/${name}.png`, fullPage: false });
}

/** Mini kontrol: soru metninden bulunan seçeneği işaretler (sorular "Frage n" grubudur). */
async function answer(page: Page, question: number, option: string) {
  await page.getByRole("group", { name: `Frage ${question}` }).getByLabel(option, { exact: true }).check();
}

test("Erklärung: Suche, Lesen, Mini-Kontrolle und Jetzt üben", async ({ page }) => {
  await register(page);
  await page.goto("/erklaerungen");
  await expect(page.getByRole("heading", { level: 1, name: "Erklärungen" })).toBeVisible();

  // Boş durum: sonuç yok → mesaj ve filtreyi sıfırlama
  const search = page.getByLabel("Erklärungen durchsuchen");
  await search.fill("xyzunbekannt");
  await expect(page.getByText("Keine Erklärung gefunden")).toBeVisible();
  await shot(page, "01-leer");
  await page.getByRole("button", { name: "Filter zurücksetzen" }).click();
  await expect(search).toHaveValue("");

  await search.fill("Konnektoren");
  const card = page.getByRole("link", { name: /Konnektoren: Sätze logisch verbinden/ });
  await expect(card).toBeVisible();
  await shot(page, "02-suche");
  await card.click();

  await expect(page).toHaveURL(/\/erklaerungen\/konnektoren$/);
  await expect(page.getByRole("heading", { level: 1, name: "Konnektoren: Sätze logisch verbinden" })).toBeVisible();
  await shot(page, "03-erklaerung");

  // Mini kontrol: tümü cevaplanmadan gönderilemez
  const pruefen = page.getByRole("button", { name: "Antworten prüfen" });
  await expect(pruefen).toBeDisabled();

  await answer(page, 1, "deshalb"); // bilerek yanlış (doğrusu: weil)
  await answer(page, 2, "Die Prüfung war schwer. Trotzdem habe ich bestanden.");
  await answer(page, 3, "Deshalb");
  await answer(page, 4, "Obwohl");
  await answer(page, 5, "Verb direkt danach");
  await answer(page, 6, "Verb direkt danach");
  await answer(page, 7, "Verb am Ende");
  await answer(page, 8, "Verb am Ende");
  await expect(pruefen).toBeEnabled();
  await pruefen.click();

  await expect(page.getByText("7 von 8 richtig")).toBeVisible();
  const first = page.getByRole("group", { name: "Frage 1" });
  await expect(first.getByText("Leider falsch")).toBeVisible();
  await shot(page, "04-kontrolle");

  // Yanlış cevaptan anlatımın ilgili bölümüne dönüş
  await first.getByRole("link", { name: "Diesen Teil noch einmal lesen" }).click();
  await expect(page).toHaveURL(/#block-3$/); // blockAnchor 1 tabanlı: block 2 → #block-3
  await expect(page.locator("#block-3")).toBeInViewport();

  // Sonuç kaydedildi: sayfa yenilenince son sonuç görünür
  await page.reload();
  await expect(page.getByText("Ihr letztes Ergebnis: 7 von 8 richtig.", { exact: false })).toBeVisible();

  // Jetzt üben → ilgili alıştırma açılır
  const ueben = page.getByRole("region", { name: "Jetzt üben" });
  await ueben.getByRole("link", { name: "Aufgabe 1" }).click();
  await expect(page).toHaveURL(/\/aufgabe\/ex-gap-select$/);
  await expect(page.getByRole("button", { name: "Abgeben", exact: true })).toBeVisible();

  // Listede okundu ve kontrol sonucu görünür
  await page.goto("/erklaerungen");
  await page.getByLabel("Erklärungen durchsuchen").fill("Konnektoren");
  const read = page.getByRole("link", { name: /Konnektoren: Sätze logisch verbinden/ });
  await expect(read.getByText("Kontrolle: 7/8")).toBeVisible();
});

test("Erklärung mobil (375 px): kein seitliches Scrollen, Tabelle scrollt für sich", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await register(page);
  await page.goto("/erklaerungen/konnektoren");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(1);

  // Tablolar klavyeyle odaklanabilen ve kendi içinde kayan bölgelerdir
  const table = page.locator('[role="region"][tabindex="0"]').first();
  await expect(table).toBeVisible();
  await table.focus();
  await expect(table).toBeFocused();
  await shot(page, "05-mobil");
});
