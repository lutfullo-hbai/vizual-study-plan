"use client";

import type { SceneDocument } from "@/lib/scenes/types";
import { embeddingToSvg, parseEmbeddingPoint } from "@/lib/scenes/embedding";
import type { ActorStates } from "@/lib/scenes/player";

const VIEW_WIDTH = 600;
const VIEW_HEIGHT = 300;

export function EmbeddingView({
  scene,
  states,
  hideValue = false,
}: {
  scene: SceneDocument;
  states: ActorStates;
  hideValue?: boolean;
}) {
  const visibleActors = scene.actors.filter(
    (actor) => actor.type === "embedding" && states[actor.id]?.visible,
  );
  if (visibleActors.length === 0) {
    return null;
  }

  return (
    <svg
      className="scene-embedding"
      viewBox={`0 0 ${VIEW_WIDTH} ${VIEW_HEIGHT}`}
      role="img"
      aria-label={scene.id}
      preserveAspectRatio="xMidYMid meet"
    >
      <title>{scene.id}</title>
      <line
        className="embedding-axis"
        x1={0}
        y1={VIEW_HEIGHT / 2}
        x2={VIEW_WIDTH}
        y2={VIEW_HEIGHT / 2}
      />
      <line
        className="embedding-axis"
        x1={VIEW_WIDTH / 2}
        y1={0}
        x2={VIEW_WIDTH / 2}
        y2={VIEW_HEIGHT}
      />
      {visibleActors.map((actor) => {
        const point = hideValue
          ? null
          : parseEmbeddingPoint(states[actor.id]?.value);
        if (!point) {
          return null;
        }
        const { svgX, svgY } = embeddingToSvg(point, VIEW_WIDTH, VIEW_HEIGHT);
        return (
          <g key={actor.id}>
            <circle className="embedding-point" cx={svgX} cy={svgY} r={6} />
            <text className="embedding-label" x={svgX + 12} y={svgY + 4}>
              {actor.label}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
