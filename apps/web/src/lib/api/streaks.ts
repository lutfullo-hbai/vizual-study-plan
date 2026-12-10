import { apiRequest } from "./client";
import type { components } from "./schema";

export type Streak = components["schemas"]["StreakOut"];
export type Achievement = components["schemas"]["AchievementOut"];

export async function getStreak(): Promise<Streak> {
  return apiRequest<Streak>("/users/me/streak", { auth: true });
}

export async function listAchievements(): Promise<Achievement[]> {
  return apiRequest<Achievement[]>("/users/me/achievements", { auth: true });
}
