import type { components } from "./api/schema";

export type RoadmapGraph = components["schemas"]["RoadmapOut"];
export type RoadmapNode = components["schemas"]["RoadmapNodeOut"];

export interface RoadmapLesson {
  slug: string;
  title: string;
  nodeId: string;
  prerequisites: string[];
}

export interface RoadmapModule {
  slug: string;
  title: string;
  lessons: RoadmapLesson[];
}

export interface RoadmapTrack {
  slug: string;
  title: string;
  modules: RoadmapModule[];
}

function parseSegments(id: string, prefix: string): string[] | null {
  if (!id.startsWith(`${prefix}:`)) {
    return null;
  }
  return id.slice(prefix.length + 1).split("/");
}

/** Builds the track → module → lesson tree from a flat roadmap graph. */
export function buildRoadmapTree(graph: RoadmapGraph): RoadmapTrack[] {
  const titleByNodeId = new Map(
    graph.nodes.map((node) => [node.id, node.title]),
  );
  const prerequisitesByLesson = new Map<string, string[]>();
  for (const edge of graph.edges) {
    if (edge.type !== "prerequisite") {
      continue;
    }
    const titles = prerequisitesByLesson.get(edge.target) ?? [];
    const sourceTitle = titleByNodeId.get(edge.source);
    if (sourceTitle) {
      titles.push(sourceTitle);
    }
    prerequisitesByLesson.set(edge.target, titles);
  }

  const tracks = new Map<string, RoadmapTrack>();
  for (const node of graph.nodes) {
    if (node.type === "track") {
      tracks.set(node.slug, {
        slug: node.slug,
        title: node.title,
        modules: [],
      });
    }
  }
  for (const node of graph.nodes) {
    if (node.type !== "module") {
      continue;
    }
    const segments = parseSegments(node.id, "module");
    const track = segments ? tracks.get(segments[0]) : undefined;
    if (track) {
      track.modules.push({ slug: node.slug, title: node.title, lessons: [] });
    }
  }
  for (const node of graph.nodes) {
    if (node.type !== "lesson") {
      continue;
    }
    const segments = parseSegments(node.id, "lesson");
    if (!segments) {
      continue;
    }
    const track = tracks.get(segments[0]);
    const moduleEntry = track?.modules.find(
      (candidate) => candidate.slug === segments[1],
    );
    moduleEntry?.lessons.push({
      slug: node.slug,
      title: node.title,
      nodeId: node.id,
      prerequisites: prerequisitesByLesson.get(node.id) ?? [],
    });
  }
  return [...tracks.values()];
}
