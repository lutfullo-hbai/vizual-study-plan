import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { QueryProvider } from "../providers/query-provider";
import { ReviewSession } from "./review-session";
import uzMessages from "../../messages/uz.json";

const DUE = [
  {
    id: "card-1",
    question_id: "q1",
    prompt: "O‘zgaruvchi nimani saqlaydi?",
    explanation: "Bitta qiymatni saqlaydi.",
    correct_option_texts: ["Bitta qiymat"],
    ease: 2.5,
    interval_days: 0,
    due_at: "2026-12-10T12:00:00Z",
    repetitions: 0,
  },
];

if (typeof window !== "undefined") {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input.toString();
    if (url.includes("/users/me/reviews/due")) {
      return new Response(JSON.stringify(DUE), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    }
    if (url.includes("/grade")) {
      return new Response(
        JSON.stringify({ ...DUE[0], repetitions: 1, interval_days: 1 }),
        {
          status: 200,
          headers: { "Content-Type": "application/json" },
        },
      );
    }
    return originalFetch(input, init);
  };
}

const meta: Meta<typeof ReviewSession> = {
  title: "UI/ReviewSession",
  component: ReviewSession,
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
};

export default meta;
type Story = StoryObj<typeof ReviewSession>;

export const Default: Story = {};
