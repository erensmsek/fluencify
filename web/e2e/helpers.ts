import { expect, type Page, type Route } from "@playwright/test";

/** Her test kendi hesabını açar; e-posta benzersizdir (`example.com`, ayrılmış alan adı). */
export function uniqueUser(prefix = "smoke") {
  const id = `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
  return { name: "E2E Test", email: `${prefix}-${id}@e2e.example.com`, password: "e2e-smoke-pass" };
}

export async function register(page: Page, user = uniqueUser()) {
  await page.goto("/register");
  await page.getByLabel("Name").fill(user.name);
  await page.getByLabel("E-Mail-Adresse").fill(user.email);
  await page.getByLabel("Passwort").fill(user.password);
  await page.getByRole("button", { name: "Registrieren" }).click();
  // P18-T05: kayıttan sonra seviye testi teklif edilir; testler onu atlar.
  await page.getByRole("link", { name: "Später machen" }).click();
  await expect(page.getByRole("heading", { name: `Hallo, ${user.name}!` })).toBeVisible();
  return user;
}

const NOW = new Date().toISOString();

function submission(id: string, kind: "writing" | "speaking", extra: Record<string, unknown>) {
  return {
    id,
    attempt_id: "00000000-0000-0000-0000-000000000000",
    kind,
    status: "done",
    text: null,
    error_code: null,
    attempts_count: 1,
    can_retry: false,
    created_at: NOW,
    finished_at: NOW,
    reported: false,
    ...extra,
  };
}

function feedback(summary: string) {
  return {
    score: 3,
    criteria: {},
    summary,
    improved_version: null,
    provider: "e2e",
    model: "e2e-mock",
    from_cache: false,
    annotations: [],
  };
}

/**
 * Yapay zekâ adımını taklit eder: gönderim uç noktası ve gönderim sorgusu tarayıcıda yakalanır,
 * sabit bir geri bildirim döner. Deneme (`/api/attempts`) gerçek API'ye gider.
 * Böylece test kota harcamaz, internet istemez ve her seferinde aynı sonucu verir.
 */
export async function mockAiSubmission(page: Page, kind: "writing" | "speaking", summary: string) {
  const id = `e2e-${kind}-${Date.now()}`;
  let posted: { body: string | null; contentType: string | undefined } | null = null;
  await page.route(`**/api/submissions/${kind}`, async (route: Route) => {
    const req = route.request();
    posted = { body: kind === "writing" ? req.postData() : null, contentType: req.headers()["content-type"] };
    await route.fulfill({ status: 202, json: { id, status: "queued" } });
  });
  await page.route(`**/api/submissions/${id}`, (route) => {
    const extra =
      kind === "writing"
        ? { text: "E2E Text", feedback: feedback(summary) }
        : {
            transcript: "Ich würde an deiner Stelle das Wohnheim nehmen.",
            duration_sec: 5,
            speech_metrics: null,
            feedback: feedback(summary),
          };
    return route.fulfill({ json: submission(id, kind, extra) });
  });
  return { posted: () => posted };
}
