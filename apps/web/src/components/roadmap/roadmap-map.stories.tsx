import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { QueryProvider } from "../providers/query-provider";
import { RoadmapMap } from "./roadmap-map";
import uzMessages from "../../messages/uz.json";

const GRAPH = {
  nodes: [
    {
      id: "track:ai-basics",
      type: "track",
      slug: "ai-basics",
      title: "AI asoslari",
      order_no: 0,
      estimated_minutes: null,
    },
    {
      id: "module:ai-basics/intro",
      type: "module",
      slug: "intro",
      title: "Kirish",
      order_no: 0,
      estimated_minutes: 8,
    },
    {
      id: "lesson:ai-basics/intro/first",
      type: "lesson",
      slug: "first",
      title: "Birinchi dars",
      order_no: 0,
      estimated_minutes: 7,
    },
    {
      id: "lesson:ai-basics/intro/second",
      type: "lesson",
      slug: "second",
      title: "Ikkinchi dars",
      order_no: 1,
      estimated_minutes: 7,
    },
  ],
  edges: [
    {
      source: "track:ai-basics",
      target: "module:ai-basics/intro",
      type: "contains",
    },
    {
      source: "module:ai-basics/intro",
      target: "lesson:ai-basics/intro/first",
      type: "contains",
    },
    {
      source: "lesson:ai-basics/intro/first",
      target: "lesson:ai-basics/intro/second",
      type: "prerequisite",
    },
  ],
};

const PROGRESS = {
  completed_count: 1,
  total_count: 2,
  percent: 50,
  lessons: [
    {
      track_slug: "ai-basics",
      module_slug: "intro",
      lesson_slug: "first",
      status: "completed",
      time_spent_s: 300,
      started_at: null,
      completed_at: null,
    },
    {
      track_slug: "ai-basics",
      module_slug: "intro",
      lesson_slug: "second",
      status: "in_progress",
      time_spent_s: 60,
      started_at: null,
      completed_at: null,
    },
  ],
};

if (typeof window !== "undefined") {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input.toString();
    if (url.includes("/roadmap")) {
      return new Response(JSON.stringify(GRAPH), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    }
    if (url.includes("/users/me/progress")) {
      return new Response(JSON.stringify(PROGRESS), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    }
    return originalFetch(input, init);
  };
}

const meta: Meta<typeof RoadmapMap> = {
  title: "UI/RoadmapMap",
  component: RoadmapMap,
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
type Story = StoryObj<typeof RoadmapMap>;

export const Default: Story = {};
