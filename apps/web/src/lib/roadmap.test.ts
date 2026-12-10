import { describe, expect, it } from "vitest";
import { buildRoadmapTree, type RoadmapGraph } from "./roadmap";

function graph(): RoadmapGraph {
  return {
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
        title: "Birinchi",
        order_no: 0,
        estimated_minutes: 7,
      },
      {
        id: "lesson:ai-basics/intro/second",
        type: "lesson",
        slug: "second",
        title: "Ikkinchi",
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
}

describe("buildRoadmapTree", () => {
  it("nests tracks, modules and lessons in graph order", () => {
    const tree = buildRoadmapTree(graph());

    expect(tree).toHaveLength(1);
    expect(tree[0].slug).toBe("ai-basics");
    expect(tree[0].modules[0].lessons.map((lesson) => lesson.slug)).toEqual([
      "first",
      "second",
    ]);
  });

  it("resolves prerequisite titles onto lessons", () => {
    const tree = buildRoadmapTree(graph());

    expect(tree[0].modules[0].lessons[1].prerequisites).toEqual(["Birinchi"]);
    expect(tree[0].modules[0].lessons[0].prerequisites).toEqual([]);
  });
});
