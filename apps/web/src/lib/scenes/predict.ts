import type { SceneControl, SceneDocument, SceneValue } from "./types";

export type PredictControl = Extract<SceneControl, { type: "predict" }>;

export interface PredictPrompt {
  question: string;
  options: string[];
  answer: string;
}

export function formatSceneValue(value: SceneValue | undefined): string | null {
  if (value === undefined) {
    return null;
  }
  if (value === null) {
    return "∅";
  }
  return String(value);
}

function distractorFor(answer: string): string {
  if (/^-?\d+(?:\.\d+)?$/.test(answer)) {
    return String(Number(answer) + 1);
  }
  return answer === "∅" ? "0" : "∅";
}

/**
 * Resolves the choices for a predict control. Authored options win; otherwise
 * choices are derived from the values the scene sets (correct = last set value).
 */
export function predictPrompt(
  scene: SceneDocument,
  control: PredictControl,
): PredictPrompt {
  const setValues: string[] = [];
  for (const step of scene.steps) {
    for (const action of step.do) {
      if (action.type === "set") {
        const formatted = formatSceneValue(action.value);
        if (formatted !== null && !setValues.includes(formatted)) {
          setValues.push(formatted);
        }
      }
    }
  }

  const answer = control.answer ?? setValues[setValues.length - 1] ?? "";
  if (control.options) {
    return { question: control.question, options: control.options, answer };
  }

  const options = [answer, ...setValues.filter((value) => value !== answer)];
  if (options.length < 2) {
    options.push(distractorFor(answer));
  }
  return { question: control.question, options, answer };
}
