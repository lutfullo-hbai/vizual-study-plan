import type { SceneAction, SceneDocument, SceneValue } from "./types";

export interface ActorState {
  visible: boolean;
  value: SceneValue | undefined;
}

export type ActorStates = Record<string, ActorState>;

export type PlaybackStatus = "paused" | "playing" | "ended";

export interface PlaybackState {
  stepIndex: number;
  status: PlaybackStatus;
  actors: ActorStates;
}

export type PlaybackAction =
  | { type: "next" }
  | { type: "prev" }
  | { type: "restart" }
  | { type: "play" }
  | { type: "pause" }
  | { type: "tick" };

export function initialActorStates(scene: SceneDocument): ActorStates {
  const states: ActorStates = {};
  for (const actor of scene.actors) {
    states[actor.id] = { visible: false, value: undefined };
  }
  return states;
}

export function applyAction(
  actors: ActorStates,
  action: SceneAction,
): ActorStates {
  const current = actors[action.actor];
  if (!current) {
    return actors;
  }
  let next: ActorState = current;
  switch (action.type) {
    case "show":
      next = { ...current, visible: true };
      break;
    case "hide":
      next = { ...current, visible: false };
      break;
    case "set":
      next = { ...current, value: action.value };
      break;
    case "keep":
      next = current;
      break;
  }
  if (next === current) {
    return actors;
  }
  return { ...actors, [action.actor]: next };
}

/** Actor states after applying every step up to and including `stepIndex`. */
export function actorStatesAtStep(
  scene: SceneDocument,
  stepIndex: number,
): ActorStates {
  let actors = initialActorStates(scene);
  const last = Math.min(Math.max(stepIndex, 0), scene.steps.length - 1);
  for (let index = 0; index <= last; index += 1) {
    for (const action of scene.steps[index].do) {
      actors = applyAction(actors, action);
    }
  }
  return actors;
}

export function createPlaybackState(scene: SceneDocument): PlaybackState {
  return {
    stepIndex: 0,
    status: "paused",
    actors: actorStatesAtStep(scene, 0),
  };
}

function atStep(
  scene: SceneDocument,
  stepIndex: number,
  status: PlaybackStatus,
): PlaybackState {
  return { stepIndex, status, actors: actorStatesAtStep(scene, stepIndex) };
}

function advance(
  scene: SceneDocument,
  state: PlaybackState,
  status: PlaybackStatus,
): PlaybackState {
  if (state.stepIndex >= scene.steps.length - 1) {
    return { ...state, status: "ended" };
  }
  return atStep(scene, state.stepIndex + 1, status);
}

export function playbackReducer(
  scene: SceneDocument,
  state: PlaybackState,
  action: PlaybackAction,
): PlaybackState {
  switch (action.type) {
    case "next":
      return state.status === "ended"
        ? state
        : advance(scene, state, state.status);
    case "tick":
      return state.status === "playing"
        ? advance(scene, state, "playing")
        : state;
    case "prev": {
      if (state.stepIndex === 0) {
        return state.status === "ended" ? atStep(scene, 0, "paused") : state;
      }
      return atStep(scene, state.stepIndex - 1, "paused");
    }
    case "restart":
      return atStep(scene, 0, "paused");
    case "play":
      return state.status === "ended"
        ? atStep(scene, 0, "playing")
        : { ...state, status: "playing" };
    case "pause":
      return state.status === "playing"
        ? { ...state, status: "paused" }
        : state;
  }
}

/** Convenience factory for useReducer: `useReducer(makePlaybackReducer(scene), ...)`. */
export function makePlaybackReducer(scene: SceneDocument) {
  return (state: PlaybackState, action: PlaybackAction) =>
    playbackReducer(scene, state, action);
}

/** Maps keyboard keys to playback actions (null = not a playback shortcut). */
export function stepKeyAction(key: string): PlaybackAction | null {
  switch (key) {
    case "ArrowRight":
      return { type: "next" };
    case "ArrowLeft":
      return { type: "prev" };
    case "Home":
      return { type: "restart" };
    default:
      return null;
  }
}
