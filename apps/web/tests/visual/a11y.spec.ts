import { AxeBuilder } from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const STORIES = [
  { id: "ui-button--primary", name: "button-primary" },
  { id: "ui-button--sizes", name: "button-sizes" },
  { id: "ui-card--default", name: "card-default" },
  { id: "ui-glossarytip--default", name: "glossary-tip" },
  { id: "ui-heroscene--default", name: "hero-scene" },
  { id: "ui-sceneplayer--default", name: "scene-player" },
  { id: "ui-sceneplayer--flow", name: "scene-flow" },
  { id: "ui-sceneplayer--tree", name: "scene-tree" },
  { id: "ui-sceneplayer--graph", name: "scene-graph" },
  { id: "ui-sceneplayer--plot", name: "scene-plot" },
  { id: "ui-sceneplayer--memory-code", name: "scene-memory-code" },
  { id: "ui-sceneplayer--table", name: "scene-table" },
  { id: "ui-sceneplayer--embedding", name: "scene-embedding" },
  { id: "ui-sceneplayer--terminal", name: "scene-terminal" },
  { id: "ui-lessonbody--default", name: "lesson-body" },
  { id: "ui-quizsection--default", name: "quiz-section" },
  { id: "ui-progressring--states", name: "progress-ring" },
  { id: "ui-roadmapmap--default", name: "roadmap-map" },
  { id: "ui-streakchip--default", name: "streak-chip" },
  { id: "ui-reviewsession--default", name: "review-session" },
  { id: "ui-feynmanstep--default", name: "feynman-step" },
  { id: "ui-mascot--states", name: "mascot" },
  { id: "ui-practicerunner--default", name: "practice-runner" },
  { id: "ui-labview--default", name: "lab-view" },
  { id: "ui-labview--terminal-git", name: "lab-terminal-git" },
  { id: "ui-tutorpanel--default", name: "tutor-panel" },
] as const;

for (const story of STORIES) {
  test(`a11y: ${story.name}`, async ({ page }) => {
    await page.goto(`/iframe.html?id=${story.id}&viewMode=story`, {
      waitUntil: "networkidle",
    });
    await expect(page.locator("#storybook-root")).toBeVisible();

    const results = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa"])
      .analyze();
    expect(results.violations).toEqual([]);
  });
}
