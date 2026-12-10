import { apiRequest } from "./client";
import type { RoadmapGraph } from "../roadmap";

export async function getRoadmap(locale: string): Promise<RoadmapGraph> {
  return apiRequest<RoadmapGraph>(
    `/roadmap?locale=${encodeURIComponent(locale)}`,
  );
}
