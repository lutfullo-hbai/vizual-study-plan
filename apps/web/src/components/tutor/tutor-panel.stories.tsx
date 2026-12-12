import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { QueryProvider } from "../providers/query-provider";
import { TutorPanel } from "./tutor-panel";
import uzMessages from "../../messages/uz.json";

if (typeof window !== "undefined") {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input.toString();
    if (
      url.includes("/tutor/conversations") &&
      init?.method === "POST" &&
      !url.includes("/messages")
    ) {
      return new Response(
        JSON.stringify({
          id: "conv-1",
          lesson_id: "lesson-1",
          created_at: "2026-12-10T12:00:00Z",
        }),
        { status: 201, headers: { "Content-Type": "application/json" } },
      );
    }
    if (url.includes("/messages/stream")) {
      return new Response(
        'event: delta\ndata: {"text":"Salom! Javob matni."}\n\nevent: done\ndata: {"message_id":"msg-1","tokens_used":42}\n\n',
        { status: 200, headers: { "Content-Type": "text/event-stream" } },
      );
    }
    if (url.includes("/tutor/conversations/conv-1")) {
      return new Response(
        JSON.stringify({
          conversation: {
            id: "conv-1",
            lesson_id: "lesson-1",
            created_at: "2026-12-10T12:00:00Z",
          },
          messages: [],
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      );
    }
    return originalFetch(input, init);
  };
}

const meta: Meta<typeof TutorPanel> = {
  title: "UI/TutorPanel",
  component: TutorPanel,
  tags: ["autodocs"],
  decorators: [
    (Story) => (
      <QueryProvider>
        <NextIntlClientProvider locale="uz" messages={uzMessages}>
          <div style={{ maxWidth: 640 }}>
            <Story />
          </div>
        </NextIntlClientProvider>
      </QueryProvider>
    ),
  ],
  args: {
    trackSlug: "ai-basics",
    moduleSlug: "intro",
    lessonSlug: "first-lesson",
  },
};

export default meta;
type Story = StoryObj<typeof TutorPanel>;

export const Default: Story = {};
