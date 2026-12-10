import type { components } from "./schema";

export type LessonDetail = components["schemas"]["LessonDetailOut"];
export type PracticeTaskDetail = components["schemas"]["PracticeTaskOut"];

export function serverApiBaseUrl(): string {
  const base =
    process.env.API_INTERNAL_URL ??
    process.env.NEXT_PUBLIC_API_URL ??
    "http://localhost:8000/api/v1";
  return base.replace(/\/+$/, "");
}

export async function fetchLessonDetail(
  trackSlug: string,
  moduleSlug: string,
  lessonSlug: string,
  locale: string,
): Promise<LessonDetail | null> {
  const path =
    `/tracks/${encodeURIComponent(trackSlug)}` +
    `/modules/${encodeURIComponent(moduleSlug)}` +
    `/lessons/${encodeURIComponent(lessonSlug)}?locale=${encodeURIComponent(locale)}`;
  try {
    const response = await fetch(`${serverApiBaseUrl()}${path}`, {
      headers: { accept: "application/json" },
      cache: "no-store",
    });
    if (!response.ok) {
      return null;
    }
    return (await response.json()) as LessonDetail;
  } catch {
    return null;
  }
}

export async function fetchPracticeTask(
  trackSlug: string,
  moduleSlug: string,
  lessonSlug: string,
): Promise<PracticeTaskDetail | null> {
  const path =
    `/tracks/${encodeURIComponent(trackSlug)}` +
    `/modules/${encodeURIComponent(moduleSlug)}` +
    `/lessons/${encodeURIComponent(lessonSlug)}/practice`;
  try {
    const response = await fetch(`${serverApiBaseUrl()}${path}`, {
      headers: { accept: "application/json" },
      cache: "no-store",
    });
    if (!response.ok) {
      return null;
    }
    return (await response.json()) as PracticeTaskDetail;
  } catch {
    return null;
  }
}
