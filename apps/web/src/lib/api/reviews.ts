import { apiRequest } from "./client";
import type { components } from "./schema";

export type ReviewCard = components["schemas"]["ReviewCardOut"];

export async function getDueReviews(): Promise<ReviewCard[]> {
  return apiRequest<ReviewCard[]>("/users/me/reviews/due", { auth: true });
}

export async function gradeReview(
  questionId: string,
  quality: number,
): Promise<ReviewCard> {
  return apiRequest<ReviewCard>(
    `/users/me/reviews/${encodeURIComponent(questionId)}/grade`,
    {
      method: "POST",
      auth: true,
      body: JSON.stringify({ quality }),
    },
  );
}
