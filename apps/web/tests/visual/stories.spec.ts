import { expect, test } from "@playwright/test";

const STORIES = [
  { id: "ui-button--primary", name: "button-primary" },
  { id: "ui-button--sizes", name: "button-sizes" },
  { id: "ui-card--default", name: "card-default" },
] as const;

for (const story of STORIES) {
  test(`visual: ${story.name}`, async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto(`/iframe.html?id=${story.id}&viewMode=story`, {
      waitUntil: "networkidle",
    });
    await expect(page.locator("#storybook-root")).toBeVisible();
    await expect(page).toHaveScreenshot(`${story.name}.png`);
  });
}
