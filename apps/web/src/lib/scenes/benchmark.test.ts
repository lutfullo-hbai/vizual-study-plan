import { describe, expect, it } from "vitest";
import type { SceneDocument } from "./types";
import { parseScene } from "./validate";
import { actorStatesAtStep } from "./player";
import { graphLayout } from "./graph";

const scene: SceneDocument = {
  id: "bench-scene",
  actors: [
    { id: "in-1", type: "graph", label: "X1" },
    { id: "in-2", type: "graph", label: "X2" },
    { id: "h-1", type: "graph", label: "H1", parent: "in-1" },
    { id: "h-2", type: "graph", label: "H2", parent: "in-2" },
    { id: "out", type: "graph", label: "Natija", parent: "h-1" },
  ],
  steps: [
    { caption: "Birinchi.", do: [{ type: "show", actor: "in-1" }] },
    { caption: "Ikkinchi.", do: [{ type: "show", actor: "in-2" }] },
    { caption: "Yashirin.", do: [{ type: "show", actor: "h-1" }] },
    { caption: "Yashirin.", do: [{ type: "show", actor: "h-2" }] },
    { caption: "Chiqish.", do: [{ type: "show", actor: "out" }] },
    {
      caption: "Tayyor.",
      do: [{ type: "set", actor: "out", value: "Tayyor" }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "Nima chiqadi?",
      options: ["Tayyor", "Bo‘sh"],
    },
  ],
};

function bench(label: string, iterations: number, run: () => void): number {
  const start = performance.now();
  for (let index = 0; index < iterations; index += 1) {
    run();
  }
  const elapsed = performance.now() - start;
  if (process.env.SCENE_BENCH === "1") {
    console.log(
      `${label}: ${iterations} iterations in ${elapsed.toFixed(1)}ms`,
    );
  }
  return elapsed;
}

describe("scene performance budget", () => {
  it("parses, folds steps and lays out well within budget", () => {
    const parseMs = bench("parseScene", 200, () => parseScene(scene));
    const foldMs = bench("actorStatesAtStep", 200, () =>
      actorStatesAtStep(scene, scene.steps.length - 1),
    );
    const layoutMs = bench("graphLayout", 200, () =>
      graphLayout(scene.actors, scene.edges),
    );

    expect(parseMs).toBeLessThan(2000);
    expect(foldMs).toBeLessThan(2000);
    expect(layoutMs).toBeLessThan(2000);
  });
});
