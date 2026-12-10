"use client";

import { useQuery } from "@tanstack/react-query";
import { getStreak, listAchievements } from "@/lib/api/streaks";

export function useUserStreak() {
  return useQuery({
    queryKey: ["user-streak"],
    queryFn: getStreak,
    retry: false,
    staleTime: 60_000,
  });
}

export function useAchievements() {
  return useQuery({
    queryKey: ["achievements"],
    queryFn: listAchievements,
    retry: false,
    staleTime: 60_000,
  });
}
