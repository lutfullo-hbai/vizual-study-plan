import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { QueryProvider } from "../providers/query-provider";
import { GlossaryTip } from "./glossary-tip";
import uzMessages from "../../messages/uz.json";

if (typeof window !== "undefined") {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input.toString();
    if (url.includes("/glossary/")) {
      return new Response(
        JSON.stringify({
          slug: "ozgaruvchi",
          locale: "uz",
          term: "O‘zgaruvchi",
          kid_definition: "Qiymat saqlaydigan nomli quti.",
          formal_definition: "Qiymat saqlovchi nomlangan joy.",
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      );
    }
    return originalFetch(input, init);
  };
}

const meta: Meta<typeof GlossaryTip> = {
  title: "UI/GlossaryTip",
  component: GlossaryTip,
  tags: ["autodocs"],
  decorators: [
    (Story) => (
      <QueryProvider>
        <NextIntlClientProvider locale="uz" messages={uzMessages}>
          <div style={{ padding: 60 }}>
            <Story />
          </div>
        </NextIntlClientProvider>
      </QueryProvider>
    ),
  ],
  args: {
    term: "ozgaruvchi",
    children: "O‘zgaruvchi",
  },
};

export default meta;
type Story = StoryObj<typeof GlossaryTip>;

export const Default: Story = {};
