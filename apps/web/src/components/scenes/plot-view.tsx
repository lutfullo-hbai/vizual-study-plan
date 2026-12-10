"use client";

import type { SceneDocument } from "@/lib/scenes/types";
import {
  PLOT_DOMAIN_X,
  PLOT_HEIGHT,
  PLOT_WIDTH,
  parabolaPoints,
  plotPoint,
  toPlotSvgX,
  toPlotSvgY,
} from "@/lib/scenes/plot";
import { sliderControls, type SliderValues } from "@/lib/scenes/controls";
import { formatSceneValue } from "@/lib/scenes/predict";
import type { ActorStates } from "@/lib/scenes/player";

function numericValue(value: unknown): number | null {
  if (typeof value === "number" && Number.isFinite(value)) {
    return value;
  }
  if (typeof value === "string" && value.trim() !== "") {
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : null;
  }
  return null;
}

export function PlotView({
  scene,
  states,
  sliderValues,
  hideValue = false,
}: {
  scene: SceneDocument;
  states: ActorStates;
  sliderValues: SliderValues;
  hideValue?: boolean;
}) {
  const visiblePlotActors = scene.actors.filter(
    (actor) => actor.type === "plot" && states[actor.id]?.visible,
  );
  if (visiblePlotActors.length === 0) {
    return null;
  }

  const [firstSlider] = sliderControls(scene);
  const minimumX = firstSlider
    ? (sliderValues[firstSlider.label] ?? firstSlider.min)
    : 0;
  const path = parabolaPoints(minimumX)
    .map((point) => `${point.svgX.toFixed(1)},${point.svgY.toFixed(1)}`)
    .join(" ");
  const axisY = toPlotSvgY(0);

  return (
    <svg
      className="scene-plot"
      viewBox={`0 0 ${PLOT_WIDTH} ${PLOT_HEIGHT}`}
      role="img"
      aria-label={scene.id}
      preserveAspectRatio="xMidYMid meet"
    >
      <title>{scene.id}</title>
      <line
        className="plot-axis"
        x1={toPlotSvgX(PLOT_DOMAIN_X[0])}
        y1={axisY}
        x2={toPlotSvgX(PLOT_DOMAIN_X[1])}
        y2={axisY}
      />
      <line
        className="plot-axis"
        x1={toPlotSvgX(0)}
        y1={toPlotSvgY(25)}
        x2={toPlotSvgX(0)}
        y2={axisY}
      />
      {[-5, 0, 5].map((tick) => (
        <text
          key={tick}
          className="plot-tick"
          x={toPlotSvgX(tick)}
          y={axisY + 18}
          textAnchor="middle"
        >
          {tick}
        </text>
      ))}
      <polyline className="plot-curve" points={path} fill="none" />
      {visiblePlotActors.map((actor) => {
        const raw = states[actor.id]?.value;
        const x = numericValue(raw) ?? minimumX;
        const point = plotPoint(minimumX, x);
        const display = hideValue ? null : formatSceneValue(raw);
        return (
          <g key={actor.id}>
            <circle
              className="plot-point"
              cx={point.svgX}
              cy={point.svgY}
              r={7}
            />
            <text
              className="plot-label"
              x={point.svgX}
              y={Math.max(14, point.svgY - 14)}
              textAnchor="middle"
            >
              {display !== null ? `${actor.label}: ${display}` : actor.label}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
