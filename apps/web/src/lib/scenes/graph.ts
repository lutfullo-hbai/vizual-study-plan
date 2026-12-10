import type { SceneActor, SceneEdge } from "./types";
import { treeDepths } from "./tree";

export interface GraphNode {
  actor: SceneActor;
  layer: number;
  indexInLayer: number;
  x: number;
  y: number;
}

export interface GraphLayout {
  nodes: GraphNode[];
  edges: SceneEdge[];
  width: number;
  height: number;
}

export const GRAPH_WIDTH = 600;
export const GRAPH_HEIGHT = 240;

const MARGIN_X = 60;
const MARGIN_Y = 36;

function sceneEdges(
  actors: readonly SceneActor[],
  edges?: SceneEdge[],
): SceneEdge[] {
  if (edges) {
    return edges;
  }
  const derived: SceneEdge[] = [];
  for (const actor of actors) {
    if (actor.parent) {
      derived.push({ from: actor.parent, to: actor.id });
    }
  }
  return derived;
}

/**
 * Deterministic layered layout for graph actors: layers come from parent
 * chains, relaxed along edges (longest path), so neural-network layers map
 * to columns left-to-right.
 */
export function graphLayout(
  actors: readonly SceneActor[],
  edges?: SceneEdge[],
): GraphLayout {
  const graphEdges = sceneEdges(actors, edges).filter(
    (edge) =>
      actors.some((actor) => actor.id === edge.from) &&
      actors.some((actor) => actor.id === edge.to),
  );

  const layers = new Map<string, number>(treeDepths(actors));
  for (const actor of actors) {
    if (!layers.has(actor.id)) {
      layers.set(actor.id, 0);
    }
  }
  for (let round = 0; round < actors.length; round += 1) {
    for (const edge of graphEdges) {
      const next = (layers.get(edge.from) ?? 0) + 1;
      if (next > (layers.get(edge.to) ?? 0)) {
        layers.set(edge.to, next);
      }
    }
  }

  const layerCount = Math.max(1, ...layers.values());
  const byLayer = new Map<number, SceneActor[]>();
  for (const actor of actors) {
    const layer = layers.get(actor.id) ?? 0;
    const bucket = byLayer.get(layer) ?? [];
    bucket.push(actor);
    byLayer.set(layer, bucket);
  }

  const nodes: GraphNode[] = [];
  for (const actor of actors) {
    const layer = layers.get(actor.id) ?? 0;
    const bucket = byLayer.get(layer) ?? [actor];
    const indexInLayer = bucket.indexOf(actor);
    const x =
      layerCount === 1
        ? GRAPH_WIDTH / 2
        : MARGIN_X + (layer * (GRAPH_WIDTH - 2 * MARGIN_X)) / (layerCount - 1);
    const y =
      bucket.length === 1
        ? GRAPH_HEIGHT / 2
        : MARGIN_Y +
          (indexInLayer * (GRAPH_HEIGHT - 2 * MARGIN_Y)) / (bucket.length - 1);
    nodes.push({ actor, layer, indexInLayer, x, y });
  }

  return { nodes, edges: graphEdges, width: GRAPH_WIDTH, height: GRAPH_HEIGHT };
}
