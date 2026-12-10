import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 120_000,
  fullyParallel: false,
  use: {
    baseURL: process.env.E2E_WEB_URL ?? "http://127.0.0.1:13100",
  },
});
