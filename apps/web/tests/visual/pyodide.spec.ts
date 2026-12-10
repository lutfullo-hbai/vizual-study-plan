import { expect, test } from "@playwright/test";

test("practice runner executes Python in the browser", async ({ page }) => {
  await page.goto("/iframe.html?id=ui-practicerunner--default&viewMode=story", {
    waitUntil: "networkidle",
  });

  await page.getByRole("button", { name: "Ishga tushirish" }).click();
  await expect(page.locator(".practice-output")).toContainText("salom", {
    timeout: 60_000,
  });
});
