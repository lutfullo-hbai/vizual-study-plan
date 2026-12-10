import { apiRequest } from "./client";
import type { components } from "./schema";

export type PracticeTaskDetail = components["schemas"]["PracticeTaskOut"];
export type PracticeTestDetail = components["schemas"]["PracticeTestOut"];
export type PracticeCheckOut = components["schemas"]["PracticeCheckOut"];

export interface PracticeCheckSubmission {
  code: string;
  results: Record<string, boolean>;
}

export async function submitPracticeCheck(
  taskId: string,
  submission: PracticeCheckSubmission,
): Promise<PracticeCheckOut> {
  return apiRequest<PracticeCheckOut>(
    `/practice-tasks/${encodeURIComponent(taskId)}/check`,
    {
      method: "POST",
      auth: true,
      body: JSON.stringify(submission),
    },
  );
}
