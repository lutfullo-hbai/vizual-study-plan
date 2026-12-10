export const SCENE_SCHEMA_VERSION = 1 as const;
export const MAX_SCENE_STEPS = 7;

export type SceneValue = string | number | boolean | null;

export interface SceneActor {
  id: string;
  type: string;
  label: string;
  /** Parent actor id for tree-shaped scenes (e.g. Git commit trees). */
  parent?: string;
}

export type SceneAction =
  | { type: "show"; actor: string }
  | { type: "hide"; actor: string }
  | { type: "set"; actor: string; value: SceneValue }
  | { type: "keep"; actor: string };

export interface SceneStep {
  caption: string;
  do: SceneAction[];
}

export type SceneControl =
  | { type: "predict"; question: string; options?: string[]; answer?: string }
  | {
      type: "slider";
      label: string;
      min: number;
      max: number;
      step?: number;
      default?: number;
      unit?: string;
    };

export interface SceneEdge {
  from: string;
  to: string;
}

export interface SceneDocument {
  id: string;
  actors: SceneActor[];
  steps: SceneStep[];
  controls: SceneControl[];
  edges?: SceneEdge[];
}
