"use client";

import { useQuery } from "@tanstack/react-query";
import { loadCurrentUser } from "@/lib/api/current-user";

export function useCurrentUser() {
  return useQuery({
    queryKey: ["current-user"],
    queryFn: loadCurrentUser,
    retry: false,
    staleTime: 60_000,
  });
}
