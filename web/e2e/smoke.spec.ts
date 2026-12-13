import { expect, test } from "@playwright/test";

import { mockAiSubmission, register, uniqueUser } from "./helpers";

// P07-T03: demodaki 5 kritik akış. Yapay zekâ gerektiren adımlar (SCH, SPR) taklit edilir.

test("1. Registrierung, Abmelden und Anmelden", async ({ page }) => {
  const user = await register(page, uniqueUser("login"));
  await page.getByRole("button", { name: "Abmelden" }).click();
  await expect(page).toHaveURL(/\/login/);

  await page.getByLabel("E-Mail-Adresse").fill(user.email);
  await page.getByLabel("Passwort").fill(user.password);
  await page.getByRole("button", { name: "Anmelden" }).click();
  await expect(page.getByRole("heading", { name: `Hallo, ${user.name}!` })).toBeVisible();
});

test("2. LES-3 üben und Ergebnis sehen", async ({ page }) => {
  await register(page);
  await page.goto("/aufgabe/ex-les3");
  await expect(page.getByRole("heading", { name: "Lernen mit dem Bildschirm" })).toBeVisible();

  // Her soru bir "Aufgabe n" bölgesi; her birinde ilk seçenek işaretlenir.
  const questions = page.getByRole("region", { name: /^Aufgabe \d+$/ });
  const count = await questions.count();
  expect(count).toBeGreaterThan(0);
  for (let i = 0; i < count; i++) await questions.nth(i).getByRole("radio").first().check();

  await page.getByRole("button", { name: "Abgeben", exact: true }).click();
  await expect(page.getByText("Ihr Ergebnis")).toBeVisible();
  await expect(page.getByText(new RegExp(`von ${count} Punkten`))).toBeVisible();
});

test("3. Schreiben abgeben und KI-Rückmeldung sehen (Gateway simuliert)", async ({ page }) => {
  await register(page);
  const mock = await mockAiSubmission(page, "writing", "E2E: Der Text ist gut gegliedert.");
  await page.goto("/aufgabe/ex-sch2");

  const text = "Die Grafik zeigt, dass immer mehr Studierende neben dem Studium arbeiten.";
  await page.getByRole("textbox").first().fill(text);
  await page.getByRole("button", { name: "Abgeben", exact: true }).click();

  await expect(page.getByText("E2E: Der Text ist gut gegliedert.")).toBeVisible();
  await expect(page.getByText(/KI-Einschätzung/).first()).toBeVisible();
  expect(mock.posted()?.body).toContain(text);
});

test("4. Sprechen SPR-2 mit simuliertem Mikrofon (Gateway simuliert)", async ({ page }) => {
  await register(page);
  const mock = await mockAiSubmission(page, "speaking", "E2E: Die Antwort ist klar begründet.");
  await page.goto("/aufgabe/ex-spr2");

  await page.getByRole("button", { name: "Start", exact: true }).click();
  await page.getByRole("button", { name: "Überspringen" }).click();
  const stop = page.getByRole("button", { name: "Aufnahme beenden" });
  await expect(stop).toBeVisible({ timeout: 20_000 });
  await page.waitForTimeout(2_500); // kurze Aufnahme vom Fake-Mikrofon
  await stop.click();
  await page.getByRole("button", { name: "Aufnahme senden" }).click();

  await expect(page.getByText("E2E: Die Antwort ist klar begründet.")).toBeVisible();
  await expect(page.getByText(/KI-Einschätzung/).first()).toBeVisible();
  expect(mock.posted()?.contentType).toContain("multipart/form-data");
});

test("5. Kurzsimulation mit 2 Aufgaben bis zum Ergebnis", async ({ page }) => {
  await register(page);
  await page.goto("/pruefung");
  const card = page.locator("li, article, section").filter({ hasText: "Lesen – Kurzsimulation (Beispiel)" }).last();
  await card.getByRole("button", { name: "Simulation starten" }).click();

  await expect(page.getByText("Aufgabe 1 von 2")).toBeVisible();
  await page.getByRole("button", { name: "Weiter", exact: true }).click();
  await page.getByRole("button", { name: "Ja, weiter" }).click();

  await expect(page.getByText("Aufgabe 2 von 2")).toBeVisible();
  await page.getByRole("button", { name: "Prüfung abgeben" }).click();
  await page.getByRole("button", { name: "Ja, abgeben" }).click();

  await expect(page.getByText(/Ergebnis: Lesen – Kurzsimulation/)).toBeVisible();
  await expect(page.getByText("Geschätzte Punktzahl")).toBeVisible();
});
