import { apiRequest } from "./client";
import type { components } from "./schema";

export type QuizDetail = components["schemas"]["QuizOut"];
export type QuizQuestion = components["schemas"]["QuizQuestionOut"];
export type QuizAttemptOut = components["schemas"]["QuizAttemptOut"];

export type QuizAnswers = Record<string, string | string[]>;

export async function getQuiz(
  trackSlug: string,
  moduleSlug: string,
  lessonSlug: string,
): Promise<QuizDetail> {
  const path =
    `/tracks/${encodeURIComponent(trackSlug)}` +
    `/modules/${encodeURIComponent(moduleSlug)}` +
    `/lessons/${encodeURIComponent(lessonSlug)}/quiz`;
  return apiRequest<QuizDetail>(path);
}

export async function submitQuizAttempt(
  quizId: string,
  answers: QuizAnswers,
): Promise<QuizAttemptOut> {
  return apiRequest<QuizAttemptOut>(
    `/quizzes/${encodeURIComponent(quizId)}/attempts`,
    {
      method: "POST",
      auth: true,
      body: JSON.stringify({ answers }),
    },
  );
}
