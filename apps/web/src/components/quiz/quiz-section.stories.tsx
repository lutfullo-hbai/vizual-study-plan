import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { QueryProvider } from "../providers/query-provider";
import { QuizSection } from "./quiz-section";
import uzMessages from "../../messages/uz.json";

const QUIZ = {
  id: "quiz-1",
  lesson_slug: "first-lesson",
  pass_score: 70,
  questions: [
    {
      id: "q1",
      type: "single",
      prompt: "O‘zgaruvchi nimani saqlaydi?",
      options: [
        { id: "o1", text: "Bitta qiymat" },
        { id: "o2", text: "Hammasi" },
      ],
    },
    {
      id: "q2",
      type: "short_text",
      prompt: "Qiymat saqlaydigan nomli narsa nima?",
      options: [],
    },
  ],
};

if (typeof window !== "undefined") {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input.toString();
    if (url.includes("/quiz") && !url.includes("/attempts")) {
      return new Response(JSON.stringify(QUIZ), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    }
    if (url.includes("/attempts")) {
      return new Response(
        JSON.stringify({
          id: "attempt-1",
          quiz_id: "quiz-1",
          user_id: "user-1",
          score: 100,
          correct_count: 2,
          total_count: 2,
          passed: true,
          results: QUIZ.questions.map((question) => ({
            question_id: question.id,
            correct: true,
            correct_option_ids: question.id === "q1" ? ["o1"] : [],
            explanation: "Izoh matni.",
          })),
        }),
        { status: 201, headers: { "Content-Type": "application/json" } },
      );
    }
    return originalFetch(input, init);
  };
}

const meta: Meta<typeof QuizSection> = {
  title: "UI/QuizSection",
  component: QuizSection,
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
type Story = StoryObj<typeof QuizSection>;

export const Default: Story = {};
