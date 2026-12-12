import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { QueryProvider } from "../providers/query-provider";
import { FeynmanStep } from "./feynman-step";
import uzMessages from "../../messages/uz.json";

const PROGRESS = {
  completed_count: 0,
  total_count: 1,
  percent: 0,
  lessons: [
    {
      track_slug: "ai-basics",
      module_slug: "intro",
      lesson_slug: "first-lesson",
      status: "in_progress",
      time_spent_s: 120,
      started_at: null,
      completed_at: null,
      feynman_text: "O‘zgaruvchi — qiymat saqlaydigan nomli quti.",
    },
  ],
};

if (typeof window !== "undefined") {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input.toString();
    if (url.includes("/users/me/progress")) {
      const isPut = init?.method === "PUT";
      return new Response(JSON.stringify(PROGRESS), {
        status: isPut ? 200 : 200,
        headers: { "Content-Type": "application/json" },
      });
    }
    return originalFetch(input, init);
  };
}

const meta: Meta<typeof FeynmanStep> = {
  title: "UI/FeynmanStep",
  component: FeynmanStep,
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
type Story = StoryObj<typeof FeynmanStep>;

export const Default: Story = {};
