import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { QueryProvider } from "../providers/query-provider";
import { LabView } from "./lab-view";
import uzMessages from "../../messages/uz.json";

const LAB = {
  id: "lab-1",
  slug: "py-basics",
  title: "Python asoslari",
  difficulty: "beginner",
  runner_kind: "pyodide",
  steps: [
    {
      id: "step-1",
      order_no: 0,
      instruction: "yosh o‘zgaruvchisiga 12 yozing",
      checker: {
        starter_code: "# yosh = ",
        tests: [{ name: "yosh 12 ga teng", code: "assert yosh == 12" }],
        hints: [
          "Qiymatni o‘zgaruvchiga yozish uchun = belgisidan foydalaning.",
        ],
      },
    },
    {
      id: "step-2",
      order_no: 1,
      instruction: "yosh ni ekranga chiqaring",
      checker: {
        starter_code: "yosh = 12\n# print(...)",
        tests: [{ name: "12 chiqadi", code: "assert yosh == 12" }],
      },
    },
  ],
};

if (typeof window !== "undefined") {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input.toString();
    if (url.includes("/labs/git-basics")) {
      return new Response(
        JSON.stringify({
          id: "lab-2",
          slug: "git-basics",
          title: "Git asoslari",
          difficulty: "beginner",
          runner_kind: "terminal",
          steps: [
            {
              id: "gstep-1",
              order_no: 0,
              instruction: "Git repo oching va holatni ko‘ring",
              checker: {
                files: "readme.txt = Boshlang",
                expected_commands: ["git init", "git status"],
                hints: ["Birinchi buyruq: git init"],
              },
            },
          ],
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      );
    }
    if (url.includes("/labs/py-basics")) {
      return new Response(JSON.stringify(LAB), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    }
    if (url.includes("/check")) {
      return new Response(
        JSON.stringify({
          id: "submission-1",
          lab_id: "lab-1",
          step_id: "step-1",
          status: "passed",
          passed: true,
          duration_ms: null,
        }),
        { status: 201, headers: { "Content-Type": "application/json" } },
      );
    }
    return originalFetch(input, init);
  };
}

const meta: Meta<typeof LabView> = {
  title: "UI/LabView",
  component: LabView,
  tags: ["autodocs"],
  decorators: [
    (Story) => (
      <QueryProvider>
        <NextIntlClientProvider locale="uz" messages={uzMessages}>
          <div style={{ maxWidth: 720 }}>
            <Story />
          </div>
        </NextIntlClientProvider>
      </QueryProvider>
    ),
  ],
  args: {
    trackSlug: "ai-basics",
    moduleSlug: "intro",
    labSlug: "py-basics",
  },
};

export default meta;
type Story = StoryObj<typeof LabView>;

export const Default: Story = {};

export const TerminalGit: Story = {
  args: { labSlug: "git-basics" },
};
