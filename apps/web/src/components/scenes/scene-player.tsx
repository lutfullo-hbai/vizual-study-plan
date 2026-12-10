"use client";

import { useEffect, useReducer, useState } from "react";
import { useTranslations } from "next-intl";
import type { SceneActor, SceneDocument } from "@/lib/scenes/types";
import { formatSceneValue, predictPrompt } from "@/lib/scenes/predict";
import {
  createPlaybackState,
  makePlaybackReducer,
  type ActorState,
} from "@/lib/scenes/player";
import { Button } from "@/components/ui/button";

const DEFAULT_AUTO_ADVANCE_MS = 1800;

function ActorView({
  actor,
  state,
  hideValue = false,
}: {
  actor: SceneActor;
  state: ActorState;
  hideValue?: boolean;
}) {
  const value = hideValue ? null : formatSceneValue(state.value);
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
  const [prediction, setPrediction] = useState<string | null>(null);

  const isLastStep = state.stepIndex === scene.steps.length - 1;

  useEffect(() => {
    if (!isLastStep) {
      setPrediction(null);
    }
  }, [isLastStep]);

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
  const predictControl = scene.controls.find(
    (control) => control.type === "predict",
  );
  const prompt = predictControl ? predictPrompt(scene, predictControl) : null;
  const predictPending = Boolean(prompt && isLastStep && prediction === null);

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
              hideValue={predictPending}
            />
          ))}
      </div>
      <p className="scene-caption" aria-live="polite">
        {step.caption}
      </p>
      <p className="scene-progress">
        {t("step", { current: state.stepIndex + 1, total: scene.steps.length })}
      </p>
      {prompt && isLastStep ? (
        <div
          className="scene-predict"
          role="group"
          aria-label={prompt.question}
        >
          <p className="scene-predict-question">{prompt.question}</p>
          {prediction === null ? (
            <div className="scene-options">
              {prompt.options.map((option) => (
                <Button
                  key={option}
                  variant="secondary"
                  onClick={() => setPrediction(option)}
                >
                  {option}
                </Button>
              ))}
            </div>
          ) : (
            <p className="scene-feedback" aria-live="polite">
              {prediction === prompt.answer
                ? t("correct")
                : t("incorrect", { answer: prompt.answer })}
            </p>
          )}
        </div>
      ) : null}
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
