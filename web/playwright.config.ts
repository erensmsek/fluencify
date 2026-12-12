import { defineConfig, devices } from "@playwright/test";

/**
 * E2E smoke testleri (P07-T03). Çalışan bir yığına karşı koşar (varsayılan: docker compose,
 * http://localhost:3000). Ayrıntı: kök README "E2E smoke testleri".
 */
export default defineConfig({
  testDir: "./e2e",
  timeout: 60_000,
  expect: { timeout: 15_000 },
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: [["list"], ["html", { open: "never", outputFolder: "playwright-report" }]],
  outputDir: "test-results",
  use: {
    baseURL: process.env.E2E_BASE_URL ?? "http://localhost:3000",
    locale: "de-DE",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [
    {
      name: "chromium",
      use: {
        ...devices["Desktop Chrome"],
        permissions: ["microphone"],
        launchOptions: {
          // Gerçek mikrofon yerine Chromium'un sahte ses aygıtı (SPR-2 akışı).
          args: ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"],
        },
      },
    },
  ],
});
