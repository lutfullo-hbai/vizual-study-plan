import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { clearAccessToken, setAccessToken } from "./client";
import { getDueReviews, gradeReview } from "./reviews";

describe("reviews api", () => {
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

  it("fetches due reviews and grades with quality", async () => {
    fetchMock
      .mockResolvedValueOnce(new Response("[]", { status: 200 }))
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ id: "card-1", repetitions: 1 }), {
          status: 200,
        }),
      );

    await expect(getDueReviews()).resolves.toEqual([]);
    await gradeReview("q1", 4);

    const urls = fetchMock.mock.calls.map(([url]) => String(url));
    expect(urls).toEqual([
      "http://localhost:8000/api/v1/users/me/reviews/due",
      "http://localhost:8000/api/v1/users/me/reviews/q1/grade",
    ]);
    const [, init] = fetchMock.mock.calls[1] as [string, RequestInit];
    expect(init.method).toBe("POST");
    expect(init.body).toBe(JSON.stringify({ quality: 4 }));
  });
});
