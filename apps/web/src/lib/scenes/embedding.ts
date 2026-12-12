import type { SceneValue } from "./types";

export interface EmbeddingPoint {
  x: number;
  y: number;
}

/** Embedding coordinates are encoded in set values as "x,y" strings. */
export function parseEmbeddingPoint(
  value: SceneValue | undefined,
): EmbeddingPoint | null {
  if (typeof value !== "string") {
    return null;
  }
  const parts = value.split(",").map((part) => Number(part.trim()));
  if (parts.length !== 2 || parts.some((part) => !Number.isFinite(part))) {
    return null;
  }
  return { x: parts[0], y: parts[1] };
}

export function embeddingToSvg(
  point: EmbeddingPoint,
  width: number,
  height: number,
) {
  const clamp = (axis: number) => Math.min(1, Math.max(-1, axis));
  return {
    svgX: ((clamp(point.x) + 1) / 2) * width,
    svgY: ((1 - clamp(point.y)) / 2) * height,
  };
}
