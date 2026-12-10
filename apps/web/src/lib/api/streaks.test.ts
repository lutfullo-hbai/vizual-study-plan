import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { clearAccessToken, setAccessToken } from "./client";
import { getStreak, listAchievements } from "./streaks";

describe("streaks api", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    clearAccessToken();
    setAccessToken("token-1");
    process.env.NEXT_PUBLIC_API_URL = "http://localhost:8000/api/v1";
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    delete process.env.NEXT_PUBLIC_API_URL;
  });

  it("fetches streak and achievements with auth", async () => {
    fetchMock
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            current: 4,
            longest: 6,
            last_active_date: "2026-12-10",
          }),
          { status: 200, headers: { "Content-Type": "application/json" } },
        ),
      )
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify([
            { code: "first-lesson", title: "Birinchi dars", earned_at: null },
          ]),
          { status: 200, headers: { "Content-Type": "application/json" } },
        ),
      );

    await expect(getStreak()).resolves.toMatchObject({ current: 4 });
    await expect(listAchievements()).resolves.toHaveLength(1);

    const urls = fetchMock.mock.calls.map(([url]) => String(url));
    expect(urls).toEqual([
      "http://localhost:8000/api/v1/users/me/streak",
      "http://localhost:8000/api/v1/users/me/achievements",
    ]);
  });
});
