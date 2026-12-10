"use client";

import { useQuery } from "@tanstack/react-query";
import { getTutorConversation } from "@/lib/api/tutor";

export function useTutorConversation(conversationId: string | null) {
  return useQuery({
    queryKey: ["tutor-conversation", conversationId],
    queryFn: () => getTutorConversation(conversationId as string),
    enabled: conversationId !== null,
    retry: false,
  });
}
