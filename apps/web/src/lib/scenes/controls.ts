import type { SceneControl, SceneDocument } from "./types";

export type SliderControl = Extract<SceneControl, { type: "slider" }>;

export type SliderValues = Record<string, number>;

export function sliderControls(scene: SceneDocument): SliderControl[] {
  return scene.controls.filter(
    (control): control is SliderControl => control.type === "slider",
  );
}

export function clampSliderValue(
  control: SliderControl,
  value: number,
): number {
  const step = control.step ?? 1;
  const snapped = control.min + Math.round((value - control.min) / step) * step;
  const rounded = Math.round(snapped * 1_000_000) / 1_000_000;
  return Math.min(control.max, Math.max(control.min, rounded));
}

export function initialSliderValues(scene: SceneDocument): SliderValues {
  const values: SliderValues = {};
  for (const control of sliderControls(scene)) {
    values[control.label] = clampSliderValue(
      control,
      control.default ?? control.min,
    );
  }
  return values;
}
