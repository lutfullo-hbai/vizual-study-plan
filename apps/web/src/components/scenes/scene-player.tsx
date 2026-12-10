"use client";

import {
  Fragment,
  Suspense,
  lazy,
  useEffect,
  useReducer,
  useState,
  type KeyboardEvent,
} from "react";
import { useTranslations } from "next-intl";
import type { SceneActor, SceneDocument } from "@/lib/scenes/types";
import { formatSceneValue, predictPrompt } from "@/lib/scenes/predict";
import {
  initialSliderValues,
  sliderControls,
  type SliderControl,
  type SliderValues,
} from "@/lib/scenes/controls";
import { SliderControlView } from "./slider-control";
import { GraphView } from "./graph-view";
import { PlotView } from "./plot-view";
import { CodeView } from "./code-view";
import { TableView } from "./table-view";
import { EmbeddingView } from "./embedding-view";

// xterm is heavy: load the terminal view as its own chunk only when a
// scene actually contains a terminal actor.
const TerminalView = lazy(() =>
  import("./terminal-view").then((module) => ({
    default: module.TerminalView,
  })),
);
import { treeDepths } from "@/lib/scenes/tree";
import {
  createPlaybackState,
  makePlaybackReducer,
  stepKeyAction,
  type ActorState,
} from "@/lib/scenes/player";
import { Button } from "@/components/ui/button";

const DEFAULT_AUTO_ADVANCE_MS = 1800;

function ActorView({
  actor,
  state,
  hideValue = false,
  flowIndex,
  treeDepth,
}: {
  actor: SceneActor;
  state: ActorState;
  hideValue?: boolean;
  flowIndex?: number;
  treeDepth?: number;
}) {
  const value = hideValue ? null : formatSceneValue(state.value);
  const isFlow = actor.type === "flow";
  const isTree = actor.type === "tree";
  const isMemory = actor.type === "memory";
  return (
    <div
      className={`scene-actor${isFlow ? " flow-node" : ""}${isTree ? " tree-node" : ""}${isMemory ? " memory-cell" : ""}`}
      data-actor-type={actor.type}
      style={isTree && treeDepth ? { marginLeft: treeDepth * 28 } : undefined}
    >
      {isFlow && flowIndex !== undefined ? (
        <span className="flow-step">{flowIndex + 1}</span>
      ) : null}
      <span className={`scene-actor-label${isMemory ? " memory-name" : ""}`}>
        {actor.label}
      </span>
      {value !== null ? (
        <span className="scene-actor-value">{value}</span>
      ) : null}
    </div>
  );
}

export function ScenePlayer({
  scene,
  autoAdvanceMs = DEFAULT_AUTO_ADVANCE_MS,
  onSliderChange,
}: {
  scene: SceneDocument;
  autoAdvanceMs?: number;
  onSliderChange?: (control: SliderControl, value: number) => void;
}) {
  const t = useTranslations("Scene");
  const [state, dispatch] = useReducer(
    makePlaybackReducer(scene),
    scene,
    createPlaybackState,
  );
  const [reduceMotion, setReduceMotion] = useState(false);
  const [prediction, setPrediction] = useState<string | null>(null);
  const [sliderValues, setSliderValues] = useState<SliderValues>(() =>
    initialSliderValues(scene),
  );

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
  const sliders = sliderControls(scene);

  function handleSliderChange(control: SliderControl, value: number) {
    setSliderValues((current) => ({ ...current, [control.label]: value }));
    onSliderChange?.(control, value);
  }

  function onKeyDown(event: KeyboardEvent<HTMLElement>) {
    const target = event.target as HTMLElement;
    if (["INPUT", "TEXTAREA", "SELECT", "BUTTON"].includes(target.tagName)) {
      return;
    }
    const action = stepKeyAction(event.key);
    if (action) {
      event.preventDefault();
      dispatch(action);
    }
  }

  const visibleActors = scene.actors.filter(
    (actor) => state.actors[actor.id]?.visible,
  );
  const flowIndexById = new Map(
    visibleActors
      .filter((actor) => actor.type === "flow")
      .map((actor, index) => [actor.id, index]),
  );
  const isFlow = flowIndexById.size > 0;
  const depths = treeDepths(scene.actors);
  const nonGraphActors = visibleActors.filter(
    (actor) =>
      actor.type !== "graph" &&
      actor.type !== "plot" &&
      actor.type !== "code" &&
      actor.type !== "table" &&
      actor.type !== "embedding" &&
      actor.type !== "terminal",
  );
  const isTreeLayout =
    visibleActors.length > 0 &&
    visibleActors.every((actor) => actor.type === "tree");

  return (
    <section
      className="scene-player"
      aria-label={scene.id}
      tabIndex={0}
      onKeyDown={onKeyDown}
    >
      <div
        className={`scene-stage${isFlow ? " flow" : ""}${isTreeLayout ? " tree" : ""}`}
      >
        <GraphView
          scene={scene}
          states={state.actors}
          hideValue={predictPending}
        />
        <PlotView
          scene={scene}
          states={state.actors}
          sliderValues={sliderValues}
          hideValue={predictPending}
        />
        <CodeView
          scene={scene}
          states={state.actors}
          hideValue={predictPending}
        />
        <TableView
          scene={scene}
          states={state.actors}
          hideValue={predictPending}
        />
        <EmbeddingView
          scene={scene}
          states={state.actors}
          hideValue={predictPending}
        />
        <Suspense
          fallback={<div className="scene-terminal" aria-hidden="true" />}
        >
          <TerminalView scene={scene} states={state.actors} />
        </Suspense>
        {nonGraphActors.map((actor, index) => (
          <Fragment key={actor.id}>
            <ActorView
              actor={actor}
              state={state.actors[actor.id]}
              hideValue={predictPending}
              flowIndex={flowIndexById.get(actor.id)}
              treeDepth={depths.get(actor.id) ?? 0}
            />
            {actor.type === "flow" && index < nonGraphActors.length - 1 ? (
              <span className="flow-arrow" aria-hidden="true">
                →
              </span>
            ) : null}
          </Fragment>
        ))}
      </div>
      <p className="scene-caption" aria-live="polite">
        {step.caption}
      </p>
      <p className="scene-progress">
        {t("step", { current: state.stepIndex + 1, total: scene.steps.length })}
      </p>
      {sliders.length > 0 ? (
        <div className="scene-sliders">
          {sliders.map((control) => (
            <SliderControlView
              key={control.label}
              control={control}
              value={sliderValues[control.label] ?? control.min}
              onChange={(value) => handleSliderChange(control, value)}
            />
          ))}
        </div>
      ) : null}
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
      <p className="scene-keyboard-hint">{t("keyboardHint")}</p>
      <details className="scene-text-alt">
        <summary>{t("textAlternative")}</summary>
        <ol>
          {scene.steps.map((sceneStep, index) => (
            <li key={index}>{sceneStep.caption}</li>
          ))}
        </ol>
      </details>
    </section>
  );
}
