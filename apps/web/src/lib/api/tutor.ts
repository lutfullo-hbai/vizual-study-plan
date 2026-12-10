import {
  apiBaseUrl,
  ApiError,
  apiRequest,
  ensureAccessToken,
  getAccessToken,
} from "./client";
import { parseSseBuffer } from "../sse";
import type { components } from "./schema";

export type TutorConversation = components["schemas"]["TutorConversationOut"];
export type TutorConversationDetail =
  components["schemas"]["TutorConversationDetailOut"];
export type TutorMessage = components["schemas"]["TutorMessageOut"];

export interface TutorStreamDone {
  message_id: string;
  tokens_used: number;
}

export async function createTutorConversation(
  trackSlug: string,
  moduleSlug: string,
  lessonSlug: string,
): Promise<TutorConversation> {
  const path =
    `/tracks/${encodeURIComponent(trackSlug)}` +
    `/modules/${encodeURIComponent(moduleSlug)}` +
    `/lessons/${encodeURIComponent(lessonSlug)}/tutor/conversations`;
  return apiRequest<TutorConversation>(path, {
    method: "POST",
    auth: true,
    body: JSON.stringify({}),
  });
}

export async function getTutorConversation(
  conversationId: string,
): Promise<TutorConversationDetail> {
  return apiRequest<TutorConversationDetail>(
    `/tutor/conversations/${conversationId}`,
    {
      auth: true,
    },
  );
}

export async function streamTutorMessage(
  conversationId: string,
  content: string,
  onDelta: (text: string) => void,
): Promise<TutorStreamDone> {
  await ensureAccessToken();
  const headers = new Headers({
    "Content-Type": "application/json",
    Accept: "text/event-stream",
  });
  const token = getAccessToken();
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const response = await fetch(
    `${apiBaseUrl()}/tutor/conversations/${encodeURIComponent(conversationId)}/messages/stream`,
    {
      method: "POST",
      headers,
      credentials: "include",
      body: JSON.stringify({ content }),
    },
  );
  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`;
    try {
      const problem = (await response.json()) as { detail?: unknown };
      if (typeof problem.detail === "string" && problem.detail) {
        detail = problem.detail;
      }
    } catch {
      // keep generic detail
    }
    throw new ApiError(response.status, detail);
  }
  if (!response.body) {
    throw new ApiError(response.status, "Empty stream");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let done: TutorStreamDone | null = null;
  for (;;) {
    const { done: streamDone, value } = await reader.read();
    if (streamDone) {
      break;
    }
    buffer += decoder.decode(value, { stream: true });
    const parsed = parseSseBuffer(buffer);
    buffer = parsed.rest;
    for (const event of parsed.events) {
      if (event.event === "delta") {
        const payload = JSON.parse(event.data) as { text?: unknown };
        if (typeof payload.text === "string") {
          onDelta(payload.text);
        }
      } else if (event.event === "done") {
        done = JSON.parse(event.data) as TutorStreamDone;
      }
    }
  }
  if (!done) {
    throw new ApiError(502, "Stream ended without completion");
  }
  return done;
}
