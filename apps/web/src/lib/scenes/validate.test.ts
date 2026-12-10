import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { parseScene, SceneValidationError, validateScene } from "./validate";
import type { SceneDocument } from "./types";

function validScene(): SceneDocument {
  return {
    id: "variable-scene",
    actors: [{ id: "quti", type: "box", label: "Quti" }],
    steps: [
      { caption: "Bo‘sh quti turadi.", do: [{ type: "show", actor: "quti" }] },
      {
        caption: "Qutiga 5 soni tushadi.",
        do: [{ type: "set", actor: "quti", value: 5 }],
      },
      { caption: "Quti eslab qoladi.", do: [{ type: "keep", actor: "quti" }] },
    ],
    controls: [
      { type: "predict", question: "Qutida qanday qiymat qoladi?" },
      { type: "slider", label: "Tezlik", min: 0, max: 10, step: 1, default: 5 },
    ],
  };
}

describe("validateScene", () => {
  it("accepts a valid v1 scene and parses it", () => {
    const scene = validScene();

    expect(validateScene(scene)).toEqual([]);
    expect(parseScene(scene)).toBe(scene);
  });

  it("accepts the committed Phase 0 sample scene", () => {
    const samplePath = resolve(
      process.cwd(),
      "../../content/ai-basics/dasturlash-asoslari/ozgaruvchi-nima/scene.json",
    );
    const sample: unknown = JSON.parse(readFileSync(samplePath, "utf-8"));

    expect(validateScene(sample)).toEqual([]);
  });

  it("rejects a non-object document", () => {
    expect(validateScene("scene")).toEqual(["scene: must be an object"]);
  });

  it("rejects duplicate actor ids", () => {
    const scene = validScene();
    scene.actors.push({ id: "quti", type: "box", label: "Ikkinchi quti" });

    expect(validateScene(scene)).toContain(
      'actors[1].id: duplicate actor id "quti"',
    );
  });

  it("rejects unknown tree parents and parent cycles", () => {
    const unknownParent = validScene();
    unknownParent.actors = [
      { id: "root", type: "tree", label: "Ildiz" },
      { id: "leaf", type: "tree", label: "Barg", parent: "missing" },
    ];

    expect(validateScene(unknownParent)).toContain(
      'actors[1].parent: unknown actor "missing"',
    );

    const cyclic = validScene();
    cyclic.actors = [
      { id: "a", type: "tree", label: "A", parent: "b" },
      { id: "b", type: "tree", label: "B", parent: "a" },
    ];

    expect(validateScene(cyclic)).toContain(
      'actors: parent cycle detected at "a"',
    );
  });

  it("rejects unknown or duplicate edges", () => {
    const scene = validScene();
    scene.edges = [
      { from: "missing", to: "quti" },
      { from: "quti", to: "quti" },
      { from: "quti", to: "quti" },
    ];

    const issues = validateScene(scene);
    expect(issues).toContain('edges[0].from: unknown actor "missing"');
    expect(issues).toContain('edges[2]: duplicate edge "quti->quti"');
  });

  it("rejects actions referencing unknown actors", () => {
    const scene = validScene();
    scene.steps[0].do = [{ type: "show", actor: "missing" }];

    expect(validateScene(scene)).toContain(
      'steps[0].do[0].actor: unknown actor "missing"',
    );
    expect(() => parseScene(scene)).toThrow(SceneValidationError);
  });

  it("rejects unsupported action types and extra properties", () => {
    const scene = validScene() as unknown as Record<string, unknown>;
    scene.steps = [{ caption: "Quti.", do: [{ add: "quti" }] }];

    const issues = validateScene(scene);
    expect(issues).toContain("steps[0].do[0].type: unsupported action type");
  });

  it("rejects more than seven steps", () => {
    const scene = validScene();
    scene.steps = Array.from({ length: 8 }, () => ({
      caption: "Qadam.",
      do: [{ type: "show" as const, actor: "quti" }],
    }));

    expect(validateScene(scene)).toContain(
      "steps: at most 7 steps are allowed",
    );
  });

  it("requires a predict control with a question", () => {
    const scene = validScene();
    scene.controls = [{ type: "slider", label: "Tezlik", min: 0, max: 10 }];

    expect(validateScene(scene)).toContain(
      "controls: at least one predict control is required",
    );
  });

  it("rejects predict answers that are not among the options", () => {
    const scene = validScene();
    scene.controls = [
      {
        type: "predict",
        question: "Nima bo‘ladi?",
        options: ["5", "42"],
        answer: "7",
      },
    ];

    expect(validateScene(scene)).toContain(
      "controls[0].answer: must be one of the options",
    );
  });

  it("rejects invalid slider ranges", () => {
    const scene = validScene();
    scene.controls = [
      { type: "predict", question: "Nima bo‘ladi?" },
      { type: "slider", label: "Tezlik", min: 10, max: 10, default: 99 },
    ];

    const issues = validateScene(scene);
    expect(issues).toContain("controls[1]: min must be less than max");
    expect(issues).toContain(
      "controls[1].default: must be between min and max",
    );
  });
});
