import { describe, expect, it } from "vitest";
import type { SceneDocument } from "./types";
import {
  clampSliderValue,
  initialSliderValues,
  sliderControls,
} from "./controls";

const scene: SceneDocument = {
  id: "slider-scene",
  actors: [{ id: "quti", type: "box", label: "Quti" }],
  steps: [{ caption: "Tayyor.", do: [{ type: "show", actor: "quti" }] }],
  controls: [
    { type: "predict", question: "Nima bo‘ladi?" },
    {
      type: "slider",
      label: "Tezlik",
      min: 2,
      max: 10,
      step: 2,
      default: 5,
      unit: "x",
    },
    { type: "slider", label: "Bahor", min: 0, max: 1 },
  ],
};

describe("slider controls", () => {
  it("collects only slider controls", () => {
    expect(sliderControls(scene).map((control) => control.label)).toEqual([
      "Tezlik",
      "Bahor",
    ]);
  });

  it("clamps and snaps values to the step grid", () => {
    const [speed] = sliderControls(scene);

    expect(clampSliderValue(speed, 99)).toBe(10);
    expect(clampSliderValue(speed, -5)).toBe(2);
    expect(clampSliderValue(speed, 7)).toBe(8);
    expect(clampSliderValue(speed, 6.9)).toBe(6);
  });

  it("initializes values from defaults, snapped and clamped", () => {
    expect(initialSliderValues(scene)).toEqual({ Tezlik: 6, Bahor: 0 });
  });
});
