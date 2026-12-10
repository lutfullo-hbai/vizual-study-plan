"use client";

import { useEffect, useReducer, useState } from "react";
import { useTranslations } from "next-intl";
import type { SceneActor, SceneDocument, SceneValue } from "@/lib/scenes/types";
import {
  createPlaybackState,
  makePlaybackReducer,
  type ActorState,
} from "@/lib/scenes/player";
import { Button } from "@/components/ui/button";

const DEFAULT_AUTO_ADVANCE_MS = 1800;

function formatValue(value: SceneValue | undefined): string | null {
  if (value === undefined) {
    return null;
  }
  if (value === null) {
    return "∅";
  }
  return String(value);
}

function ActorView({ actor, state }: { actor: SceneActor; state: ActorState }) {
  const value = formatValue(state.value);
  return (
    <div className="scene-actor" data-actor-type={actor.type}>
      <span className="scene-actor-label">{actor.label}</span>
      {value !== null ? (
        <span className="scene-actor-value">{value}</span>
      ) : null}
    </div>
  );
}

export function ScenePlayer({
  scene,
  autoAdvanceMs = DEFAULT_AUTO_ADVANCE_MS,
}: {
  scene: SceneDocument;
  autoAdvanceMs?: number;
}) {
  const t = useTranslations("Scene");
  const [state, dispatch] = useReducer(
    makePlaybackReducer(scene),
    scene,
    createPlaybackState,
  );
  const [reduceMotion, setReduceMotion] = useState(false);

  useEffect(() => {
    setReduceMotion(
      window.matchMedia("(prefers-reduced-motion: reduce)").matches,
    );
  }, []);

  useEffect(() => {
    if (state.status !== "playing" || reduceMotion) {
      return;
    }
    const timer = setInterval(() => dispatch({ type: "tick" }), autoAdvanceMs);
    return () => clearInterval(timer);
  }, [state.status, reduceMotion, autoAdvanceMs]);

  const step = scene.steps[state.stepIndex];
  const playing = state.status === "playing";

  return (
    <section className="scene-player" aria-label={scene.id}>
      <div className="scene-stage">
        {scene.actors
          .filter((actor) => state.actors[actor.id]?.visible)
          .map((actor) => (
            <ActorView
              key={actor.id}
              actor={actor}
              state={state.actors[actor.id]}
            />
          ))}
      </div>
      <p className="scene-caption" aria-live="polite">
        {step.caption}
      </p>
      <p className="scene-progress">
        {t("step", { current: state.stepIndex + 1, total: scene.steps.length })}
      </p>
      <div className="scene-controls">
        <Button
          variant="secondary"
          onClick={() => dispatch({ type: "prev" })}
          disabled={state.stepIndex === 0}
        >
          {t("prev")}
        </Button>
        <Button
          variant="secondary"
          onClick={() => dispatch({ type: "restart" })}
          disabled={state.stepIndex === 0 && state.status !== "ended"}
        >
          {t("restart")}
        </Button>
        {playing ? (
          <Button
            variant="secondary"
            onClick={() => dispatch({ type: "pause" })}
          >
            {t("pause")}
          </Button>
        ) : (
          <Button
            variant="secondary"
            onClick={() => dispatch({ type: "play" })}
            disabled={reduceMotion}
          >
            {t("play")}
          </Button>
        )}
        <Button
          onClick={() => dispatch({ type: "next" })}
          disabled={state.status === "ended"}
        >
          {t("next")}
        </Button>
      </div>
    </section>
  );
}
