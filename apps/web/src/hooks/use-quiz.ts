"use client";

import { useQuery } from "@tanstack/react-query";
import { getQuiz } from "@/lib/api/quiz";

// Quiz content is authored in Uzbek only (quiz.yaml), so the query is not
// keyed by locale.
export function useQuiz(
  trackSlug: string,
  moduleSlug: string,
  lessonSlug: string,
) {
  return useQuery({
    queryKey: ["quiz", trackSlug, moduleSlug, lessonSlug],
    queryFn: () => getQuiz(trackSlug, moduleSlug, lessonSlug),
    retry: false,
  });
}
