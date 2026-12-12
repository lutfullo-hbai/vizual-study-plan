import { expect, test } from "@playwright/test";

test("scene player keyboard navigation", async ({ page }) => {
  await page.goto("/iframe.html?id=ui-sceneplayer--default&viewMode=story", {
    waitUntil: "networkidle",
  });

  const player = page.locator("section.scene-player");
  await expect(player).toBeVisible();
  await expect(page.locator(".scene-caption")).toContainText(
    "Bo‘sh quti turadi.",
  );

  await player.focus();
  await page.keyboard.press("ArrowRight");
  await expect(page.locator(".scene-caption")).toContainText(
    "Qutiga 5 soni tushadi.",
  );
  await expect(page.locator(".scene-progress")).toContainText("2 / 3");

  await page.keyboard.press("ArrowLeft");
  await expect(page.locator(".scene-caption")).toContainText(
    "Bo‘sh quti turadi.",
  );
});
