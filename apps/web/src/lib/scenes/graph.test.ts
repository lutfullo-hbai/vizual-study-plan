import { describe, expect, it } from "vitest";
import type { SceneActor } from "./types";
import { graphLayout } from "./graph";

function node(id: string, parent?: string): SceneActor {
  return { id, type: "graph", label: id, parent };
}

describe("graphLayout", () => {
  it("places neural layers in columns and derives edges from parents", () => {
    const layout = graphLayout([
      node("in-1"),
      node("in-2"),
      node("hidden-1", "in-1"),
      node("hidden-2", "in-2"),
      node("out", "hidden-1"),
    ]);

    const byId = new Map(layout.nodes.map((entry) => [entry.actor.id, entry]));
    expect(byId.get("in-1")).toMatchObject({ layer: 0, indexInLayer: 0 });
    expect(byId.get("in-2")).toMatchObject({ layer: 0, indexInLayer: 1 });
    expect(byId.get("hidden-1")).toMatchObject({ layer: 1 });
    expect(byId.get("out")).toMatchObject({ layer: 2 });
    expect(byId.get("in-1")?.x).toBeLessThan(
      byId.get("hidden-1")?.x ?? Infinity,
    );
    expect(byId.get("hidden-1")?.x).toBeLessThan(
      byId.get("out")?.x ?? Infinity,
    );
    expect(layout.edges).toEqual([
      { from: "in-1", to: "hidden-1" },
      { from: "in-2", to: "hidden-2" },
      { from: "hidden-1", to: "out" },
    ]);
  });

  it("relaxes layers along explicit edges", () => {
    const layout = graphLayout(
      [node("a"), node("b"), node("c")],
      [
        { from: "a", to: "b" },
        { from: "a", to: "c" },
        { from: "b", to: "c" },
      ],
    );

    const layerOf = (id: string) =>
      layout.nodes.find((entry) => entry.actor.id === id)?.layer;
    expect(layerOf("a")).toBe(0);
    expect(layerOf("b")).toBe(1);
    expect(layerOf("c")).toBe(2);
  });

  it("centers a single node", () => {
    const layout = graphLayout([node("only")]);

    expect(layout.nodes[0]).toMatchObject({ layer: 0, x: 300, y: 120 });
  });
});
