"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  getUserProgress,
  updateLessonProgress,
  type LessonProgressStatus,
} from "@/lib/api/progress";

export function useUserProgress() {
  return useQuery({
    queryKey: ["user-progress"],
    queryFn: getUserProgress,
    retry: false,
    staleTime: 60_000,
  });
}

export function useUpdateLessonProgress() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (input: {
      trackSlug: string;
      moduleSlug: string;
      lessonSlug: string;
      status?: LessonProgressStatus;
      feynmanText?: string;
    }) =>
      updateLessonProgress(
        input.trackSlug,
        input.moduleSlug,
        input.lessonSlug,
        {
          status: input.status,
          feynman_text: input.feynmanText,
        },
      ),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["user-progress"] });
      void queryClient.invalidateQueries({ queryKey: ["user-streak"] });
      void queryClient.invalidateQueries({ queryKey: ["achievements"] });
    },
  });
}
