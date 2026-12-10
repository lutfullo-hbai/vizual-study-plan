"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { getDueReviews, gradeReview } from "@/lib/api/reviews";

export function useDueReviews() {
  return useQuery({
    queryKey: ["due-reviews"],
    queryFn: getDueReviews,
    retry: false,
  });
}

export function useGradeReview() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (input: { questionId: string; quality: number }) =>
      gradeReview(input.questionId, input.quality),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["due-reviews"] });
    },
  });
}
