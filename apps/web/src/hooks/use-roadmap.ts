"use client";

import { useQuery } from "@tanstack/react-query";
import { getRoadmap } from "@/lib/api/roadmap";

export function useRoadmap(locale: string) {
  return useQuery({
    queryKey: ["roadmap", locale],
    queryFn: () => getRoadmap(locale),
    retry: false,
  });
}
