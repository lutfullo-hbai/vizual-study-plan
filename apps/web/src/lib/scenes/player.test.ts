import { describe, expect, it } from "vitest";
import type { SceneDocument } from "./types";
import {
  actorStatesAtStep,
  applyAction,
  createPlaybackState,
  initialActorStates,
  makePlaybackReducer,
  stepKeyAction,
} from "./player";

function scene(): SceneDocument {
  return {
    id: "variable-scene",
    actors: [{ id: "quti", type: "box", label: "Quti" }],
    steps: [
      { caption: "Bo‘sh quti turadi.", do: [{ type: "show", actor: "quti" }] },
      {
        caption: "Qutiga 5 tushadi.",
        do: [{ type: "set", actor: "quti", value: 5 }],
      },
      { caption: "Quti eslab qoladi.", do: [{ type: "keep", actor: "quti" }] },
      { caption: "Quti yashirinadi.", do: [{ type: "hide", actor: "quti" }] },
    ],
    controls: [{ type: "predict", question: "Qutida qanday qiymat qoladi?" }],
  };
}

describe("actor states", () => {
  it("starts hidden with no value", () => {
    expect(initialActorStates(scene())).toEqual({
      quti: { visible: false, value: undefined },
    });
  });

  it("applies actions immutably", () => {
    const initial = initialActorStates(scene());
    const shown = applyAction(initial, { type: "show", actor: "quti" });

    expect(shown.quti.visible).toBe(true);
    expect(initial.quti.visible).toBe(false);
    expect(applyAction(shown, { type: "keep", actor: "quti" })).toBe(shown);
    expect(applyAction(shown, { type: "show", actor: "missing" })).toBe(shown);
  });

  it("folds steps up to the requested index", () => {
    const doc = scene();

    expect(actorStatesAtStep(doc, 0)).toEqual({
      quti: { visible: true, value: undefined },
    });
    expect(actorStatesAtStep(doc, 2)).toEqual({
      quti: { visible: true, value: 5 },
    });
    expect(actorStatesAtStep(doc, 3)).toEqual({
      quti: { visible: false, value: 5 },
    });
    expect(actorStatesAtStep(doc, 99)).toEqual(actorStatesAtStep(doc, 3));
  });
});

describe("stepKeyAction", () => {
  it("maps arrow and home keys to playback actions", () => {
    expect(stepKeyAction("ArrowRight")).toEqual({ type: "next" });
    expect(stepKeyAction("ArrowLeft")).toEqual({ type: "prev" });
    expect(stepKeyAction("Home")).toEqual({ type: "restart" });
    expect(stepKeyAction("Enter")).toBeNull();
  });
});

describe("playback reducer", () => {
  it("starts paused at the first step with its action applied", () => {
    const state = createPlaybackState(scene());

    expect(state.stepIndex).toBe(0);
    expect(state.status).toBe("paused");
    expect(state.actors.quti.visible).toBe(true);
  });

  it("navigates next/prev and ends at the last step", () => {
    const reduce = makePlaybackReducer(scene());
    let state = createPlaybackState(scene());

    state = reduce(state, { type: "next" });
    expect(state.stepIndex).toBe(1);
    expect(state.actors.quti.value).toBe(5);

    state = reduce(state, { type: "prev" });
    expect(state.stepIndex).toBe(0);
    expect(state.actors.quti.value).toBeUndefined();

    state = reduce(state, { type: "prev" });
    expect(state.stepIndex).toBe(0);

    for (let i = 0; i < 4; i += 1) {
      state = reduce(state, { type: "next" });
    }
    expect(state.stepIndex).toBe(3);
    expect(state.status).toBe("ended");
    expect(reduce(state, { type: "next" })).toBe(state);
  });

  it("ticks only while playing and restarts from the end", () => {
    const reduce = makePlaybackReducer(scene());
    let state = createPlaybackState(scene());

    expect(reduce(state, { type: "tick" })).toBe(state);

    state = reduce(state, { type: "play" });
    state = reduce(state, { type: "tick" });
    expect(state).toMatchObject({ stepIndex: 1, status: "playing" });

    state = reduce(state, { type: "pause" });
    expect(state.status).toBe("paused");

    state = reduce(state, { type: "restart" });
    expect(state).toMatchObject({ stepIndex: 0, status: "paused" });
  });
});
