import { apiRequest } from "./client";
import type { components } from "./schema";

export type UserProgress = components["schemas"]["UserProgressOut"];
export type LessonProgress = components["schemas"]["LessonProgressOut"];

export type LessonProgressStatus = "not_started" | "in_progress" | "completed";

export async function getUserProgress(): Promise<UserProgress> {
  return apiRequest<UserProgress>("/users/me/progress", { auth: true });
}

export async function updateLessonProgress(
  trackSlug: string,
  moduleSlug: string,
  lessonSlug: string,
  update: {
    status?: LessonProgressStatus;
    time_spent_s?: number;
    feynman_text?: string;
  },
): Promise<LessonProgress> {
  const path =
    `/tracks/${encodeURIComponent(trackSlug)}` +
    `/modules/${encodeURIComponent(moduleSlug)}` +
    `/lessons/${encodeURIComponent(lessonSlug)}/progress`;
  return apiRequest<LessonProgress>(path, {
    method: "PUT",
    auth: true,
    body: JSON.stringify({
      status: update.status ?? null,
      time_spent_s: update.time_spent_s ?? 0,
      feynman_text: update.feynman_text ?? null,
    }),
  });
}
