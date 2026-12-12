import { apiRequest } from "./client";
import type { components } from "./schema";

export type LabSummary = components["schemas"]["LabSummaryOut"];
export type LabDetail = components["schemas"]["LabDetailOut"];
export type LabStep = components["schemas"]["LabStepOut"];
export type LabSubmission = components["schemas"]["LabSubmissionOut"];

export async function getLab(
  trackSlug: string,
  moduleSlug: string,
  labSlug: string,
): Promise<LabDetail> {
  const path =
    `/tracks/${encodeURIComponent(trackSlug)}` +
    `/modules/${encodeURIComponent(moduleSlug)}` +
    `/labs/${encodeURIComponent(labSlug)}`;
  return apiRequest<LabDetail>(path);
}

export async function submitLabStepCheck(
  labId: string,
  stepId: string,
  results: Record<string, boolean>,
  durationMs?: number,
): Promise<LabSubmission> {
  return apiRequest<LabSubmission>(
    `/labs/${encodeURIComponent(labId)}/steps/${encodeURIComponent(stepId)}/check`,
    {
      method: "POST",
      auth: true,
      body: JSON.stringify({ results, duration_ms: durationMs ?? null }),
    },
  );
}
