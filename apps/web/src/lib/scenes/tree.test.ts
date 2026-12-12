import { describe, expect, it } from "vitest";
import type { SceneActor } from "./types";
import { treeDepths } from "./tree";

function actor(id: string, parent?: string): SceneActor {
  return { id, type: "tree", label: id, parent };
}

describe("treeDepths", () => {
  it("computes depths through parent chains", () => {
    const depths = treeDepths([
      actor("root"),
      actor("branch-a", "root"),
      actor("branch-b", "root"),
      actor("leaf", "branch-a"),
    ]);

    expect(depths.get("root")).toBe(0);
    expect(depths.get("branch-a")).toBe(1);
    expect(depths.get("branch-b")).toBe(1);
    expect(depths.get("leaf")).toBe(2);
  });

  it("treats missing parents as roots and survives cycles", () => {
    const depths = treeDepths([
      actor("orphan", "missing"),
      actor("a", "b"),
      actor("b", "a"),
    ]);

    expect(depths.get("orphan")).toBe(0);
    expect(Number.isFinite(depths.get("a") ?? NaN)).toBe(true);
  });
});
