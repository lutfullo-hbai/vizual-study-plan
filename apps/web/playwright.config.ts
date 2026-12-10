import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/visual",
  snapshotDir: "./tests/visual/__snapshots__",
  timeout: 60_000,
  expect: {
    toHaveScreenshot: {
      animations: "disabled",
      maxDiffPixelRatio: 0.02,
    },
  },
  use: {
    baseURL: "http://127.0.0.1:6006",
    viewport: { width: 800, height: 600 },
  },
  webServer: {
    command:
      "pnpm build-storybook && python3 -m http.server 6006 --directory storybook-static --bind 127.0.0.1",
    url: "http://127.0.0.1:6006",
    reuseExistingServer: !process.env.CI,
    timeout: 300_000,
  },
});
