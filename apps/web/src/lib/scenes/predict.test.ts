import { describe, expect, it } from "vitest";
import type { SceneDocument } from "./types";
import { predictPrompt } from "./predict";

function sceneWithValues(values: number[]): SceneDocument {
  return {
    id: "variable-scene",
    actors: [{ id: "quti", type: "box", label: "Quti" }],
    steps: values.map((value) => ({
      caption: `Qiymat ${value}.`,
      do: [{ type: "set" as const, actor: "quti", value }],
    })),
    controls: [{ type: "predict", question: "Qanday qiymat qoladi?" }],
  };
}

describe("predictPrompt", () => {
  it("uses authored options and answer", () => {
    const prompt = predictPrompt(sceneWithValues([5]), {
      type: "predict",
      question: "Qanday qiymat qoladi?",
      options: ["42", "5"],
      answer: "5",
    });

    expect(prompt).toEqual({
      question: "Qanday qiymat qoladi?",
      options: ["42", "5"],
      answer: "5",
    });
  });

  it("derives choices from set values with the last one correct", () => {
    const prompt = predictPrompt(sceneWithValues([1, 7]), {
      type: "predict",
      question: "Qanday qiymat qoladi?",
    });

    expect(prompt.answer).toBe("7");
    expect(prompt.options).toEqual(["7", "1"]);
  });

  it("adds a numeric distractor when only one value is set", () => {
    const prompt = predictPrompt(sceneWithValues([5]), {
      type: "predict",
      question: "Qanday qiymat qoladi?",
    });

    expect(prompt.options).toEqual(["5", "6"]);
    expect(prompt.answer).toBe("5");
  });
});
