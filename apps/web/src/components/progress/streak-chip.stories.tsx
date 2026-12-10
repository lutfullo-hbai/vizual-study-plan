import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { QueryProvider } from "../providers/query-provider";
import { StreakChip } from "./streak-chip";
import uzMessages from "../../messages/uz.json";

if (typeof window !== "undefined") {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input.toString();
    if (url.includes("/users/me/streak")) {
      return new Response(
        JSON.stringify({
          current: 4,
          longest: 6,
          last_active_date: "2026-12-10",
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      );
    }
    return originalFetch(input, init);
  };
}

const meta: Meta<typeof StreakChip> = {
  title: "UI/StreakChip",
  component: StreakChip,
  tags: ["autodocs"],
  decorators: [
    (Story) => (
      <QueryProvider>
        <NextIntlClientProvider locale="uz" messages={uzMessages}>
          <Story />
        </NextIntlClientProvider>
      </QueryProvider>
    ),
  ],
};

export default meta;
type Story = StoryObj<typeof StreakChip>;

export const Default: Story = {};
