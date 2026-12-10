"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { getLab, submitLabStepCheck } from "@/lib/api/labs";

export function useLab(trackSlug: string, moduleSlug: string, labSlug: string) {
  return useQuery({
    queryKey: ["lab", trackSlug, moduleSlug, labSlug],
    queryFn: () => getLab(trackSlug, moduleSlug, labSlug),
    retry: false,
  });
}

export function useSubmitLabStep() {
  return useMutation({
    mutationFn: (input: {
      labId: string;
      stepId: string;
      results: Record<string, boolean>;
      durationMs?: number;
    }) =>
      submitLabStepCheck(
        input.labId,
        input.stepId,
        input.results,
        input.durationMs,
      ),
  });
}
