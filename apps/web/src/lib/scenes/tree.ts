import type { SceneActor } from "./types";

/** Depth of each actor in its parent chain (roots are 0). Cycles resolve to 0. */
export function treeDepths(actors: readonly SceneActor[]): Map<string, number> {
  const byId = new Map(actors.map((actor) => [actor.id, actor]));
  const depths = new Map<string, number>();

  function depthOf(actor: SceneActor, visiting: Set<string>): number {
    const cached = depths.get(actor.id);
    if (cached !== undefined) {
      return cached;
    }
    if (visiting.has(actor.id)) {
      return 0;
    }
    visiting.add(actor.id);
    const parent = actor.parent ? byId.get(actor.parent) : undefined;
    const depth = parent ? depthOf(parent, visiting) + 1 : 0;
    visiting.delete(actor.id);
    depths.set(actor.id, depth);
    return depth;
  }

  for (const actor of actors) {
    depthOf(actor, new Set());
  }
  return depths;
}
