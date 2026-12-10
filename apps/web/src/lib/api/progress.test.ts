import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { clearAccessToken, setAccessToken } from "./client";
import { getUserProgress, updateLessonProgress } from "./progress";

describe("progress api", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    clearAccessToken();
    process.env.NEXT_PUBLIC_API_URL = "http://localhost:8000/api/v1";
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    delete process.env.NEXT_PUBLIC_API_URL;
  });

  it("fetches user progress with auth", async () => {
    setAccessToken("token-1");
    fetchMock.mockResolvedValue(
      new Response(
        JSON.stringify({
          completed_count: 1,
          total_count: 4,
          percent: 25,
          lessons: [],
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      ),
    );

    const progress = await getUserProgress();

    expect(progress.percent).toBe(25);
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe("http://localhost:8000/api/v1/users/me/progress");
    expect(new Headers(init.headers).get("Authorization")).toBe(
      "Bearer token-1",
    );
  });

  it("updates lesson progress with PUT", async () => {
    setAccessToken("token-1");
    fetchMock.mockResolvedValue(
      new Response(JSON.stringify({ status: "completed", time_spent_s: 60 }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );

    await updateLessonProgress("ai-basics", "intro", "first-lesson", {
      status: "completed",
      time_spent_s: 60,
    });

    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe(
      "http://localhost:8000/api/v1/tracks/ai-basics/modules/intro/lessons/first-lesson/progress",
    );
    expect(init.method).toBe("PUT");
    expect(init.body).toBe(
      JSON.stringify({
        status: "completed",
        time_spent_s: 60,
        feynman_text: null,
      }),
    );
  });
});
