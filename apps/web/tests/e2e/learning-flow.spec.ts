import { expect, test } from "@playwright/test";

const LESSON_PATH =
  "/uz/tracks/ai-basics/modules/dasturlash-asoslari/lessons/ozgaruvchi-nima";

test("register → lesson → quiz → progress", async ({ page }) => {
  const email = `e2e-${Date.now()}@example.com`;

  await page.goto("/uz/register");
  await page.getByLabel("Ismingiz").fill("E2E User");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Parol").fill("secret-password-123");
  await page.getByRole("button", { name: "Ro‘yxatdan o‘tish" }).click();
  await page.waitForURL("**/uz");
  await expect(page.getByText("E2E User")).toBeVisible();

  await page.goto(LESSON_PATH);
  await expect(
    page.getByRole("heading", { name: /O.zgaruvchi nima/ }),
  ).toBeVisible();
  await expect(page.locator(".scene-caption")).toContainText(
    "Bo'sh quti turadi.",
  );

  await page.getByRole("button", { name: "Keyingi" }).click();
  await expect(page.locator(".scene-caption")).toContainText(
    "Qutiga 5 soni tushadi.",
  );

  await page.getByLabel("Bitta qiymat").check();
  await page.getByRole("radio", { name: "To'g'ri", exact: true }).check();
  await page
    .getByLabel("Qiymat saqlaydigan nomli narsa nima?")
    .fill("O'zgaruvchi");
  await page
    .locator(".quiz-section")
    .getByRole("button", { name: "Yuborish" })
    .click();
  await expect(page.locator(".quiz-result")).toContainText("100%");
  await expect(page.locator(".quiz-result")).toContainText("O‘tdingiz!");

  await page.getByRole("button", { name: "Darsni tugatish" }).click();
  await expect(page.locator(".progress-status")).toContainText("Tugallangan");

  await page.goto("/uz/roadmap");
  await expect(
    page.getByRole("link", { name: /O.zgaruvchi nima/ }).first(),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: /O.zgaruvchi nima/ }).first(),
  ).toHaveClass(/status-completed/);
});
