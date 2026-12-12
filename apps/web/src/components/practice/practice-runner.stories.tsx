import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { PracticeRunner } from "./practice-runner";
import uzMessages from "../../messages/uz.json";

if (typeof window !== "undefined") {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input.toString();
    if (url.includes("/practice-tasks/") && init?.method === "POST") {
      return new Response(
        JSON.stringify({
          task_id: "task-1",
          passed: false,
          results: [{ name: "yosh 12 ga teng", passed: false }],
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      );
    }
    return originalFetch(input, init);
  };
}

const meta: Meta<typeof PracticeRunner> = {
  title: "UI/PracticeRunner",
  component: PracticeRunner,
  tags: ["autodocs"],
  decorators: [
    (Story) => (
      <NextIntlClientProvider locale="uz" messages={uzMessages}>
        <div style={{ maxWidth: 640 }}>
          <Story />
        </div>
      </NextIntlClientProvider>
    ),
  ],
  args: {
    starterCode: "print('salom')",
    taskId: "task-1",
    tests: [{ name: "yosh 12 ga teng", code: "assert yosh == 12" }],
  },
};

export default meta;
type Story = StoryObj<typeof PracticeRunner>;

export const Default: Story = {};
