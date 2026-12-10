"use client";

import type { SceneDocument } from "@/lib/scenes/types";
import { graphLayout } from "@/lib/scenes/graph";
import { formatSceneValue } from "@/lib/scenes/predict";
import type { ActorStates } from "@/lib/scenes/player";

export function GraphView({
  scene,
  states,
  hideValue = false,
}: {
  scene: SceneDocument;
  states: ActorStates;
  hideValue?: boolean;
}) {
  const visibleGraphActors = scene.actors.filter(
    (actor) => actor.type === "graph" && states[actor.id]?.visible,
  );
  if (visibleGraphActors.length === 0) {
    return null;
  }

  const layout = graphLayout(visibleGraphActors, scene.edges);
  const nodeById = new Map(layout.nodes.map((node) => [node.actor.id, node]));

  return (
    <svg
      className="scene-graph"
      viewBox={`0 0 ${layout.width} ${layout.height}`}
      role="img"
      aria-label={scene.id}
      preserveAspectRatio="xMidYMid meet"
    >
      <title>{scene.id}</title>
      {layout.edges.map((edge) => {
        const from = nodeById.get(edge.from);
        const to = nodeById.get(edge.to);
        if (!from || !to) {
          return null;
        }
        return (
          <line
            key={`${edge.from}->${edge.to}`}
            x1={from.x}
            y1={from.y}
            x2={to.x}
            y2={to.y}
          />
        );
      })}
      {layout.nodes.map((node) => {
        const value = hideValue
          ? null
          : formatSceneValue(states[node.actor.id]?.value);
        return (
          <g key={node.actor.id}>
            <circle cx={node.x} cy={node.y} r={20} />
            <text
              className="scene-graph-label"
              x={node.x}
              y={node.y + 36}
              textAnchor="middle"
            >
              {node.actor.label}
            </text>
            {value !== null ? (
              <text
                className="scene-graph-value"
                x={node.x}
                y={node.y + 53}
                textAnchor="middle"
              >
                {value}
              </text>
            ) : null}
          </g>
        );
      })}
    </svg>
  );
}
